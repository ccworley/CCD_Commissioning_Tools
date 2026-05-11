
from astropy.io import fits
from matplotlib import pyplot as plt
from matplotlib.colors import LogNorm, Normalize
import numpy as np
import os


def set_window_to_quarter_screen(fig, corner='top-right'):
    """Resize the interactive Matplotlib window to one quarter of screen size."""
    manager = fig.canvas.manager
    window = getattr(manager, 'window', None)
    if window is None:
        return

    # Tk backend
    if hasattr(window, 'winfo_screenwidth') and hasattr(window, 'wm_geometry'):
        screen_w = window.winfo_screenwidth()
        screen_h = window.winfo_screenheight()
        quarter_w = screen_w // 2
        quarter_h = screen_h // 2

        positions = {
            'top-left': (0, 0),
            'top-right': (quarter_w, 0),
            'bottom-left': (0, quarter_h),
            'bottom-right': (quarter_w, quarter_h),
        }
        pos_x, pos_y = positions.get(corner, positions['top-right'])
        window.wm_geometry(f"{quarter_w}x{quarter_h}+{pos_x}+{pos_y}")
        return

    # Qt backend
    if hasattr(window, 'screen') and hasattr(window, 'setGeometry'):
        geometry = window.screen().availableGeometry()
        quarter_w = geometry.width() // 2
        quarter_h = geometry.height() // 2

        positions = {
            'top-left': (geometry.x(), geometry.y()),
            'top-right': (geometry.x() + quarter_w, geometry.y()),
            'bottom-left': (geometry.x(), geometry.y() + quarter_h),
            'bottom-right': (geometry.x() + quarter_w, geometry.y() + quarter_h),
        }
        pos_x, pos_y = positions.get(corner, positions['top-right'])
        window.setGeometry(pos_x, pos_y, quarter_w, quarter_h)


def wait_for_next_bin(fig):
    """Pause between bins using plot-window keypress, with terminal fallback."""
    if os.environ.get('DISPLAY'):
        print("Press any key in the plot window for next bin, or close the window to stop stepping.")
        plt.show(block=False)
        try:
            plt.waitforbuttonpress(timeout=-1)
        except Exception:
            pass
        plt.close(fig)
    else:
        try:
            input("Press Enter to continue to the next bin...")
        except EOFError:
            # Non-interactive runs cannot read input; continue automatically.
            pass

# Read in Hercules FITS file
file_dir = '/home/astronomer/QuickLook_Data/Raw_Data/20260112/'
file_info = file_dir + 'file_information.txt'

lines = open(file_info, 'r').readlines()  # Read the file information (not used in this example)
print(lines)
fixedlines = [item.replace('White L', 'White').replace('\n', '') for item in lines]  # Remove newline characters from the lines

finfo_dict = {}
for line in fixedlines:
    fname, ftype, fsize, fnum, tname = line.split()  # Split the line into components
    finfo_dict[fname] = {
        'type': ftype,
        'size': fsize,
        'number': fnum,
        'target': tname}
    
    
whites = {key: value for key, value in finfo_dict.items() if 'White' in value['type']}  # Filter for entries with 'White' in the type
stellars = {key: value for key, value in finfo_dict.items() if 'Stellar' in value['type']}  # Filter for entries with 'Stellar' in the type
thoriums = {key: value for key, value in finfo_dict.items() if 'Thorium' in value['type']}  # Filter for entries with 'Thorium' in the type


stellarkeys = list(stellars.keys())  # Get the keys for all Hercules stellar files
print(stellarkeys)



with fits.open(file_dir + stellarkeys[0]) as hdul:
    hdul.info()  # Print summary of the file contents
    header = hdul[0].header  # Primary header
    image_adu = hdul[0].data      # Primary data array

print(repr(header))  # Print the header to see its structure

print("Camera Gain:", header.get('C-GAIN', 'GAIN keyword not found'))

image_e = image_adu * header.get('C-GAIN', 1)  # Convert ADU to electrons using the gain value from the header

mean_image_adu = np.mean(image_adu)  # Mean value across all pixels in image_adu
print("Mean image_adu:", mean_image_adu)
mean_image_e = np.mean(image_e)  # Mean value across all pixels in image_e
print("Mean image_e:", mean_image_e)

whitekeys = list(whites.keys())  # Get the keys for all Hercules white files
print(whitekeys)
#White 1
with fits.open(file_dir + whitekeys[0]) as hdul:
    hdul.info()  # Print summary of the file contents
    header = hdul[0].header  # Primary header
    white1_adu = hdul[0].data      # Primary data array
    

#White 2
with fits.open(file_dir + whitekeys[1]) as hdul:
    hdul.info()  # Print summary of the file contents
    header = hdul[0].header  # Primary header
    white2_adu = hdul[0].data      # Primary data array

white_noise = ((white1_adu - white2_adu))/np.sqrt(2)  # * header.get('C-GAIN', 1)  # Calculate noise by differencing the two white frames and converting to electrons
print("white noise:", np.mean(white_noise))

image_snr_pp = image_adu / white_noise  # Calculate SNR per pixel by dividing the signal (in electrons) by the noise (in electrons)


