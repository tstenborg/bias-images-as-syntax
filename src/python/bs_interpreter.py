"""
File: bs_interpreter.py
Description: This script implements a BIAS interpreter.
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

import argparse

import bs_validation
from astropy.io import fits
from astropy.io.fits.verify import VerifyError
from bs_biasdata_loader import load_biasdata
from bs_ep_runtime import RuntimeState
from bs_fits_header_functions import get_key
from bs_fits_loader import load_bias_fits
from bs_instruction_builder import build_instructions
from bs_regions import detect_regions


def main():
    """
    This function executes the BIAS Python interpreter.
    """
    # Initialisation steps.
    #
    # - Open a BIAS FITS file.
    #
    # - Load sidecar data and metadata into floating-point registers and arrays.
    #     a) Parse BIAS header keys.
    #     b) Load BIASDATA extension (arrays, tables, constants).
    #
    # - Inspect pixels of the primary extension.
    #     a) Scan the bias frame image.
    #     b) Use a flood‑fill algorithm to find regions.
    #     c) Compute each region's centroid.
    #     d) Compute each region's mean pixel intensity.
    #     e) Classify regions using opcode and operand pixel intensity mappings.
    #     f) Build a region graph.
    #         - For each opcode region, find connected operand regions.
    #         - Verify no operands are connected to each other.
    #         - Sort operands by angle.
    #     g) Build instruction objects, each with properties specifying:
    #            - region ID
    #            - region centroid (x, y)
    #            - opcode
    #            - zero or more sorted operands
    #     h) Identify a program entry region.
    #     i) Initialise the execution pointer state.

    # Execution steps.
    #
    # - Execute the program entry operation.
    #
    # - While not halted:
    #     a) Move the execution pointer pixel by pixel.
    #     b) When entering a new opcode region, execute its associated instruction.

    # It's assumed the FITS file name holding the BIAS program is passed as an
    # input parameter.
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "fits_file",
        type=bs_validation.validate_file_name,
        help="path to an existing FITS file",
    )
    args = parser.parse_args()

    # Get the directory of the current script.
    # #try:
    # #    dir_current = Path(__file__).resolve().parent
    # #except NameError as exc:
    # #    # Handle incompatible execution from a notebook or interactive shell.
    # #    # N.B. They can't use __file__ successfully.
    # #   #raise RuntimeError("Run this from a file, not an interactive session.") from exc

    # Read FITS files from the data directory.
    # Assume the directory structure is such that:
    #     dir_current = /python
    #     dir_current.parent = /src/python
    #     dir_current.parent.parent = ./src/python

    # Open the FITS file.
    # N.B. Here hdul.close() is called automatically when the block exits,
    #      regardless of whether it exits normally or because of an exception.
    try:
        # with fits.open(args.fits_file, mode="update") as hdul:  # Write mode.
        with fits.open(args.fits_file) as hdul:  # Read mode (default).
            # Load the FITS data and metadata.
            image, header, biasdata_hdu = load_bias_fits(hdul)
            constants, arrays, tables = load_biasdata(biasdata_hdu)
            biasdir = get_key(
                header=header,
                key="BS_EPDIR",
                default="RIGHT",
            )
    except FileNotFoundError:
        # Handle a missing file.
        print(f"Could not find the file: {args.fits_file}")
        return
    except (OSError, VerifyError) as exc:
        # Handle an invalid or unreadable file.
        print(f"Could not read the FITS file {args.fits_file}: {exc}")
        return

    # Scan the BIAS FITS file and generate regions.
    regions, assigned = detect_regions(image)

    # If no BIAS regions were detected, exit.
    # N.B. Dictionaries like "regions" are truthy.
    if not regions:
        print("No BIAS regions detected.")
        return

    # Generate instructions from the regions.
    instructions = build_instructions(regions)

    # Instantiate and execute a new BIAS runtime.
    rt = RuntimeState(instructions, regions, assigned, biasdir=biasdir)
    rt.memory.constants.update(constants)
    rt.memory.arrays.update(arrays)
    rt.memory.tables.update(tables)
    rt.run()

    # Print the runtime state to view the program result.
    # print(f"Runtime state arrays: {rt.memory.arrays}")
    # print(f"Runtime state constants: {rt.memory.constants}")
    # print(f"Runtime state registers: {rt.memory.registers}")
    # print(f"Runtime state tables: {rt.memory.tables}\n")

    print(
        f"BIAS result: {rt.memory.registers[1]} + {rt.memory.registers[2]} "
        f"= {rt.memory.registers[0]}."
    )


# Execute "main()" if the script is run directly, skip it otherwise.
if __name__ == "__main__":
    main()
