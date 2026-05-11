import csv
from pathlib import Path
from astropy.io import fits


def read_svs_target_list(csv_path):
    """Read SVS target rows from CSV into a list of dictionaries."""
    with open(csv_path, "r", newline="") as csv_file:
        reader = csv.DictReader(csv_file)
        return list(reader)


def find_gbs_fits_file(target_dir):
    """Return the first GBS FITS file found in target_dir, or None."""
    fits_candidates = sorted(target_dir.glob("GBS*.fits"))
    if not fits_candidates:
        return None
    return fits_candidates[0]


def read_gbs_fits_summary(fits_path):
    """Open a GBS FITS file and print a minimal structural summary."""
    with fits.open(fits_path) as hdul:
        print(f"Loaded GBS FITS file: {fits_path}")
        print(f"Number of HDUs: {len(hdul)}")
        primary_shape = hdul[0].data.shape if hdul[0].data is not None else "No data"
        print(f"Primary HDU data shape: {primary_shape}")
        print(f"Primary HDU keys count: {len(hdul[0].header)}")


def main():
    target_dir = Path("/home/astronomer/Target_Lists")
    csv_path = target_dir / "svs_2_Target_List.csv"

    if not csv_path.is_file():
        print(f"CSV file not found: {csv_path}")
    else:
        svs_targets = read_svs_target_list(csv_path)
        print(f"Loaded {len(svs_targets)} SVS targets from {csv_path}")

        if svs_targets:
            first = svs_targets[0]
            print("First target summary:")
            print(f"  SVS_ID: {first.get('SVS_ID', 'Unknown')}")
            print(f"  SIMBAD ID: {first.get('SIMBAD ID', 'Unknown')}")
            print(f"  RA_ICRS: {first.get('RA_ICRS', 'Unknown')}")
            print(f"  DEC_ICRS: {first.get('DEC_ICRS', 'Unknown')}")

    gbs_fits_path = find_gbs_fits_file(target_dir)
    if gbs_fits_path is None:
        print(f"No GBS FITS file found in {target_dir}")
    else:
        read_gbs_fits_summary(gbs_fits_path)


if __name__ == "__main__":
    main()
