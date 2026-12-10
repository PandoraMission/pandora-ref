# Standard library
import os
import warnings
from functools import lru_cache

# Third-party
import astropy.units as u
import numpy as np
import pandas as pd
from astropy.constants import c, h

# import pandorasat as ps
from astropy.io import fits
from astropy.wcs import WCS

from . import PACKAGEDIR
from .wcs import create_wcs

__all__ = ["NIRDAReference", "VISDAReference"]

# numpy 2.0 renamed trapz to trapezoid, and numpy 2.4 removed trapz.
_trapezoid = getattr(np, "trapezoid", None) or np.trapz


class RefMixins:
    """Mixins common to each detector."""

    @property
    def magnitude_conversion_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "mag_conversion.fits",
        )

    @property
    def flat_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "flat.fits",
        )

    @property
    def bias_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "bias.fits",
        )

    @property
    def dark_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "dark.fits",
        )

    @property
    def gain_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "gain.fits",
        )

    @property
    def readnoise_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "readnoise.fits",
        )

    @property
    def bad_pixel_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "badpix.fits",
        )

    @property
    def nonlin_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "nonlin.fits",
        )

    @property
    def pixel_error_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "pixel_error.fits",
        )

    @property
    def sip_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "sip.fits",
        )

    @property
    def wcs_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "wcs.fits",
        )

    @property
    def qe_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "qe.fits",
        )

    @property
    def throughput_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "throughput.fits",
        )

    @property
    def prf_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "prf.fits",
        )

    # def get_wcs(
    #     self,
    #     target_ra: u.Quantity = 0 * u.deg,
    #     target_dec: u.Quantity = 0 * u.deg,
    #     theta: u.Quantity = 0 * u.deg,
    #     distortion=False,
    #     rareflect=False,
    #     decreflect=False,
    #     xreflect=False,
    #     yreflect=False,
    # ):
    #     """Get the World Coordinate System for a detector as an astropy.wcs.WCS object, given pointing parameters.
    #     This method only updates the CRVAL and PC parameters, the rest of the WCS is set by reference products
    #     within this package.

    #     Parameters:
    #     -----------
    #     target_ra: astropy.units.Quantity
    #         The target RA in degrees
    #     target_dec: astropy.units.Quantity
    #         The target Dec in degrees
    #     theta: astropy.units.Quantity
    #         The observatory angle in degrees
    #     rareflect: bool
    #         Whether to reflect the RA dimension. This changes whether RA goes left to right or right to left.
    #     decreflect: bool
    #         Whether to reflect the Dec dimension. This changes whether Dec goes bottom to top or top to bottom.
    #     xreflect: bool
    #         Whether to reflect the x (column) dimension.
    #     yreflect: bool
    #         Whether to reflect the y (row) dimension.

    #     Returns:
    #     --------
    #     wcs: astropy.wcs.WCS
    #         World Coordinate System object
    #     """
    #     target_ra = u.Quantity(target_ra, "deg")
    #     target_dec = u.Quantity(target_dec, "deg")
    #     theta = u.Quantity(theta, "deg")
    #     hdu = fits.open(self.wcs_file)[0]
    #     matrix = np.asarray(
    #         [
    #             [
    #                 np.cos(np.deg2rad(theta.value)),
    #                 -np.sin(np.deg2rad(theta.value)),
    #             ],
    #             [
    #                 np.sin(np.deg2rad(theta.value)),
    #                 np.cos(np.deg2rad(theta.value)),
    #             ],
    #         ]
    #     )
    #     hdu.header["CRVAL1"] = target_ra.value
    #     hdu.header["CRVAL2"] = target_dec.value
    #     for idx in range(2):
    #         for jdx in range(2):
    #             hdu.header[f"PC{idx + 1}_{jdx + 1}"] = matrix[idx, jdx]

    #     if distortion:
    #         sip_hdr = fits.open(self.sip_file)[0].header
    #         cards = [
    #             card
    #             for card in sip_hdr.cards
    #             if (
    #                 card[0].startswith("A_")
    #                 | card[0].startswith("B_")
    #                 | card[0].startswith("AP_")
    #                 | card[0].startswith("BP_")
    #             )
    #         ]
    #         hdu.header.extend(cards)
    #         hdu.header["CTYPE1"] = "RA---TAN-SIP"
    #         hdu.header["CTYPE2"] = "DEC--TAN-SIP"
    #     hdu.header["CDELT1"] = float(hdu.header["CDELT1"]) * (-1) ** (int(rareflect))
    #     hdu.header["CDELT2"] = float(hdu.header["CDELT2"]) * (-1) ** (int(decreflect))
    #     R = np.asarray(
    #         [
    #             [hdu.header["PC1_1"], hdu.header["PC1_2"]],
    #             [hdu.header["PC2_1"], hdu.header["PC2_2"]],
    #         ]
    #     )
    #     R = R.dot(np.asarray([[1, 0], [0, (-1) ** (int(xreflect))]]))
    #     R = R.dot(np.asarray([[(-1) ** (int(yreflect)), 0], [0, 1]]))
    #     hdu.header["PC1_1"] = R[0, 0]
    #     hdu.header["PC1_2"] = R[0, 1]
    #     hdu.header["PC2_1"] = R[1, 0]
    #     hdu.header["PC2_2"] = R[1, 1]

    #     with warnings.catch_warnings():
    #         # The warning here is because this is a WCS with no data associated
    #         warnings.simplefilter("ignore")
    #         wcs = WCS(hdu.header)

    #     return wcs

    # @lru_cache()
    # def _get_magnitude_to_flux_parameters(self):
    #     """This helper function ensures that we only have to do the IO of this file once"""
    #     hdr0 = fits.open(self.magnitude_conversion_file)[0].header
    #     poly = np.asarray([hdr0["M"], hdr0["C"]])
    #     return poly * u.Quantity(f"1 {hdr0['UNIT']}")

    @lru_cache()
    def _get_magnitude_to_flux_parameters(self):
        """This helper function ensures that we only have to do the IO of this file once"""
        hdr0 = fits.open(self.magnitude_conversion_file)[0].header
        zp = hdr0["ZP"]
        return zp

    def get_sip(self):
        """Retrieve the SIP file as an astropy.wcs.SIP object"""
        hdr = fits.open(self.sip_file)[0].header
        hdr["CTYPE1"] = "RA---TAN-SIP"
        hdr["CTYPE2"] = "DEC--TAN-SIP"
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            sip = WCS(hdr).sip
        return sip

    @lru_cache()
    def get_flat(self):
        with fits.open(self.flat_file) as hdulist:
            flat = hdulist[1].data
        return flat

    @lru_cache()
    def get_bad_pixel(self):
        with fits.open(self.bad_pixel_file) as hdulist:
            bad_pixel = hdulist[1].data
        return bad_pixel

    @lru_cache()
    def _get_nonlin_data(self):
        """This helper function ensures that we only have to do the IO of this file once"""
        header = fits.getheader(self.nonlin_file)
        if "BETA" not in header:
            raise NotImplementedError(
                f"The {self.name} nonlinearity has not been measured; "
                f"`{self.nonlin_file}` is a placeholder."
            )
        return {
            "beta": header["BETA"] / u.adu,
            "beta_error": header["BETA_ERR"] / u.adu,
            "valid_max": header["VALIDMAX"] * u.adu,
        }

    def get_nonlin_parameters(self):
        """Get the nonlinearity coefficient.

        The model is S_measured = S - beta S^2, with S the signal above the
        reset level.

        Returns
        -------
        parameters : dict
            ``beta`` and ``beta_error`` (1/adu), and ``valid_max`` (adu),
            the largest signal of the calibration data.
        """
        return dict(self._get_nonlin_data())

    def get_nonlin(self, signal):
        """
        Get the linearized signal, S + beta S^2.

        Parameters
        ----------
        signal : npt.NDArray or astropy.Quantity
            Signal above the reset level in DN (adu or counts). Above
            ``valid_max`` (see `get_nonlin_parameters`) the model is
            extrapolated.

        Returns
        -------
        linear : npt.NDArray or astropy.Quantity
            Linearized signal, with the unit of ``signal``.
        """
        beta = self._get_nonlin_data()["beta"].value
        values = u.Quantity(signal).value
        linear = values + beta * values**2
        if isinstance(signal, u.Quantity):
            return linear * signal.unit
        return linear

    @lru_cache()
    def get_dark(self):
        with fits.open(self.dark_file) as hdulist:
            unit = u.Quantity(f"1 {hdulist[0].header['UNIT']}")
            value = hdulist[0].header["DARK"]
        return value * unit

    # @lru_cache()
    # def get_readnoise(self):
    #     with fits.open(self.readnoise_file) as hdulist:
    #         unit = u.Quantity(f"1 {hdulist[0].header['UNIT']}")
    #         value = hdulist[0].header["READNS"]
    #     return value * unit

    def get_readnoise(self, frmpcoad: int):
        """Return the expected read noise per pixel

        Parameters
        ----------
        frmpcoad: int
            The number of frames per coad in your data.
        """
        return (1 / np.sqrt(frmpcoad) * 2.5 + 0.6) * u.count / u.pixel

    @lru_cache()
    def get_bias(self):
        with fits.open(self.bias_file) as hdulist:
            unit = u.Quantity(f"1 {hdulist[1].header['UNIT']}")
            value = hdulist[1].data
        return value * unit

    @lru_cache()
    def get_bias_0d(self):
        with fits.open(self.bias_0d_file) as hdulist:
            unit = u.Quantity(f"1 {hdulist[1].header['TUNIT1']}".lower())
            value = hdulist[1].data[0][0]
        return value * unit

    @lru_cache()
    def get_gain(self):
        with fits.open(self.gain_file) as hdulist:
            unit = u.Quantity(f"1 {hdulist[0].header['UNIT']}")
            value = hdulist[0].header["GAIN"]
        return value * unit

    @lru_cache()
    def _get_throughput_data(self):
        """This helper function ensures that we only have to do the IO of this file once"""
        with fits.open(self.throughput_file) as hdulist:
            wav_grid, throughput = (
                u.Quantity(
                    hdulist[1].data["wavelength"], hdulist[1].header["TUNIT1"]
                ),
                u.Quantity(hdulist[1].data["throughput"]),
            )
        return wav_grid, throughput

    def get_throughput(self, wavelength):
        """
        Get the throughput of the detector.

        Parameters
        ----------
        wavelength : npt.NDArray
            Wavelength in microns as an `astropy.Quantity`

        Returns
        -------
        throughput : npt.NDArray
            Array of the throughput of the detector
        """
        wav_grid, throughput = self._get_throughput_data()
        return u.Quantity(
            np.interp(
                u.Quantity(wavelength, u.micron).value,
                wav_grid.to(u.micron).value,
                throughput.value,
            )
        )

    @lru_cache()
    def _get_qe_data(self):
        """This helper function ensures that we only have to do the IO of this file once"""
        with fits.open(self.qe_file) as hdulist:
            wav_grid, qe = (
                u.Quantity(
                    hdulist[1].data["wavelength"], hdulist[1].header["TUNIT1"]
                ),
                u.Quantity(hdulist[1].data["qe"], hdulist[1].header["TUNIT2"]),
            )
        return wav_grid, qe

    def get_qe(self, wavelength):
        """
        Get the quantum efficiency of the detector.

        Parameters
        ----------
        wavelength : npt.NDArray
            Wavelength in microns as an `astropy.Quantity`

        Returns
        -------
        qe : npt.NDArray
            Array of the quantum efficiency of the detector
        """
        wav_grid, qe = self._get_qe_data()
        return u.Quantity(
            np.interp(
                u.Quantity(wavelength, u.micron).value,
                wav_grid.to(u.micron).value,
                qe.value,
            ),
            qe.unit,
        )

    def get_sensitivity(self, wavelength):
        """
        Get the sensitivity of the detector.
        This is currently calculated from the throughput and QE.
        This is a theoretical sensitivity and is not "as measured".

        Parameters
        ----------
        wavelength : npt.NDArray
            Wavelength in microns as an `astropy.Quantity`

        Returns
        -------
        sensitivity : npt.NDArray
            Array of the sensitivity of the detector
        """

        A_primary = np.pi * ((43.5 * u.cm).to(u.m) / 2) ** 2
        A_secondary = np.pi * ((86 * u.mm).to(u.m) / 2) ** 2
        mirror_diameter = 2 * ((A_primary - A_secondary) / np.pi) ** 0.5

        def photon_energy(wavelength):
            """Converts photon wavelength to energy."""
            return ((h * c) / wavelength) * 1 / u.photon

        sed = 1 * u.erg / u.s / u.cm**2 / u.angstrom
        E = photon_energy(wavelength)
        telescope_area = np.pi * (mirror_diameter / 2) ** 2
        photon_flux_density = (
            telescope_area * sed * self.get_throughput(wavelength) / E
        ).to(u.photon / u.second / u.angstrom) * self.get_qe(wavelength)
        sensitivity = photon_flux_density / sed
        return sensitivity

    @lru_cache()
    def _get_vega_data(self):
        """This helper function ensures that we only have to do the IO of this file once"""
        df = pd.read_csv(
            f"{PACKAGEDIR}/data/external/vega.csv",
            header=None,
        )
        wavelength, spectrum = df.values.T
        wavelength *= u.angstrom
        spectrum *= u.erg / u.cm**2 / u.s / u.angstrom
        return wavelength, spectrum

    def get_zeropoint(self):
        """Returns the Vega magnitude system zeropoint of the detector."""
        wavelength, spectrum = self._get_vega_data()
        sens = self.get_sensitivity(wavelength)
        zeropoint = _trapezoid(spectrum * sens, wavelength) / _trapezoid(
            sens, wavelength
        )
        return zeropoint

    def get_wcs_from_SC(self, target_ra=0, target_dec=0, theta=0):
        """Create a WCS for this detector using roll of the spacecraft with convention roll is the angle of +Y from ECI North."""
        return self.get_wcs_from_VITL(
            target_ra=target_ra, target_dec=target_dec, theta=theta - 6.339
        )

    def get_wcs_from_SOC(self, target_ra=0, target_dec=0, theta=0):
        """Create a WCS for this detector using roll of the spacecraft with convention roll is the angle of +X from ECI North."""
        return self.get_wcs_from_VITL(
            target_ra=target_ra,
            target_dec=target_dec,
            theta=theta - 90 - 6.339,
        )

    def magnitude_to_flux(self, bp_mag):
        """Convert a magnitude to a flux. Must input a Gaia bp magnitude for accurate result."""
        zp = self._get_magnitude_to_flux_parameters()
        # flux = 0.5 * 10 ** ((np.polyval(poly.value, bp_mag)) / -2.5)
        flux = 10 ** ((bp_mag - zp) / -2.5)
        return flux

    def flux_to_magnitude(self, flux):
        """Convert a magnitude to a flux. Must input a Gaia bp magnitude for accurate result."""
        if isinstance(flux, u.Quantity):
            try:
                u.Quantity(flux, "count/s")
            except ValueError:
                raise ValueError("Flux must be in units of counts/s")
        zp = self._get_magnitude_to_flux_parameters()
        flux0 = 10 ** ((-zp) / -2.5)
        # flux = 0.5 * 10 ** ((np.polyval(poly.value, bp_mag)) / -2.5)
        mag = -2.5 * np.log10(u.Quantity(flux, "count/s").value / flux0)
        return mag

    @lru_cache()
    def _get_pixel_error_data(self):
        with fits.open(self.pixel_error_file) as hdulist:
            coeffs = np.asarray(
                [hdulist[0].header["error0"], hdulist[0].header["error1"]]
            )
        return coeffs

    def get_pixel_error(self, flux):
        """From a single pixel flux or brightness measurement creates an error estimate"""
        coeffs = self._get_pixel_error_data()
        errors = np.asarray(
            [np.atleast_1d(flux) ** idx for idx in np.arange(len(coeffs)) / 2]
        ).T.dot(coeffs)
        if isinstance(flux, u.Quantity):
            errors *= flux.unit
        return errors


