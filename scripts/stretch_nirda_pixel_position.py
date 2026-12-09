#!/usr/bin/env python3
"""Write NIRDA ``pixel_position.fits`` v2.0.1 from v2.0.0 and a CALSPEC fit.

The time-median NIRDA spectra of six CALSPEC stars (HD 209458, HD 9051,
HD 38949, HD 2811, BD+02 3375, BD+21 0607; 163 files, 2026) were fitted with
the CALSPEC spectrum x throughput x QE, blurred by a line-spread function, on
the mapping

    wavelength(offset) = W(RED + STRETCH (offset - RED) + SHIFT)

with W the v2.0.0 offset-to-wavelength table and RED its red-edge offset:
the offset of the wavelength where the throughput falls to half its
1.45-1.60 um level. The trace is 1.2% longer than in v2.0.0 (208.9 rows
between the half-maximum filter edges, not 206.5). The stretch scatters by
0.001 and the shift by 0.3 rows from star to star.

The ``Pixel`` column keeps its meaning (row offset from the star) and its
values; only ``Wavelength`` changes. Its unit is corrected to pixel.

Usage: python scripts/stretch_nirda_pixel_position.py [v2.0.0 file]

The default input is the package file, which must still be v2.0.0, e.g.
``git show 9b17d97:src/pandoraref/data/nirda/pixel_position.fits``.
"""

# Standard library
import sys

# Third-party
import numpy as np
from astropy.io import fits
from astropy.time import Time

# First-party/Local
from pandoraref import PACKAGEDIR

STRETCH = 0.98835
SHIFT = 0.213
SOURCE_VERSION = "v2.0.0"
VERSION = "v2.0.1"


def red_edge_wavelength(throughput_file):
    """Wavelength (um) where the throughput falls to half its 1.45-1.60 um
    level at the red end of the band."""
    with fits.open(throughput_file) as hdulist:
        table = hdulist[1].data
        wavelength = np.asarray(table["wavelength"], float)
        throughput = np.asarray(table["throughput"], float)
    plateau = np.median(throughput[(wavelength > 1.45) & (wavelength < 1.6)])
    red = (wavelength > 1.5) & (wavelength < 1.8)
    wavelength, throughput = wavelength[red], throughput[red]
    below = np.flatnonzero(throughput < 0.5 * plateau)[0]
    return float(
        np.interp(
            0.5 * plateau,
            throughput[[below, below - 1]],
            wavelength[[below, below - 1]],
        )
    )


def stretch_pixel_position(hdulist, throughput_file):
    """v2.0.1 ``hdulist`` from the v2.0.0 ``hdulist``."""
    version = hdulist[0].header["VERSION"]
    if version != SOURCE_VERSION:
        raise ValueError(
            f"Input is {version}; the stretch applies to {SOURCE_VERSION}."
        )
    table = hdulist["PIXEL POSITIONS"].data
    offset = np.asarray(table["Pixel"], float)
    wavelength = np.asarray(table["Wavelength"], float)

    # Wavelength decreases with offset, so it is reversed to look up offsets.
    red = np.interp(
        red_edge_wavelength(throughput_file), wavelength[::-1], offset[::-1]
    )
    stretched = np.interp(
        red + STRETCH * (offset - red) + SHIFT, offset, wavelength
    )

    hdr0 = hdulist[0].header.copy()
    hdr0["VERSION"] = VERSION
    hdr0["DATE"] = Time.now().isot
    hdr0["STRETCH"] = (STRETCH, "stretch of v2.0.0 about its red edge")
    hdr0["SHIFT"] = (SHIFT, "pixel; shift of v2.0.0")
    hdr0["REDEDGE"] = (round(red, 4), "pixel; red-edge offset of v2.0.0")
    hdr0["COMMENT"] = "CALSPEC fit: scripts/stretch_nirda_pixel_position.py"
    tab = fits.TableHDU.from_columns(
        [
            fits.Column(
                name="Pixel", format="E15.7", unit="pixel", array=offset
            ),
            fits.Column(
                name="Wavelength",
                format="E15.7",
                unit="micron",
                array=stretched,
            ),
        ],
        name="PIXEL POSITIONS",
    )
    return fits.HDUList([fits.PrimaryHDU(header=hdr0), tab])


if __name__ == "__main__":
    path = f"{PACKAGEDIR}/data/nirda/pixel_position.fits"
    source = sys.argv[1] if len(sys.argv) > 1 else path
    with fits.open(source) as hdulist:
        new = stretch_pixel_position(
            hdulist, f"{PACKAGEDIR}/data/nirda/throughput.fits"
        )
    new.writeto(path, overwrite=True)
