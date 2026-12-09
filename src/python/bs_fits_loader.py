"""
File: bs_fits_loader.py
Description: This script loads data and metadata from a FITS file.
"""

# SPDX-License-Identifier: Apache-2.0
# Copyright (c) 2026 Travis Stenborg
#
# Licensed under the Apache License, Version 2.0 (the "License");
# you may not use this file except in compliance with the License.
# You may obtain a copy of the License at
#
#     https://apache.org/licenses/LICENSE-2.0
#
# Unless required by applicable law or agreed to in writing, software
# distributed under the License is distributed on an "AS IS" BASIS,
# WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
# See the License for the specific language governing permissions and
# limitations under the License.

from typing import Protocol

import bs_validation
import numpy as np
from astropy.io import fits
from astropy.io.fits import Header


class HasFitsHeader(Protocol):  # pylint: disable=too-few-public-methods
    """
    This structural protocol represents an object that provides an Astropy FITS
    header through a 'header' attribute.

    This protocol is used for type checking and validation of FITS HDU-like
    objects. Any object exposing a 'header' attribute containing an
    astropy.io.fits.Header instance satisfies this protocol, regardless of
    its concrete type.

    Attributes
    ----------
    header : astropy.io.fits.Header
        The FITS header associated with the object.
    """

    header: Header


###############################################################################
###############################################################################


def _validate_hdu(hdu: HasFitsHeader) -> None:
    """
    Validate that an object has a 'header' attribute containing an Astropy FITS
    Header.

    Parameters
    ----------
    hdu : HasFitsHeader
        A FITS header data unit.

    Returns
    -------
    None

    Raises
    ------
    AttributeError
        Raised if the input object does not have a 'header' attribute.

    TypeError
        Raised if the input object does not hold an Astropy FITS Header in its
        'header' attribute.
    """
    try:
        header = hdu.header
    except AttributeError:
        raise AttributeError("The input HDU must have a 'header' attribute.") from None

    if not isinstance(header, Header):
        raise TypeError("The 'header' attribute must contain a FITS Header.")


###############################################################################
###############################################################################


def load_bias_fits(hdul: fits.HDUList):
    """
    Load image data and metadata from a BIAS FITS file.

    Returns
    -------
    image : numpy.ndarray
        The primary HDU image data.

    header : astropy.io.fits.Header
        The primary HDU header.

    biasdata_hdu : fits.ImageHDU | None
        The BIASDATA extension HDU if present, otherwise None.
    """
    try:
        # Ensure FITS header keywords meet the BIAS specification.
        primary = hdul[0]
        _validate_hdu(primary)
        header = primary.header
        bs_validation.validate_bias_header(header)

    except bs_validation.BIASHeaderValidationError as e:
        print(f"Validation Error: {e}")

    # Collect primary HDU bias frame data and metadata.
    image = primary.data.astype(np.uint16)

    # BIASDATA extension.
    biasdata_hdu = None
    for hdu in hdul[1:]:
        if hdu.header.get("EXTNAME") == "BIASDATA":
            biasdata_hdu = hdu
            break

    return image, header, biasdata_hdu