class NIRDAReference(RefMixins):
    """Class for returning paths to the NIRDA reference data files.

    This class can only load objects or give file paths to objects that exist in the package. It can not make new objects.
    """

    @property
    def name(self):
        return "NIRDA"

    def __repr__(self):
        return "NIRDAReference Object"

    # def magnitude_to_flux(self, j_mag):
    #     """Convert a magnitude to a flux. Must input a 2MASS j magnitude for accurate result."""
    #     poly = self._get_magnitude_to_flux_parameters()
    #     flux = 0.5 * 10 ** ((np.polyval(poly.value, j_mag)) / -2.5)
    #     return flux * poly.unit

    @property
    def wavelength_prf_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "wavelength_prf.fits",
        )

    @property
    def pixel_position_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "pixel_position.fits",
        )

    @lru_cache()
    def _get_pixel_position_data(self):
        """This helper function ensures that we only have to do the IO of this file once"""
        with fits.open(self.pixel_position_file) as hdulist:
            wav_grid, pixel_position = (
                u.Quantity(
                    hdulist[1].data["wavelength"], hdulist[1].header["TUNIT2"]
                ),
                u.Quantity(
                    hdulist[1].data["pixel"],
                    hdulist[1].header["TUNIT1"],
                ),
            )
        # Wavelength falls with pixel to a minimum (0.805 um, blueward of
        # the band) and then rises; the rows past the minimum would make the
        # wavelength-to-pixel lookup ambiguous.
        keep = slice(None, np.argmin(wav_grid) + 1)
        return wav_grid[keep], pixel_position[keep]

    def get_position_from_wavelength(self, wavelength):
        """
        Get the pixel position on the detector given a wavelength.

        Parameters
        ----------
        wavelength : npt.NDArray
            Wavelength in microns as an `astropy.Quantity`

        Returns
        -------
        qe : npt.NDArray
            Array of the pixel positions
        """
        wav_grid, pixel_position = self._get_pixel_position_data()
        s = np.argsort(wav_grid)

        return u.Quantity(
            np.interp(
                u.Quantity(wavelength, u.micron).value,
                wav_grid.to(u.micron).value[s],
                pixel_position.value[s],
            )
            * u.pixel
        )

    def get_wavelength_from_position(self, pixel):
        """
        Get the wavelength of a pixel position on the detector.

        Parameters
        ----------
        pixel : npt.NDArray, u.Quantity
            Pixel as as an `astropy.Quantity`

        Returns
        -------
        wav : npt.NDArray, u.Quantity
            Array of the wavelength of the pixel position
        """
        wav_grid, pixel_position = self._get_pixel_position_data()
        s = np.argsort(pixel_position)

        return u.Quantity(
            np.interp(
                u.Quantity(pixel, u.pixel).value,
                pixel_position.value[s],
                wav_grid.value[s],
            )
            * wav_grid.unit
        )

    @property
    def psf_lobes_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "psf_lobes.fits",
        )

    @lru_cache()
    def _get_psf_lobe_data(self):
        """This helper function ensures that we only have to do the IO of this file once"""
        with fits.open(self.psf_lobes_file) as hdulist:
            header = hdulist[0].header
            table = hdulist["PSF LOBES"]
            data = {
                name.lower(): (
                    u.Quantity(table.data[name], table.columns[name].unit)
                    if table.columns[name].unit
                    else np.asarray(table.data[name])
                )
                for name in table.columns.names
            }
            data["reference_dt"] = header["REFDT"] * u.K
            data["dt99"] = header["DT99"] * u.K
        return data

    def get_psf_lobe_parameters(self):
        """Get the two-lobe PSF parameters per wavelength band.

        The NIRDA PSF has two lobes side by side across the dispersion.
        Their separation and Gaussian width (columns) are linear in the
        mirror temperature difference dT (primary minus secondary):
        value(dT) = value + value_per_dt (dT - reference_dt).

        Returns
        -------
        parameters : dict
            ``wavelength`` (micron); ``separation``, ``width`` and their
            residual ``*_scatter`` (pixel); ``separation_per_dt`` and
            ``width_per_dt`` (pixel / K); ``chunks`` (number of 5-minute
            fits per band); ``reference_dt`` and ``dt99`` (K, the 99th
            percentile of dT in flight since 2026-08-01).
        """
        return dict(self._get_psf_lobe_data())

    @property
    def spectrum_normalization_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "spectrum_normalization.fits",
        )

    @lru_cache()
    def _get_spectrum_normalization_data_per_pixel(self):
        """This helper function ensures that we only have to do the IO of this file once"""
        with fits.open(self.spectrum_normalization_file) as hdulist:
            pix_grid, sens = (
                u.Quantity(
                    hdulist[1].data["pixel"], hdulist[1].header["TUNIT1"]
                ),
                u.Quantity(
                    hdulist[1].data["sensitivity"],
                    hdulist[1].header["TUNIT3"],
                ),
            )
        return pix_grid, sens

    @lru_cache()
    def _get_spectrum_normalization_data_per_wavelength(self):
        """This helper function ensures that we only have to do the IO of this file once"""
        with fits.open(self.spectrum_normalization_file) as hdulist:
            wav_grid, sens = (
                u.Quantity(
                    hdulist[1].data["wavelength"], hdulist[1].header["TUNIT2"]
                ),
                u.Quantity(
                    hdulist[1].data["sensitivity"],
                    hdulist[1].header["TUNIT3"],
                ),
            )
        return wav_grid, sens

    def get_spectrum_normalization_per_wavelength(self, wavelength):
        """
        Get the quantum efficiency of the detector.

        Parameters
        ----------
        wavelength : npt.NDArray
            Wavelength position in microns as an `astropy.Quantity`

        Returns
        -------
        spectrum_normalization : npt.NDArray
            The normalization to convert between detector units and physical units
        """
        wav_grid, sens = self._get_spectrum_normalization_data_per_wavelength()
        return u.Quantity(
            np.interp(
                u.Quantity(wavelength, u.micron).value,
                wav_grid.to(u.micron).value,
                sens.value,
            ),
            sens.unit,
        )

    def get_spectrum_normalization_per_pixel(self, pixel):
        """
        Get the quantum efficiency of the detector.

        Parameters
        ----------
        wavelength : npt.NDArray
            Wavelength position in microns as an `astropy.Quantity`

        Returns
        -------
        spectrum_normalization : npt.NDArray
            The normalization to convert between detector units and physical units
        """
        pix_grid, sens = self._get_spectrum_normalization_data_per_pixel()
        return u.Quantity(
            np.interp(
                u.Quantity(pixel, u.pixel).value,
                pix_grid.to(u.pixel).value,
                sens.value,
            ),
            sens.unit,
        )

    def get_wcs_from_VITL(self, target_ra=0, target_dec=0, theta=0):
        return create_wcs(
            target_ra,
            target_dec,
            -theta - 90,
            naxis1=2048,
            naxis2=2048,
            crpix1=1781,
            crpix2=1085,
            pixel_scale=1.19 * u.arcsecond / u.pixel,
            xreflect=False,
            yreflect=False,
        )


