v3.0.0 (in development)
-----------------------
- Added ``docs/example-reference-products.ipynb``: flat, bad pixels, nonlinearity, wavelength, sensitivity and PSF lobes
- New NIRDA product ``psf_lobes.fits`` v1.0.0: two-lobe PSF separation and width per band and their change with mirror dT; added ``get_psf_lobe_parameters``
- Fixed ``get_zeropoint`` under numpy 2.4 (``np.trapz`` was removed)
- Measured NIRDA nonlinearity (beta = 2.6e-6 /DN) replaces the dummy file; added ``get_nonlin`` and ``get_nonlin_parameters``
- NIRDA bad-pixel map v0.2.0: ``NEIGHBOR`` bit (value 2) on the 4 neighbors of ``BAD`` pixels
- NIRDA pixel positions v2.0.1: wavelengths fitted to six CALSPEC stars (trace 1.2% longer); ``Pixel`` unit is now pixel
- NIRDA flat v0.2.0: Penguin 120 K pixel-to-pixel flat in the science window, ones elsewhere
- Fixed ``VISDAReference.get_pixel_error`` (no ``pixel_error_file``)
- ``get_position_from_wavelength`` ignores the pixel-position rows past the blue turnover (0.805 um)
- ``create_dummy_reference_products`` no longer overwrites files that are not dummies

v2.9.4
------
- Allowed Python 3.13 and 3.14

v2.9.2
------
- Updated sensitivity function

v2.9.0
------

- Updated PRF models
- Updated magnitude conversions
- Added simple error files which will be refined later

v2.6.0
------

- Updated PRF functions using July/August data

v2.6.0
------

- Updated names for wavelength function
- Updated wavelength solution

v2.3.2
------

- Fixed bug in prf file subpixel size

v2.3.0
------

- Added magnitude conversions

v2.2.0
------

- Added two basic PRF models
- Fixed paths for Windows OS

v2.1.0
------

- Added bad pixel map for NIRDA


v2.0.1
------

- Added stripes for bias
- Added WCS for SOC to calculate projected Pandora image based on their roll



v1.1.0
------

- Added simple implementations of WCS from VITL


v0.2.0
------

- Adding "spectrum normalization" dummy file.

v0.1.3
------

- Bugfix incorrect errors in some dummy files
- Added more `get_` functions

v0.1.2
------

- Bugfix halved mirror diameter, mirror diameter is now correct!

v0.1.1
------

- Fixed broken path to vega file

v0.1.0
------

- Initial commit of `pandoraref`
