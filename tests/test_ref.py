# Standard library
import inspect
import os

# Third-party
import astropy.units as u
import numpy as np
import pytest
from astropy.io import fits
from astropy.wcs import WCS, Sip

# First-party/Local
from pandoraref import NIRDAReference, VISDAReference


def test_path_objects():
    """Test we can get all the path back and they all point to fits files"""
    for name, Ref in zip(["NIRDA", "VISDA"], [NIRDAReference, VISDAReference]):
        keys = [
            name
            for name, value in inspect.getmembers(Ref)
            if not name.startswith("__") and not inspect.isroutine(value)
        ]
        obj = Ref()
        for key in keys:
            if key.endswith("_file"):
                if hasattr(obj, key):
                    assert os.path.isfile(getattr(obj, key))
                    if getattr(obj, key).endswith(".fits"):
                        with fits.open(getattr(obj, key)) as hdulist:
                            assert hdulist[0].header["VERSION"] != ""
                            assert hdulist[0].header["INSTRMNT"] == name
    return


def test_get_wcs():
    """Test the wcs getting"""
    for name, Ref in zip(["NIRDA", "VISDA"], [NIRDAReference, VISDAReference]):
        obj = Ref()
        wcs = obj.get_wcs_from_VITL()
        assert isinstance(wcs, WCS)
        wcs = obj.get_wcs_from_VITL(target_ra=200, target_dec=10, theta=70)
        # assert np.rad2deg(np.arctan2(wcs.wcs.pc[1, 0], wcs.wcs.pc[0, 0])) == 70
        assert isinstance(wcs, WCS)


def test_get_sip():
    """Test the wcs getting"""
    for name, Ref in zip(["NIRDA", "VISDA"], [NIRDAReference, VISDAReference]):
        obj = Ref()
        sip = obj.get_sip()
        assert isinstance(sip, Sip)


def test_get_sensitivity():
    """Test the wcs getting"""
    for name, Ref in zip(["NIRDA", "VISDA"], [NIRDAReference, VISDAReference]):
        obj = Ref()
        wavelength = np.arange(0.1, 3) * u.micron
        sens = obj.get_sensitivity(wavelength)
        assert isinstance(sens, u.Quantity)
        assert len(sens) == len(wavelength)
        wavelength = np.arange(100, 3000) * u.nm
        sens = obj.get_sensitivity(wavelength)

    assert (
        NIRDAReference().get_sensitivity(1.5 * u.micron)
        > 6e14 * u.cm**2 * u.electron / u.erg
    )


def test_get_pixel_position():
    """Test the wcs getting"""
    obj = NIRDAReference()
    wavelength = np.arange(0.1, 3) * u.micron
    pixel = obj.get_position_from_wavelength(wavelength)
    assert isinstance(pixel, u.Quantity)
    assert len(pixel) == len(wavelength)


def test_get_spectrum_normalization():
    """Test the wcs getting"""
    obj = NIRDAReference()
    wavelength = np.arange(0.1, 3) * u.micron
    sens = obj.get_spectrum_normalization_per_wavelength(wavelength)
    assert isinstance(sens, u.Quantity)
    assert len(sens) == len(wavelength)
    assert sens.unit.is_equivalent("cm2 Angstrom ct / erg")

    pixel = np.arange(-200, 200) * u.pixel
    sens = obj.get_spectrum_normalization_per_pixel(pixel)
    assert isinstance(sens, u.Quantity)
    assert len(sens) == len(pixel)
    assert sens.unit.is_equivalent("cm2 Angstrom ct / erg")


def test_vega():
    obj = NIRDAReference()
    w, s = obj._get_vega_data()
    assert isinstance(w, u.Quantity)
    assert isinstance(s, u.Quantity)


def test_nirda_bad_pixel_neighbors():
    obj = NIRDAReference()
    flags = obj.get_bad_pixel()
    bad = (flags & 1) != 0
    neighbor = (flags & 2) != 0
    assert bad.any()
    with fits.open(obj.bad_pixel_file) as hdulist:
        assert hdulist["BAD_PIX"].header["2"] == "NEIGHBOR"

    # Every 4-neighbor of a BAD pixel, and only those, has the bit.
    expected = np.zeros_like(bad)
    expected[1:] |= bad[:-1]
    expected[:-1] |= bad[1:]
    expected[:, 1:] |= bad[:, :-1]
    expected[:, :-1] |= bad[:, 1:]
    assert np.array_equal(neighbor, expected)


def test_get_nonlin():
    obj = NIRDAReference()
    parameters = obj.get_nonlin_parameters()
    beta = parameters["beta"].to_value(1 / u.adu)
    assert 1e-6 < beta < 5e-6
    assert parameters["valid_max"] == 13000 * u.adu

    signal = np.array([-50.0, 0.0, 1000.0, 13000.0])
    assert np.allclose(obj.get_nonlin(signal), signal + beta * signal**2)
    counts = obj.get_nonlin(signal * u.count)
    assert counts.unit == u.count
    assert np.allclose(counts.value, obj.get_nonlin(signal))

    # The lookup table in the file follows the same model.
    with fits.open(obj.nonlin_file) as hdulist:
        table = hdulist["NON LINEARITY"].data
        assert np.allclose(
            table["ADU_LINEAR"], obj.get_nonlin(table["ADU"]), rtol=1e-6
        )

    with pytest.raises(NotImplementedError):
        VISDAReference().get_nonlin(signal)


def test_get_zeropoint():
    for Ref in [NIRDAReference, VISDAReference]:
        zeropoint = Ref().get_zeropoint()
        assert zeropoint.unit.is_equivalent("erg / (s cm2 Angstrom)")
        assert np.isfinite(zeropoint.value) and zeropoint.value > 0
