#!/usr/bin/env python3
"""Write the measured NIRDA nonlinearity file, ``data/nirda/nonlin.fits``.

Model: S_measured = S - BETA S^2, with S the signal above the reset level in
DN, so the linearized signal is S + BETA S^2 (JWST/stcal coefficients 0, 1,
BETA).

BETA is the error-weighted mean over the five science files that kept every
read (2026-10-09 to 2026-10-17: HD 260655, HD 3167, K2-141, TOI-4527 x2;
cold tip 2 at 125 K). It holds up to 13,000 DN. The HD 131627 24-read ramps
at 110 K give (1.9 +- 0.5)e-6 /DN.

Usage: python scripts/make_nirda_nonlin.py
"""

# Third-party
import numpy as np
from astropy.io import fits
from astropy.time import Time

# First-party/Local
from pandoraref import PACKAGEDIR

BETA = 2.608e-6
BETA_ERROR = 0.526e-6
VALID_MAX = 13000
COLD_TIP = 125.0


def create_nirda_non_linearity():
    """Measured NIRDA nonlinearity: the coefficient in the primary header,
    and a lookup table (measured to linearized DN) in ``NON LINEARITY``."""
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
            ("BETA", BETA, "1/DN; S_linear = S + BETA S^2, S above reset"),
            ("BETA_ERR", BETA_ERROR, "1/DN; error of BETA"),
            ("VALIDMAX", VALID_MAX, "DN above reset; measured range"),
            ("COLDTIP2", COLD_TIP, "K, cold tip 2 of the calibration data"),
            ("COMMENT", "Global (not per pixel) classical nonlinearity."),
            ("COMMENT", "See scripts/make_nirda_nonlin.py for the source."),
        ]
    )
    measured = np.linspace(0, 40000, 81)
    tab = fits.TableHDU.from_columns(
        [
            fits.Column(
                name="ADU", format="E15.7", unit="adu", array=measured
            ),
            fits.Column(
                name="ADU_LINEAR",
                format="E15.7",
                unit="adu",
                array=measured + BETA * measured**2,
            ),
        ],
        name="NON LINEARITY",
    )
    return fits.HDUList([fits.PrimaryHDU(header=hdr0), tab])


if __name__ == "__main__":
    create_nirda_non_linearity().writeto(
        f"{PACKAGEDIR}/data/nirda/nonlin.fits", overwrite=True
    )
