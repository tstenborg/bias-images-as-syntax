"""
File: bs_instruction_builder.py
Description: This script builds Instruction objects from regions.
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

import math
from typing import NamedTuple

import bs_opcode_classifier as opcode_cfr
import bs_operand_classifier as operand_cfr
import bs_validation


class Instruction(NamedTuple):
    """
    Immutable record describing a BIAS instruction.
    """

    region_id: int
    centroid: tuple
    opcode: str
    operands: list[tuple]


###############################################################################
###############################################################################


def _classify_operands(operand_regions):
    """
    Map operand intensity to an operand type and values.
    """
    return [operand_cfr.classify_operand(op.mean_intensity) for op in operand_regions]


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _get_all_opcode_regions(reg):
    """
    Get all opcode regions from a collection of regions.
    """

    opcode_regions = [r for r in reg if r.kind == "opcode"]

    return opcode_regions


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _get_all_operand_regions(reg):
    """
    Get all operand regions from a collection of regions.
    """

    operand_regions = [r for r in reg if r.kind == "operand"]

    return operand_regions


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _find_connected_operand_regions(reg, region_map):
    """
    Find operands connected to an opcode region.
    """
    operand_regions = []

    for connected_id in reg.connected:
        connected = region_map[connected_id]
        if connected.kind == "operand":
            operand_regions.append(connected)

    return operand_regions


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _sort_operands_clockwise(opcode_region, operand_regions):
    """
    Sort operands by clockwise angle.
    """
    cx, cy = opcode_region.centroid
    op_angles = []

    for op in operand_regions:
        ox, oy = op.centroid
        # Anticlockwise angle from +x axis in [0, 2π).
        # N.B. math.tau is 2π.
        angle = math.atan2(oy - cy, ox - cx) % math.tau
        # Convert to clockwise angle in [0, 2π). Needed for proper sorting.
        cw_angle = (-angle) % math.tau
        op_angles.append((cw_angle, op))

    # Sort operands by angle.
    op_angles.sort(key=lambda t: t[0])

    return [op for _, op in op_angles]


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def build_instructions(dict_regions) -> dict[int, Instruction]:
    """
    For a dictionary of Region objects, return a dictionary: region_id -> Instruction.
    """
    # Build instructions from regions.

    # Validate that each operand region...
    # a) Is associated with at least one opcode, and
    # b) Isn't associated with more than one opcode.
    opcode_regions = _get_all_opcode_regions(dict_regions.values())
    operand_regions = _get_all_operand_regions(dict_regions.values())
    bs_validation.validate_operand_ownership(opcode_regions, operand_regions)

    # Instantiate an instructions dictionary.
    instructions = {}

    # Build a connections lookup.
    region_map = {reg.id: reg for reg in dict_regions.values()}

    for reg in dict_regions.values():
        # Look for opcodes, not operands.
        if reg.kind != "opcode":
            continue

        # Map opcode intensity to an opcode enum.
        opcode = opcode_cfr.classify_opcode(reg.mean_intensity)

        operand_regions = _find_connected_operand_regions(reg, region_map)
        bs_validation.validate_operand_cardinality(opcode, operand_regions)
        operand_regions = _sort_operands_clockwise(reg, operand_regions)

        operands = _classify_operands(operand_regions)
        bs_validation.validate_operand_types(opcode, operands)

        # Build an instruction and add it to the instructions dictionary.
        instructions[reg.id] = Instruction(
            region_id=reg.id,
            centroid=reg.centroid,
            opcode=opcode,
            operands=operands,
        )

    return instructions


###############################################################################
###############################################################################
