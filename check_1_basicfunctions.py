import os
from astropy.io import fits

# CCD32398 raw image directory
directory = "/mnt/c004dy"

if not os.path.isdir(directory):
	print(f"Directory not found: {directory}")
else:
	files = [entry.name for entry in os.scandir(directory) if entry.is_file()]
	print(files)
 
 
# Read in each FITS file
for filename in files:
	if filename.endswith(".fits"):
		with fits.open(os.path.join(directory, filename)) as hdul:
			hdul.info()  # Print summary of the file contents
			header = hdul[0].header  # Access the primary header
            #data = hdul[0].data      # Access the primary data
            
print(repr(header))  # Print the header to see its structure
