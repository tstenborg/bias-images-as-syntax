/*
 * File: bs-instruction-builder.ts
 * Description: This script builds Instruction objects from regions.
 */

/* jscpd:ignore-start */
/*
 * SPDX-License-Identifier: Apache-2.0
 * Copyright (c) 2026 Travis Stenborg
 *
 * Licensed under the Apache License, Version 2.0 (the "License");
 * you may not use this file except in compliance with the License.
 * You may obtain a copy of the License at
 *
 *     https://apache.org/licenses/LICENSE-2.0
 *
 * Unless required by applicable law or agreed to in writing, software
 * distributed under the License is distributed on an "AS IS" BASIS,
 * WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
 * See the License for the specific language governing permissions and
 * limitations under the License.
 */
/* jscpd:ignore-end */

import { classifyOpcode } from "./bs-opcode-classifier";
import { classifyOperand } from "./bs-operand-classifier";
import {
  validateOperandCardinality,
  validateOperandOwnership,
  validateOperandTypes,
} from "./bs-validation";
import type { Instruction, Operand, Region } from "./bs-types";

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

function classifyOperands(operandRegions: Region[]): Operand[] {
  // Map operand intensity to an operand type and values.
  return operandRegions.map((op) => classifyOperand(op.meanIntensity));
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

function getAllOpcodeRegions(regions: Iterable<Region>): Region[] {
  // Get all opcode regions from a collection of regions.
  return [...regions].filter((r) => r.kind === "opcode");
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

function getAllOperandRegions(regions: Iterable<Region>): Region[] {
  // Get all operand regions from a collection of regions.
  return [...regions].filter((r) => r.kind === "operand");
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

function findConnectedOperandRegions(
  region: Region,
  regionMap: Map<number, Region>,
): Region[] {
  // Find operands connected to an opcode region.
  const operandRegions: Region[] = [];

  for (const connectedId of region.connected) {
    const connected = regionMap.get(connectedId);

    if (connected && connected.kind === "operand") {
      operandRegions.push(connected);
    }
  }

  return operandRegions;
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

function sortOperandsClockwise(
  opcodeRegion: Region,
  operandRegions: Region[],
): Region[] {
  // Sort operands by clockwise angle.
  const [cx, cy] = opcodeRegion.centroid;
  const opAngles: Array<[number, Region]> = [];

  for (const op of operandRegions) {
    const [ox, oy] = op.centroid;

    // Anticlockwise angle from +x axis in [0, 2π).
    // N.B. math.tau is 2π.
    const angle =
      ((Math.atan2(oy - cy, ox - cx) % (2 * Math.PI)) + 2 * Math.PI) %
      (2 * Math.PI);

    // Convert to clockwise angle in [0, 2π). Needed for proper sorting.
    const cwAngle = ((-angle % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
    opAngles.push([cwAngle, op]);
  }

  // Sort operands by angle.
  opAngles.sort((a, b) => a[0] - b[0]);

  return opAngles.map(([, region]) => region);
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

export function buildInstructions(
  dictRegions: Map<number, Region>,
): Map<number, Instruction> {
  // For a dictionary of Region objects, return a dictionary: region_id -> Instruction.

  // Build instructions from regions.

  // Validate that each operand region...
  // a) Is associated with at least one opcode, and
  // b) Isn't associated with more than one opcode.
  const opcodeRegions = getAllOpcodeRegions(dictRegions.values());
  const operandRegions = getAllOperandRegions(dictRegions.values());
  validateOperandOwnership(opcodeRegions, operandRegions);

  // Instantiate an instructions dictionary.
  const instructions = new Map<number, Instruction>();

  // Build a connections lookup.
  const regionMap = new Map(dictRegions);

  for (const region of dictRegions.values()) {
    // Look for opcodes, not operands.
    if (region.kind !== "opcode") {
      continue;
    }

    // Map opcode intensity to an opcode enum.
    const opcode = classifyOpcode(region.meanIntensity);

    const connectedOperands = findConnectedOperandRegions(region, regionMap);
    validateOperandCardinality(opcode, connectedOperands);
    const sortedOperands = sortOperandsClockwise(region, connectedOperands);

    const operands = classifyOperands(sortedOperands);
    validateOperandTypes(opcode, operands);

    // Build an instruction and add it to the instructions dictionary.
    instructions.set(region.id, {
      regionId: region.id,
      centroid: region.centroid,
      opcode,
      operands,
    });
  }

  return instructions;
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------
