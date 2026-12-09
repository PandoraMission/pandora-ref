#!/usr/bin/env python3
"""Add the NEIGHBOR bit to the NIRDA bad-pixel map, ``data/nirda/badpix.fits``.

Header card ``k`` of ``BAD_PIX`` describes the bit of value 2**(k - 1). The
NIRDA map flags BAD (card 1, value 1); this script sets NEIGHBOR (card 2,
value 2) on the 4 neighbors (up, down, left, right) of every BAD pixel:
interpixel capacitance puts 0.6-1% of a hot pixel's signal into each of
them. Masking them removed false spectral features in WASP-52 (2026-12
pipeline analysis). Running it again changes only DATE.

Usage: python scripts/add_nirda_badpix_neighbors.py
"""

# Third-party
import numpy as np
from astropy.io import fits
from astropy.time import Time

# First-party/Local
from pandoraref import PACKAGEDIR

BAD = 1
NEIGHBOR = 2
VERSION = "v0.2.0"


def four_neighbors(mask):
    """Pixels next to (up, down, left or right of) a pixel of ``mask``."""
    neighbors = np.zeros_like(mask)
    neighbors[1:] |= mask[:-1]
    neighbors[:-1] |= mask[1:]
    neighbors[:, 1:] |= mask[:, :-1]
    neighbors[:, :-1] |= mask[:, 1:]
    return neighbors


def add_neighbor_bit(hdulist):
    """``hdulist`` with the NEIGHBOR bit set and the header updated."""
    flags = hdulist["BAD_PIX"].data.astype(np.uint16)
    bad = (flags & BAD) != 0
    flags[four_neighbors(bad)] |= NEIGHBOR

    hdr0 = hdulist[0].header.copy()
    hdr0["VERSION"] = VERSION
    hdr0["DATE"] = Time.now().isot
    comment = "NEIGHBOR bit: scripts/add_nirda_badpix_neighbors.py"
    if comment not in hdr0.get("COMMENT", []):
        hdr0["COMMENT"] = comment

    hdr1 = hdulist["BAD_PIX"].header.copy()
    hdr1["2"] = ("NEIGHBOR", "next to a BAD pixel (4 neighbors)")
    return fits.HDUList(
        [
            fits.PrimaryHDU(header=hdr0),
            fits.CompImageHDU(flags, header=hdr1, name="BAD_PIX"),
        ]
    )


if __name__ == "__main__":
    path = f"{PACKAGEDIR}/data/nirda/badpix.fits"
    with fits.open(path) as hdulist:
        new = add_neighbor_bit(hdulist)
    new.writeto(path, overwrite=True)
