"""
File: interpreter-examples.py
Description: This script creates example BIAS programs.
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
from pathlib import Path

import bs_fits_file_functions as fff
import numpy as np
from astropy.io import fits
from astropy.io.fits.verify import VerifyError

# import src.python.bs_fits_header_functions as fhf

# Instantiate a global Numpy random number generator.
rng = np.random.default_rng(seed=117)

# Instantiate a global SPDX header.
spdx_header = (
    #        1         2         3         4         5         6         7         8
    # 345678901234567890123456789012345678901234567890123456789012345678901234567890
    "SPDX-License-Identifier: Apache-2.0",
    "Copyright (c) 2026 Travis Stenborg",
    "",
    "Licensed under the Apache License, Version 2.0 (the 'License');",
    "you may not use this file except in compliance with the License.",
    "You may obtain a copy of the License at",
    "",
    "    https://apache.org/licenses/LICENSE-2.0",
    "",
    "Unless required by applicable law or agreed to in writing, software",
    "distributed under the License is distributed on an 'AS IS' BASIS,",
    "WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.",
    "See the License for the specific language governing permissions and",
    "limitations under the License.",
)

# Get the directory of the current script.
try:
    dir_current = Path(__file__).resolve().parent
except NameError as exc:
    # Handle incompatible execution from a notebook or interactive shell.
    # N.B. They can't use __file__ successfully.
    raise RuntimeError("Run this from a file, not an interactive session.") from exc
# Get a handle on the "examples" directory.
dir_examples = dir_current.parent.parent / "examples"
dir_examples.mkdir(exist_ok=True)


###############################################################################
###############################################################################


@dataclass(frozen=True)
class Block:
    """
    Describes a rectangular region, a "block", within a pixel array.

    Attributes
    ----------
    x0 : int
        X coordinate of the lower-left corner in FITS image coordinates.

    y0 : int
        Y coordinate of the lower-left corner in FITS image coordinates.

    width : int
        Width of the block.

    height : int
        Height of the block.

    Notes
    -----
    Caveat: FITS enumerates pixel grids from 0,0 (zero-based indexing).
            SAOImageDS9 enumerates pixel grids from 1,1 (one-based indexing).

    For example, a block with a lower-left corner of (x0=4, y0=4) will appear
    in SAOImageDS9 with a lower-left corner at (x=5, y=5).
    """

    x0: int
    y0: int
    width: int
    height: int


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _example_file(filename: str) -> Path:
    return dir_examples / filename


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _set_block(
    pixel_array: np.ndarray,
    block: Block,
    val_low: int,
    val_high: int,
) -> np.ndarray:
    """
    This function assigns random values to elements of a 2D array.
    It's intended to be a helper function to write pixel blocks in FITS files.

    Parameters
    ----------
    pixel_array : numpy.ndarray (i.e., a NumPy n-dimensional array.)
        A 2D array holding pixel data for a FITS file.

    block : Block
        Metadata used to construct a pixel block.

    val_low : int
        An RNG lower bound. Values will be greater than or equal to this.

    val_high : int
        An RNG upper bound. Values will generally be less than this.
        Occasional floating-point rounding will yield values equal to this.

    Returns
    -------
    numpy.ndarray
        A 2D array holding some randomised pixel data for a FITS file.
    """

    # Set a specified block of pixels to random, but bounded, values.
    for y in range(block.y0, block.y0 + block.height):
        for x in range(block.x0, block.x0 + block.width):
            pixel_array[y, x] = rng.uniform(val_low, val_high)
    return pixel_array


###############################################################################
###############################################################################

# ##############################################################################
# Create a new FITS file tiny-adder.fits.
file_target = _example_file("tiny-adder.fits")
fff.create_fits(
    file_target,
    info=fff.BiasHeaderInfo(
        program_name="TinyAdder",
        program_descrip="Compute R0 = R1 + R2.",
        ep_dir="RIGHT",
        new_comment=spdx_header,
    ),
    height=30,
    width=30,
)

# Prepare BIAS program data for the BIASDATA extension.
# Try R0 = R1 + R2, with R1 = 100, R2 = 17.
new_data = [100.0, 17.0]

# Implement a 30 x 30 image.
width, height = 30, 30
image = rng.integers(24576, 65535, size=(height, width), dtype=np.uint16)

# Configure R0 = R1 + R2.
#
# ARRLOAD: Get R1 data.
# ARRLOAD(register, array_id, index).
#
# ARRLOAD opcode region (3x3 at 3–6, 14–16).
image = _set_block(
    image,
    Block(x0=4, y0=14, width=3, height=3),
    val_low=512,
    val_high=639,
)
# R1 operand (2x2 at 8-9, 14-15).
image = _set_block(
    image,
    Block(x0=8, y0=14, width=2, height=2),
    val_low=4196,
    val_high=4295,
)
# ARR0 operand (2x2 at 5-6, 11-12).
image = _set_block(
    image,
    Block(x0=5, y0=11, width=2, height=2),
    val_low=8192,
    val_high=8291,
)
# Array Index 0 operand (2x2 at 1-2, 14-15).
image = _set_block(
    image,
    Block(x0=1, y0=14, width=2, height=2),
    val_low=12288,
    val_high=12347,
)

# ARRLOAD: Get R2 data.
# ARRLOAD(register, array_id, index).
#
# ARRLOAD opcode region (3x3 at 15–17, 14–16).
image = _set_block(
    image,
    Block(x0=15, y0=14, width=3, height=3),
    val_low=512,
    val_high=639,
)
# R2 operand (2x2 at 16-17, 11-12).
image = _set_block(
    image,
    Block(x0=16, y0=11, width=2, height=2),
    val_low=4296,
    val_high=4395,
)
# ARR0 operand (2x2 at 12-13, 14-15).
image = _set_block(
    image,
    Block(x0=12, y0=14, width=2, height=2),
    val_low=8192,
    val_high=8291,
)
# Array Index 1 operand (2x2 at 16-17, 18-19).
image = _set_block(
    image,
    Block(x0=16, y0=18, width=2, height=2),
    val_low=12348,
    val_high=12407,
)

# ADD (register_destination, register_source_a, register_source_b).
#
# ADD opcode region (3x3 at 23–25, 14–16).
image = _set_block(
    image,
    Block(x0=23, y0=14, width=3, height=3),
    val_low=0,
    val_high=41,
)
# R0 operand (2x2 at 27-28, 14–15).
image = _set_block(
    image,
    Block(x0=27, y0=14, width=2, height=2),
    val_low=4096,
    val_high=4195,
)
# R1 operand (2x2 at 24–25, 11–12).
image = _set_block(
    image,
    Block(x0=24, y0=11, width=2, height=2),
    val_low=4196,
    val_high=4295,
)
# R2 operand (2x2 at 20–21, 14–15).
image = _set_block(
    image,
    Block(x0=20, y0=14, width=2, height=2),
    val_low=4296,
    val_high=4395,
)

try:
    with fits.open(file_target, mode="update") as hdul:  # Write mode.
        # It's assumed the context manager will close the file.
        # I.e., hdul.close() isn't necessary.

        # Add the new program data; overwrite the existing zero-row table
        # structure in BIASDATA.
        #
        # BINTABLE format code guide:
        #     "D": 64-bit floating-point value (double precision).
        #     "I": 16-bit signed integer.
        #     "J": 32-bit signed integer.
        #     "PD()": a variable-length array of 64-bit floating-point values.

        col1 = fits.Column(name="CONST_ID", format="I", array=np.array([0]))
        col2 = fits.Column(name="VALUE", format="D", array=np.array([0.0]))
        col3 = fits.Column(name="ARR_ID", format="I", array=np.array([0]))
        col4 = fits.Column(
            name="DATA",
            format="PD()",
            array=[np.asarray(new_data, dtype=np.float64)],
        )
        col5 = fits.Column(name="TABLE_ID", format="I", array=np.array([0]))
        col6 = fits.Column(name="ROW_INDEX", format="J", array=np.array([0]))
        col7 = fits.Column(
            name="COL_DATA",
            format="PD()",
            array=[np.array([0.0, 0.0], dtype=np.float64)],
        )
        hdul["BIASDATA"] = fits.BinTableHDU.from_columns(
            [col1, col2, col3, col4, col5, col6, col7],
            name="BIASDATA",
        )

        # Write the new image data.
        hdul[0].data = image

except FileNotFoundError:
    # Handle a missing file.
    print(f"Could not find the file: {file_target}")
except (OSError, VerifyError) as exc:
    # Handle an invalid or unreadable file.
    print(f"Could not read the FITS file {file_target}: {exc}")
# ##############################################################################

# ##############################################################################
# Create a new FITS file array-manipulator.fits.
file_target = _example_file("array-manipulator.fits")
fff.create_fits(
    file_target,
    info=fff.BiasHeaderInfo(
        program_name="ArrayManipulator",
        program_descrip="Testing array manipulation.",
        ep_dir="RIGHT",
        new_comment=spdx_header,
    ),
)

# <Implement a custom image size here, if desired. Default is 100 x 100 pixels.>
# <Configure regions for BIAS opcodes and operands here.>
# <Save BIAS instructions, FITS headers and BIASDATA extension content here.>
# ##############################################################################

# ##############################################################################
# Create a new FITS file table-reader.fits.
file_target = _example_file("table-reader.fits")
fff.create_fits(
    file_target,
    info=fff.BiasHeaderInfo(
        program_name="TableReader",
        program_descrip="Testing table reading.",
        ep_dir="RIGHT",
        new_comment=spdx_header,
    ),
)

# <Implement a custom image size here, if desired. Default is 100 x 100 pixels.>
# <Configure regions for BIAS opcodes and operands here.>
# <Save BIAS instructions, FITS headers and BIASDATA extension content here.>
# ##############################################################################

# ##############################################################################
# Create a new FITS file looper.fits.
file_target = _example_file("looper.fits")
fff.create_fits(
    file_target,
    info=fff.BiasHeaderInfo(
        program_name="Looper",
        program_descrip="Testing looping.",
        ep_dir="RIGHT",
        new_comment=spdx_header,
    ),
)

# <Implement a custom image size here, if desired. Default is 100 x 100 pixels.>
# <Configure regions for BIAS opcodes and operands here.>
# <Save BIAS instructions, FITS headers and BIASDATA extension content here.>
# ##############################################################################

# ##############################################################################
# Create a new FITS file conditional-tester.fits.
file_target = _example_file("conditional-tester.fits")
fff.create_fits(
    file_target,
    info=fff.BiasHeaderInfo(
        program_name="ConditionalTester",
        program_descrip="Testing conditional operations.",
        ep_dir="RIGHT",
        new_comment=spdx_header,
    ),
)

# <Implement a custom image size here, if desired. Default is 100 x 100 pixels.>
# <Configure regions for BIAS opcodes and operands here.>
# <Save BIAS instructions, FITS headers and BIASDATA extension content here.>
# ##############################################################################

# ##############################################################################
# Create a new FITS file n-body-simulation.fits.
file_target = _example_file("n-body-simulation.fits")
fff.create_fits(
    file_target,
    info=fff.BiasHeaderInfo(
        program_name="NBodySim",
        program_descrip="A Solar System gravitational n-body-simulator.",
        ep_dir="RIGHT",
        new_comment=spdx_header,
    ),
)

# <Implement a custom image size here, if desired. Default is 100 x 100 pixels.>
# <Configure regions for BIAS opcodes and operands here.>

# Proposed program logic:
# a) Load body data and compute acceleration using array ops.
# b) Update velocities and positions.
# c) Sample dynamical system properties.
# d) Checks loop condition (is time < T?) and jumps back if necessary.
#    Consider implementing this with a CJUMP opcode.
# e) Halts.
#    Consider implementing this with a HALT opcode

# Set FITS BIASDATA values for the n-body simulation file.
try:
    with fits.open(file_target, mode="update") as hdul:  # Write mode.
        # It's assumed the context manager will close the file.
        # I.e., hdul.close() isn't necessary.

        # Add data to the BIASDATA extension.

        # Add simulation parameters to the constants section.
        new_const_id = np.array([0, 1, 2, 3])
        new_value = np.array(
            [
                6.672e-20,  # Gravitational constant in km^3 kg^-1 s^-2 units.
                200000,  # Timespan: 200,000 years.
                0.01,  # Time step: 0.01 years.
                10,  # Sampling period: 10 years.
            ]
        )

        # Add planetary data to the arrays section.
        # Assumes time = 1900-01-01 TDB.
        new_arr_id = np.array([0, 1, 2, 3, 4, 5, 6, 7, 8])
        new_data = [
            np.array(
                [  # Sun
                    1988410e24,  # mass (kg)
                    4.761963871120387e05,  # initial x position (km)
                    9.523876338624872e05,  # initial y position (km)
                    -1.544065951675491e04,  # initial z position (km)
                    -1.272933927330216e-02,  # initial x velocity (km/s)
                    6.550380795320231e-03,  # initial y velocity (km/s)
                    3.027644124585752e-04,  # initial z velocity (km/s)
                ],
                dtype=np.float64,
            ),
            np.array(
                [  # Mercury
                    3.302e23,  # mass (kg)
                    -5.747481862283935e07,  # initial x position (km)
                    -2.338040142755796e07,  # initial y position (km)
                    3.334080318321696e06,  # initial z position (km)
                    8.783224750911277e00,  # initial x velocity (km/s)
                    -4.276529768588453e01,  # initial y velocity (km/s)
                    -4.297697797787629e00,  # initial z velocity (km/s)
                ],
                dtype=np.float64,
            ),
            np.array(
                [  # Venus
                    48.685e23,  # mass (kg)
                    1.051728987817509e08,  # initial x position (km)
                    -2.802180447477704e07,  # initial y position (km)
                    -6.455189145877369e06,  # initial z position (km)
                    9.144369002173933e00,  # initial x velocity (km/s)
                    3.360335805976070e01,  # initial y velocity (km/s)
                    -7.919179449000069e-02,  # initial z velocity (km/s)
                ],
                dtype=np.float64,
            ),
            np.array(
                [  # Earth
                    5.97219e24,  # mass (kg)
                    2.897775951745683e07,  # initial x position (km)
                    1.450678485821868e08,  # initial y position (km)
                    1.656465012631565e04,  # initial z position (km)
                    -2.969865396388122e01,  # initial x velocity (km/s)
                    -6.068632814738924e00,  # initial y velocity (km/s)
                    -2.840161309361822e-03,  # initial z velocity (km/s)
                ],
                dtype=np.float64,
            ),
            np.array(
                [  # Mars
                    6.4171e23,  # mass (kg)
                    6.560621201902024e07,  # initial x position (km)
                    -2.013804726183062e08,  # initial y position (km)
                    -5.861684456279993e06,  # initial z position (km)
                    2.398172472112408e01,  # initial x velocity (km/s)
                    9.499699854641330e00,  # initial y velocity (km/s)
                    -3.961111227016212e-01,  # initial z velocity (km/s)
                ],
                dtype=np.float64,
            ),
            np.array(
                [  # Jupiter
                    18.9819e26,  # mass (kg)
                    -4.507168800539555e08,  # initial x position (km)
                    -6.662829653700871e08,  # initial y position (km)
                    1.282072493757635e07,  # initial z position (km)
                    1.066614923748670e01,  # initial x velocity (km/s)
                    -6.701521815945568e00,  # initial y velocity (km/s)
                    -2.119778192077169e-01,  # initial z velocity (km/s)
                ],
                dtype=np.float64,
            ),
            np.array(
                [  # Saturn
                    5.6834e26,  # mass (kg)
                    -5.442126002708497e07,  # initial x position (km)
                    -1.503755597849531e09,  # initial y position (km)
                    2.864510714837795e07,  # initial z position (km)
                    9.117551882521004e00,  # initial x velocity (km/s)
                    -3.879426437980927e-01,  # initial y velocity (km/s)
                    -3.545008708507308e-01,  # initial z velocity (km/s)
                ],
                dtype=np.float64,
            ),
            np.array(
                [  # Uranus
                    86.813e24,  # mass (kg)
                    -9.688110150097193e08,  # initial x position (km)
                    -2.669883029437498e09,  # initial y position (km)
                    2.642036538347960e06,  # initial z position (km)
                    6.349053756932797e00,  # initial x velocity (km/s)
                    -2.639910637319419e00,  # initial y velocity (km/s)
                    -9.242949858849880e-02,  # initial z velocity (km/s)
                ],
                dtype=np.float64,
            ),
            np.array(
                [  # Neptune
                    102.409e24,  # mass (kg)
                    2.270976036581938e08,  # initial x position (km)
                    4.462794786742205e09,  # initial y position (km)
                    -9.712157947093439e07,  # initial z position (km)
                    -5.460349563110085e00,  # initial x velocity (km/s)
                    3.110265868737201e-01,  # initial y velocity (km/s)
                    1.190867052115150e-01,  # initial z velocity (km/s)
                ],
                dtype=np.float64,
            ),
        ]
        ########################################################################

        # Overwrite the existing zero-row table structure.
        existing_columns = hdul["BIASDATA"].columns
        NUM_CONSTANTS = len(new_const_id)
        NUM_ARRAYS = len(new_arr_id)
        NUM_ROWS = NUM_CONSTANTS + NUM_ARRAYS
        new_hdu = fits.BinTableHDU.from_columns(
            existing_columns,
            nrows=NUM_ROWS,
            name="BIASDATA",
        )

        # Populate the constants section.
        for i in range(NUM_CONSTANTS):
            row = i
            new_hdu.data["CONST_ID"][row] = new_const_id[i]
            new_hdu.data["VALUE"][row] = new_value[i]  # Simulation parameters.
            new_hdu.data["ARR_ID"][row] = -1
            new_hdu.data["DATA"][row] = np.array([0.0])
            new_hdu.data["TABLE_ID"][row] = -1
            new_hdu.data["ROW_INDEX"][row] = 0
            new_hdu.data["COL_DATA"][row] = np.array([0.0])

        # Populate the arrays section.
        for i in range(NUM_ARRAYS):
            row = NUM_CONSTANTS + i
            new_hdu.data["CONST_ID"][row] = -1
            new_hdu.data["VALUE"][row] = 0.0
            new_hdu.data["ARR_ID"][row] = new_arr_id[i]
            new_hdu.data["DATA"][row] = new_data[i]  # Planetary data.
            new_hdu.data["TABLE_ID"][row] = -1
            new_hdu.data["ROW_INDEX"][row] = 0
            new_hdu.data["COL_DATA"][row] = np.array([0.0])

        hdul["BIASDATA"] = new_hdu

except FileNotFoundError:
    # Handle a missing file.
    print(f"Could not find the file: {file_target}")
except (OSError, VerifyError) as exc:
    # Handle an invalid or unreadable file.
    print(f"Could not read the FITS file {file_target}: {exc}")
# ##############################################################################

print("Instantiation complete.")