class VISDAReference(RefMixins):
    """Class for returning paths to the VISDA reference data files.

    This class can only load objects or give file paths to objects that exist in the package. It can not make new objects.
    """

    @property
    def bias_0d_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "bias_0D.fits",
        )

    @property
    def name(self):
        return "VISDA"

    def __repr__(self):
        return "VISDAReference Object"

    def get_wcs_from_VITL(self, target_ra=0, target_dec=0, theta=0):
        return create_wcs(
            target_ra,
            target_dec,
            -theta,
            naxis1=2048,
            naxis2=2048,
            crpix1=1024 + 4,
            crpix2=1024,
            pixel_scale=(0.78301 * u.arcsecond / u.pixel),
            xreflect=False,
            yreflect=False,
        )

    @lru_cache()
    def _get_stripes_data(self):
        """This helper function ensures that we only have to do the IO of this file once"""
        with fits.open(self.stripes_file) as hdulist:
            stripes = hdulist[1].data
        return stripes

    def get_stripes(self):
        """Returns simple 1D stripe bias"""
        stripes = self._get_stripes_data()
        return stripes[None, :] * np.ones((2048, 2048))

    @property
    def stripes_file(self):
        return os.path.join(
            PACKAGEDIR,
            "data",
            self.name.lower(),
            "stripes.fits",
        )