image_offset = image_adu #- 5 * mean_image_adu  # Calculate the offset of each pixel from the mean image value

naxis_x = np.arange(image_snr_pp.shape[1])  # X-axis values corresponding to pixel columns
naxis_y = np.arange(image_snr_pp.shape[0])  # Y-axis values corresponding to pixel rows

xbin = np.arange(0, image_snr_pp.shape[1], 20)  # X-axis bin edges every 10 pixels
ybin = np.arange(0, image_snr_pp.shape[0], 20)

snr_image = np.zeros((len(ybin)-1, len(xbin)-1))  # Initialize an array to hold mean SNR values for each bin
for i in range(len(xbin)-1):
    for j in range(len(ybin)-1):
        bin_image = image_adu[ybin[j]:ybin[j+1], xbin[i]:xbin[i+1]]  # Extract image values for the current bin
        mean_bin_image = np.mean(bin_image)  # Calculate mean image value for the bin

        bin_white_noise = white_noise[ybin[j]:ybin[j+1], xbin[i]:xbin[i+1]]  # Extract noise values for the current bin
        std_white_noise = np.std(bin_white_noise)  # Calculate standard deviation of noise for the bin
        
        mean_snr = mean_bin_image / std_white_noise  # Calculate mean SNR for the bin
        print(f"Mean SNR for bin ({i}, {j}): {mean_snr}")
        
        
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, constrained_layout=True)
        
        im1 = ax1.imshow(image_offset, cmap='Greys', norm=LogNorm())  # Log-scaled display
        plt.colorbar(im1, ax=ax1, fraction=0.046, pad=0.04, label='counts')  # Colorbar locked to subplot height
        ax1.set_title('Raw Image ADU')
        ax1.set_xlabel('Pixel X')
        ax1.set_ylabel('Pixel Y')
        ax1.plot(xbin[i:i+2], ybin[j:j+2], color='red', marker='o', linestyle='-', linewidth=2, markersize=8, label='Current Bin')  # Highlight the current bin on the raw image
        
        im2 = ax2.imshow(
            bin_image,
            cmap='Greys',
            norm=Normalize(vmin=0, vmax=np.nanmax(bin_image)),
        )  # Linear display with color scale anchored at 0
        plt.colorbar(im2, ax=ax2, fraction=0.046, pad=0.04, label='counts')  # Colorbar locked to subplot height
        ax2.set_title(f'Bin Image ({i}, {j})')
        ax2.set_xlabel('Pixel X')
        ax2.set_ylabel('Pixel Y')   
        
        im3 = ax3.imshow(bin_white_noise, cmap='viridis', norm=LogNorm())  # Log-scaled display of the bin noise
        plt.colorbar(im3, ax=ax3, fraction=0.046, pad=0.04, label='counts')  # Colorbar locked to subplot height
        ax3.set_title(f'Bin White Noise ({i}, {j})')
        ax3.set_xlabel('Pixel X')
        ax3.set_ylabel('Pixel Y')
        if os.environ.get('DISPLAY'):
            set_window_to_quarter_screen(fig, corner='top-right')

        wait_for_next_bin(fig)
        
        snr_image[j, i] = mean_snr  # Store the mean SNR value in the corresponding position of the snr_image array
        
#for i,j in zip(image_snr_pp.flatten(), white_noise.flatten()):

print("SNR per pixel:", image_snr_pp)

fig, (ax1, ax2, ax3) = plt.subplots(1, 3, constrained_layout=True)

im1 = ax1.imshow(image_adu, cmap='Greys', norm=LogNorm())  # Log-scaled display
plt.colorbar(im1, ax=ax1, fraction=0.046, pad=0.04, label='counts')  # Colorbar locked to subplot height
ax1.set_title('Raw Image ADU')
ax1.set_xlabel('Pixel X')
ax1.set_ylabel('Pixel Y')

im2 = ax2.imshow(white_noise, cmap='viridis', norm=LogNorm())  # Log-scaled display
plt.colorbar(im2, ax=ax2, fraction=0.046, pad=0.04, label='counts')  # Colorbar locked to subplot height
ax2.set_title('White Noise Image')
ax2.set_xlabel('Pixel X')
ax2.set_ylabel('Pixel Y')

im3 = ax3.imshow(
    snr_image,
    cmap='viridis',
    norm=Normalize(vmin=np.nanmin(snr_image), vmax=np.nanmax(snr_image)),
)  # Explicit linear scale for the third plot
plt.colorbar(im3, ax=ax3, fraction=0.046, pad=0.04, label='SNR')  # Colorbar locked to subplot height
ax3.set_title('Mean SNR per 10x10 Pixel Bin')
ax3.set_xlabel('Pixel Bin X')
ax3.set_ylabel('Pixel Bin Y')     

if os.environ.get('DISPLAY'):
    set_window_to_quarter_screen(fig, corner='top-right')
    plt.show()  # Show an interactive window when a display is available
else:
    output_path = 'image_snr_per_pixel.png'
    plt.savefig(output_path, dpi=150)
    print(f"No DISPLAY found. Plot saved to {output_path}")

