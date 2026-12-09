#!/usr/bin/env python3
"""Write NIRDA ``flat.fits`` v0.2.0 from the Penguin 120 K flat.

The Penguin flat (``nirda_flat_penguin_120K.fits``, made by
``penguin_flats/analysis/nirda_flat.py``) is the error-weighted mean of the
Earth-lit sessions 02n, 05a and 05b (cold tip 120 K), with the large-scale
shape removed by an 11-pixel median filter. It covers the 80 x 400 window
at column 1737, row 907, which holds every NIRDA science window (rows 959 to
1214). Pixel-to-pixel scatter is 0.8%. Flats at one cold tip correlate
0.91-0.96; across 110-120 K they correlate 0.61-0.84.

In the window, values that are not finite or are 10% or more from 1 are set
to 1 (as in the pipeline). So are detector rows 961-962 and 1211-1212: the
flat has equal and opposite 1-2% row pairs there that the science sky does
not show (2026-12-09 check). Outside the window the flat is 1.

Usage: python scripts/make_nirda_flat.py <nirda_flat_penguin_120K.fits>
"""

# Standard library
import sys

# Third-party
import numpy as np
from astropy.io import fits
from astropy.time import Time

# First-party/Local
from pandoraref import PACKAGEDIR

MAX_DEVIATION = 0.1
RESET_ROWS = [961, 962, 1211, 1212]
VERSION = "v0.2.0"


def create_nirda_flat(penguin_path):
    """Full-frame NIRDA flat from the Penguin window flat."""
    with fits.open(penguin_path) as hdulist:
        column0 = hdulist[0].header["ROISTRTX"]
        row0 = hdulist[0].header["ROISTRTY"]
        window = hdulist["FLAT"].data.astype(np.float32)
    good = np.isfinite(window) & (np.abs(window - 1) < MAX_DEVIATION)
    window = np.where(good, window, np.float32(1))

    flat = np.ones((2048, 2048), np.float32)
    n_rows, n_columns = window.shape
    flat[row0 : row0 + n_rows, column0 : column0 + n_columns] = window
    flat[RESET_ROWS] = 1

    hdr0 = fits.Header(
        [
            ("TELESCOP", "NASA Pandora", "telescope"),
            ("CAMERAID", "H2rgCam", "ID of camera used in acquisition"),
            ("INSTRMNT", "NIRDA", "instrument"),
            ("CREATOR", "pandoraref", "Software that created this file"),
            ("AUTHOR", "Joe P. Renaud", "Person or group that created file"),
            ("DATASRC", "SCIENCE", ""),
            ("VERSION", VERSION, "creator software version"),
            ("DATE", Time.now().isot, "creation date"),
            ("ROISTRTX", column0, "first column of the measured window"),
            ("ROISTRTY", row0, "first row of the measured window"),
            ("NAXFLAT1", n_columns, "columns of the measured window"),
            ("NAXFLAT2", n_rows, "rows of the measured window"),
            ("COLDTIP2", 120.0, "K, cold tip 2 of the calibration data"),
            ("COMMENT", "Penguin sessions 02n, 05a, 05b; large-scale shape"),
            ("COMMENT", "removed. Ones outside the window, at unmeasured or"),
            ("COMMENT", "outlying pixels, and on rows 961-962, 1211-1212."),
            ("COMMENT", "See scripts/make_nirda_flat.py."),
        ]
    )
    # GZIP without quantization keeps the float values exactly.
    return fits.HDUList(
        [
            fits.PrimaryHDU(header=hdr0),
            fits.CompImageHDU(
                flat,
                name="FLAT",
                compression_type="GZIP_2",
                quantize_level=0,
            ),
        ]
    )


if __name__ == "__main__":
    create_nirda_flat(sys.argv[1]).writeto(
        f"{PACKAGEDIR}/data/nirda/flat.fits", overwrite=True
    )
