"""
File: bs_validation.py
Description: This script provides validation functions.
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
from pathlib import Path

import bs_fits_header_functions as fhf
from astropy.io import fits

# This script defines public validation class:
#
#    BIASHeaderValidationError
#
# and public validation functions:
#
#    validate_bias_header()
#    validate_file_name()
#    validate_operand_cardinality()
#    validate_operand_ownership()
#    validate_operand_types()


OPCODE_SIGNATURES = {
    # Scalar mathematics operations.
    "ADD": ["register", "register", "register"],
    "SUB": ["register", "register", "register"],
    "MUL": ["register", "register", "register"],
    "DIV": ["register", "register", "register"],
    "NEG": ["register", "register"],
    "ABS": ["register", "register"],
    "POW": ["register", "register", "register"],
    "SQRT": ["register", "register"],
    "EXP": ["register", "register"],
    "LOG": ["register", "register"],
    "MIN": ["register", "register", "register"],
    "MAX": ["register", "register", "register"],
    #
    # Array element operations.
    "ARRLOAD": ["register", "array", "index"],
    "ARRSTORE": ["array", "index", "register"],
    #
    # Array structural operations.
    "ARRLEN": ["register", "array"],
    "ARRNEW": ["array"],
    "ARRAPPEND": ["array", "register"],
    "ARRSLICE": ["array", "array", "index", "index"],
    #
    # Array mathematics operations.
    "ARRADD": ["array", "array", "array"],
    "ARRSUB": ["array", "array", "array"],
    "ARRMULS": ["array", "array", "register"],
    "ARRDOT": ["register", "array", "array"],
    "ARRNORM": ["register", "array"],
    #
    # Flow control operations.
    "JUMP": ["control"],
    "CJUMP": ["register", "control"],
    "HALT": [],
    #
    # Memory operations.
    "PUSH": ["register"],
    "POP": ["register"],
    "PEEK": ["register"],
    #
    # Comparison operations.
    "CMPEQ": ["register", "register", "register"],
    "CMPGT": ["register", "register", "register"],
    "CMPLT": ["register", "register", "register"],
    "CMPNE": ["register", "register", "register"],
    #
    # Constant operations.
    "LOADCONST": ["register", "constant"],
    "CONSTADD": ["register", "constant", "register"],
    "CONSTSUB": ["register", "constant", "register"],
    #
    # Table operations.
    "ROWLOAD": ["array", "constant", "index"],
    "ROWSTORE": ["constant", "index", "array"],
    #
    # Output operations.
    "OUTPUT": [("register", "array")],
    #
    # Debug operations.
    "TRACE": [("register", "array")],
    "BREAKPOINT": [],
}


class BIASHeaderValidationError(Exception):
    """
    Raised when a BIAS FITS file fails validate_bias_header, defined below.
    """


###############################################################################
###############################################################################


def validate_bias_header(header: fits.Header):
    """
    This function validates an input FITS file.
    It checks if the mandatory BIAS primary extension header keys are present.
    Where relevant, their values are validated.
    """
    # The header keys collection to check is fixed-length, immutable, unordered.
    # A frozenset is well-suited to such a collection.
    mandatory_header_keys = frozenset(
        {
            "BS_BIAS",
            "BS_DESC",
            "BS_EPDIR",
            "BS_NAME",
            "BS_VERSN",
        }
    )

    # Validate if all expected mandatory header key are present.
    for header_key in mandatory_header_keys:
        if not fhf.key_exists(header, header_key):
            raise BIASHeaderValidationError(f"Missing BIAS header key: {header_key}")

    # Validate that BS_BIAS is True.
    header_key = "BS_BIAS"
    if not fhf.get_key(header, header_key, default=False):
        message = f"BIAS header key: {header_key}. Expected: True, received: False."
        raise BIASHeaderValidationError(message)


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def validate_file_name(value):
    """
    This function validates that a value is a Path to an existing file.
    """
    path = Path(value)
    if not path.is_file():
        raise argparse.ArgumentTypeError(f"Not an existing file: {value}")
    return path


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def validate_operand_cardinality(opcode, operand_regions):
    """
    Validate that an opcode receives the expected number of operands.
    """

    try:
        expected = len(OPCODE_SIGNATURES[opcode])
    except KeyError as exc:
        raise ValueError(f"Opcode {opcode} has no defined signature.") from exc

    actual = len(operand_regions)
    if actual != expected:
        raise ValueError(
            f"Opcode {opcode} expected {expected} operands but received {actual}."
        )


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def validate_operand_ownership(opcode_regions, operand_regions):
    """
    Each operand region must be connected to exactly one opcode region.
    """

    opcode_ids = {region.id for region in opcode_regions}

    for operand in operand_regions:
        connected_opcodes = [
            region_id for region_id in operand.connected if region_id in opcode_ids
        ]

        if len(connected_opcodes) == 0:
            raise ValueError(
                f"Operand region {operand.id} is not connected to any opcode."
            )

        if len(connected_opcodes) > 1:
            raise ValueError(
                f"Operand region {operand.id} is connected to multiple "
                f"opcodes: {connected_opcodes}."
            )


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def validate_operand_types(opcode, operands):
    """
    Validate that an opcode receives operands of the expected types.
    """

    try:
        expected_types = OPCODE_SIGNATURES[opcode]
    except KeyError as exc:
        raise ValueError(f"Opcode {opcode} has no defined signature.") from exc

    actual_types = [operand_type for operand_type, _ in operands]

    for position, (expected, actual) in enumerate(zip(expected_types, actual_types)):
        # Multiple operand types allowed.
        if isinstance(expected, tuple):
            if actual not in expected:
                raise ValueError(
                    f"Opcode {opcode} operand {position + 1} "
                    f"expected one of {expected} but received {actual}."
                )
        # Single operand type required.
        elif actual != expected:
            raise ValueError(
                f"Opcode {opcode} operand {position + 1} "
                f"expected {expected} but received {actual}."
            )


###############################################################################
###############################################################################
