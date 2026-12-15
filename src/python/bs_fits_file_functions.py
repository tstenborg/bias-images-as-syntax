"""
File: bs_fits_file_functions.py
Description: This script provides general functions for working with FITS files.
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

from dataclasses import dataclass
from os import PathLike
from pathlib import Path

import bs_fits_header_functions as fhf
import numpy as np
from astropy.io import fits


@dataclass(frozen=True)
class BiasHeaderInfo:
    """Metadata used to populate the primary BIAS FITS header."""

    program_name: str
    program_descrip: str
    ep_dir: str = "RIGHT"
    new_comment: tuple[str, ...] | None = None


###############################################################################
###############################################################################


def _create_biasdata_hdu() -> fits.BinTableHDU:
    """Create an empty BIASDATA extension."""

    columns = [
        # Prepare the binary-table BIASDATA constants section.
        #
        # N.B. format="I" specifies 16-bit integers; supports 65,535 constant IDs.
        # N.B. format="D" specifies 64-bit floats.
        #
        fits.Column(name="CONST_ID", format="I"),
        fits.Column(name="VALUE", format="D"),
        #
        # Optional synthetic data instantiation.
        # # fits.Column(name="CONST_ID", format="I", array=np.array([0, 1, 2]))
        # # fits.Column(name="VALUE", format="D", array=np.array([0.001, 1.0, 6.674E-11]))
        #
        # Prepare the binary-table BIASDATA arrays section.
        #
        # N.B. format="I" specifies 16-bit integers; supports 65,535 array IDs.
        # N.B. format="PD()" specifies a variable length array of 64-bit floats.
        #
        fits.Column(name="ARR_ID", format="I"),
        fits.Column(name="DATA", format="PD()"),
        #
        # Optional synthetic data instantiation.
        # # fits.Column(name="ARR_ID", format="I", array=np.array([0, 1, 2]))
        # # fits.Column(
        # #     name="DATA",
        # #     format="PD()",
        # #     array=[np.asarray([[1.0, 2.0, 3.0], [0.5, 0.5, 0.5], [10.0]], dtype=np.float64)],
        # )
        #
        # Prepare the binary-table BIASDATA tables section.
        #
        # N.B. format="I" specifies 16-bit integers; supports 65,535 table IDs.
        # N.B. format="J" specifies 32-bit integers; supports 4,294,967,295 row indices.
        # N.B. format="PD()" specifies a variable length array of 64-bit floats.
        #
        fits.Column(name="TABLE_ID", format="I"),
        fits.Column(name="ROW_INDEX", format="J"),
        fits.Column(name="COL_DATA", format="PD()"),
        #
        # Optional synthetic data instantiation.
        # # fits.Column(name="TABLE_ID", format="I", array=np.array([0, 0, 1]))
        # # fits.Column(name="ROW_INDEX", format="J", array=np.array([0, 1, 0]))
        # # fits.Column(
        # #     name="COL_DATA",
        # #     format="PD()",
        # #     array=[
        # #         np.array(
        # #             [[0.2, 6.0, 2001.0], [0.3, 7.0, 2010.0], [117.0]],
        # #             dtype=np.float64,
        # #         )
        # #     ],
        # )
    ]

    return fits.BinTableHDU.from_columns(columns, name="BIASDATA")


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _create_primary_hdu(height: int, width: int) -> fits.PrimaryHDU:
    """Create a primary image HDU containing synthetic BIAS background data."""

    # Generate random numbers to represent 16-bit pixel intensities.
    # Save them into a two-dimensional array.
    # Give them the "background" range for a BIAS program (24576-65535).

    rng = np.random.default_rng()

    data_matrix = rng.integers(
        low=24576,
        high=65535,
        size=(height, width),
    )

    return fits.PrimaryHDU(data=data_matrix)


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _populate_primary_header(
    header: fits.Header,
    info: BiasHeaderInfo,
) -> None:
    """Populate BIAS-specific FITS header entries."""

    fhf.set_key(
        header=header,
        key="BS_BIAS",
        value=True,
        comment="This FITS file is a BIAS program.",
    )

    fhf.set_key(
        header=header,
        key="BS_DESC",
        value=info.program_descrip,
    )

    fhf.set_key(
        header=header,
        key="BS_EPDIR",
        value=info.ep_dir,
        comment="Execution pointer initial direction.",
    )

    # Flag existence of the BIASDATA extension in the primary extension header.
    fhf.set_key(
        header=header,
        key="BS_EXTEN",
        value="BIASDATA",
        comment="BIAS data sidecar (binary table) extension.",
    )

    fhf.set_key(
        header=header,
        key="BS_NAME",
        value=info.program_name,
    )

    fhf.set_key(
        header=header,
        key="BS_VERSN",
        value=1.0,
        comment="BIAS version.",
    )

    # Optionally, add an SPDX header.
    if info.new_comment is not None:
        for line in info.new_comment:
            header.add_comment(line)


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def create_fits(
    file_name: str | PathLike[str],
    info: BiasHeaderInfo,
    *,
    height: int = 100,
    width: int = 100,
) -> None:
    """
    Create a FITS file with synthetic data.

    Parameters
    ----------
    file_name : str | os.PathLike[str].
        A file path and file name for the new FITS file.
        It should end in ".fits", e.g., "data/newfile.fits".

    info : BiasHeaderInfo
        Metadata used to populate the BIAS FITS header, including the program
        name, description, execution pointer configuration, and optional
        comment lines.

    height : int
        Image height in pixels.

    width : int
        Image width in pixels.


    Returns
    -------
    None

    Raises
    ------
    ValueError
        If the file path and file name doesn't specify a FITS file type.
    """

    # Convert the file string to a Path and check the suffix (case-insensitive).
    path = Path(file_name)
    if path.suffix.lower() != ".fits":
        message = f"Invalid file extension. Expected '.fits', got '{path.suffix}'"
        raise ValueError(message)

    # Create a FITS primary header data unit (HDU) to hold the pixel data.
    primary_hdu = _create_primary_hdu(height=height, width=width)

    # Create a BIASDATA extension.
    table_hdu = _create_biasdata_hdu()

    # Populate primary extension header keys.
    _populate_primary_header(
        header=primary_hdu.header,
        info=info,
    )

    # Create a HDU list to contain the HDUs, then save it to a new FITS file.
    fits.HDUList([primary_hdu, table_hdu]).writeto(path, overwrite=False)


###############################################################################
###############################################################################
