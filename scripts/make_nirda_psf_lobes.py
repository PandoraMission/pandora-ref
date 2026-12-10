#!/usr/bin/env python3
"""Write the NIRDA two-lobe PSF table, ``data/nirda/psf_lobes.fits``.

The NIRDA PSF has two lobes side by side across the dispersion. Per band,
the lobe separation and the lobe width (Gaussian sigma), both in columns,
are linear in the mirror temperature difference dT (primary minus
secondary): value = value at ``REFDT`` + per_dt (dT - ``REFDT``).

Source: pandora_pipeline ``refs/lobes.csv`` (``refs/build_lobes.py``),
two-lobe fits in 5-minute chunks of every NIRDA file of 16 targets since
2026-08-01; chunks with pointing offsets of 2 VISDA pixels or more, or
without telemetry, dropped (7,203 used). ``DT99`` is the 99th percentile
of dT over the same period.

Usage: python scripts/make_nirda_psf_lobes.py
"""

# Third-party
import numpy as np
from astropy.io import fits
from astropy.time import Time

# First-party/Local
from pandoraref import PACKAGEDIR

REFERENCE_DT = 2.0
DT99 = 2.7
# wavelength (um), separation, separation per dT, separation scatter, width,
# width per dT, width scatter (columns, columns per K), chunks.
LOBES = np.array(
    [
        [0.95, 3.6105, 1.8579, 0.1562, 0.9524, 0.4167, 0.0640, 7199],
        [1.05, 3.0726, 1.7838, 0.1645, 0.8463, 0.3190, 0.0463, 7203],
        [1.20, 2.6774, 1.6810, 0.1374, 0.8036, 0.2525, 0.0410, 7198],
        [1.35, 2.3304, 1.5492, 0.1367, 0.7906, 0.2017, 0.0457, 7199],
        [1.45, 2.1175, 1.5388, 0.1403, 0.7995, 0.1766, 0.0440, 7196],
        [1.50, 2.0474, 1.4028, 0.1344, 0.8000, 0.1536, 0.0351, 7183],
        [1.55, 1.8815, 1.4776, 0.1297, 0.7637, 0.1641, 0.0320, 7197],
    ]
)
COLUMNS = [
    ("WAVELENGTH", "micron"),
    ("SEPARATION", "pixel"),
    ("SEPARATION_PER_DT", "pixel / K"),
    ("SEPARATION_SCATTER", "pixel"),
    ("WIDTH", "pixel"),
    ("WIDTH_PER_DT", "pixel / K"),
    ("WIDTH_SCATTER", "pixel"),
]


def create_nirda_psf_lobes():
    """NIRDA two-lobe PSF parameters per band in ``PSF LOBES``."""
    hdr0 = fits.Header(
        [
            ("TELESCOP", "NASA Pandora", "telescope"),
            ("CAMERAID", "H2rgCam", "ID of camera used in acquisition"),
            ("INSTRMNT", "NIRDA", "instrument"),
            ("CREATOR", "pandoraref", "Software that created this file"),
            ("AUTHOR", "Joe P. Renaud", "Person or group that created file"),
            ("DATASRC", "SCIENCE", ""),
            ("VERSION", "v1.0.0", "creator software version"),
            ("DATE", Time.now().isot, "creation date"),
            ("REFDT", REFERENCE_DT, "K, mirror dT of SEPARATION and WIDTH"),
            ("DT99", DT99, "K, 99th percentile of mirror dT"),
            ("FIRSTDAY", "2026-08-01", "first day of the calibration data"),
            ("COMMENT", "dT = primary - secondary mirror temperature."),
            ("COMMENT", "Lobe separation and Gaussian width in columns;"),
            ("COMMENT", "value(dT) = value + per_dt (dT - REFDT)."),
            ("COMMENT", "See scripts/make_nirda_psf_lobes.py."),
        ]
    )
    columns = [
        fits.Column(name=name, format="E15.7", unit=unit, array=LOBES[:, i])
        for i, (name, unit) in enumerate(COLUMNS)
    ]
    columns.append(
        fits.Column(name="CHUNKS", format="I8", array=LOBES[:, -1].astype(int))
    )
    tab = fits.TableHDU.from_columns(columns, name="PSF LOBES")
    return fits.HDUList([fits.PrimaryHDU(header=hdr0), tab])


if __name__ == "__main__":
    create_nirda_psf_lobes().writeto(
        f"{PACKAGEDIR}/data/nirda/psf_lobes.fits", overwrite=True
    )
