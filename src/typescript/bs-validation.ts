/*
 * File: bs-validation.ts
 * Description: This script provides validation functions.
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

import type { Opcode, Operand, OperandType, Region } from "./bs-types";

type SignatureOperand = OperandType | readonly OperandType[];

export const OPCODE_SIGNATURES = {
  // Scalar mathematics operations.
  ADD: ["register", "register", "register"],
  SUB: ["register", "register", "register"],
  MUL: ["register", "register", "register"],
  DIV: ["register", "register", "register"],
  NEG: ["register", "register"],
  ABS: ["register", "register"],
  POW: ["register", "register", "register"],
  SQRT: ["register", "register"],
  EXP: ["register", "register"],
  LOG: ["register", "register"],
  MIN: ["register", "register", "register"],
  MAX: ["register", "register", "register"],
  //
  // Array element operations.
  ARRLOAD: ["register", "array", "index"],
  ARRSTORE: ["array", "index", "register"],
  //
  // Array structural operations.
  ARRLEN: ["register", "array"],
  ARRNEW: ["array"],
  ARRAPPEND: ["array", "register"],
  ARRSLICE: ["array", "array", "index", "index"],
  //
  // Array mathematics operations.
  ARRADD: ["array", "array", "array"],
  ARRSUB: ["array", "array", "array"],
  ARRMULS: ["array", "array", "register"],
  ARRDOT: ["register", "array", "array"],
  ARRNORM: ["register", "array"],
  //
  // Flow control operations.
  JUMP: ["control"],
  CJUMP: ["register", "control"],
  HALT: [],
  //
  // Memory operations.
  PUSH: ["register"],
  POP: ["register"],
  PEEK: ["register"],
  //
  // Comparison operations.
  CMPEQ: ["register", "register", "register"],
  CMPGT: ["register", "register", "register"],
  CMPLT: ["register", "register", "register"],
  CMPNE: ["register", "register", "register"],
  //
  // Constant operations.
  LOADCONST: ["register", "constant"],
  CONSTADD: ["register", "constant", "register"],
  CONSTSUB: ["register", "constant", "register"],
  //
  // Table operations.
  ROWLOAD: ["array", "constant", "index"],
  ROWSTORE: ["constant", "index", "array"],
  //
  // Output operations.
  OUTPUT: [["register", "array"]],
  //
  // Debug operations.
  TRACE: [["register", "array"]],
  BREAKPOINT: [],
} satisfies Record<Opcode, readonly SignatureOperand[]>;

export function validateOperandCardinality(
  opcode: Opcode,
  operandRegions: unknown[],
): void {
  const signature = OPCODE_SIGNATURES[opcode];
  const expected = signature.length;
  const actual = operandRegions.length;

  if (expected !== actual) {
    throw new Error(
      `Opcode ${opcode} expected ${expected}` +
        ` operands but received ${actual}.`,
    );
  }
}

export function validateOperandOwnership(
  opcodeRegions: Region[],
  operandRegions: Region[],
): void {
  const opcodeIds = new Set(opcodeRegions.map((region) => region.id));

  for (const operand of operandRegions) {
    const connectedOpcodes = [...operand.connected].filter((regionId) =>
      opcodeIds.has(regionId),
    );

    if (connectedOpcodes.length === 0) {
      throw new Error(
        `Operand region ${operand.id} is not connected to any opcode.`,
      );
    }

    if (connectedOpcodes.length > 1) {
      throw new Error(
        `Operand region ${operand.id} is connected to multiple opcodes: ${connectedOpcodes}.`,
      );
    }
  }
}

export function validateOperandTypes(
  opcode: Opcode,
  operands: Operand[],
): void {
  const expectedTypes = OPCODE_SIGNATURES[opcode];
  const actualTypes = operands.map(([operandType]) => operandType);

  for (let position = 0; position < expectedTypes.length; position += 1) {
    const expected = expectedTypes[position];
    const actual = actualTypes[position];

    // Multiple operand types allowed.
    if (Array.isArray(expected)) {
      if (!(expected as readonly OperandType[]).includes(actual)) {
        throw new Error(
          `Opcode ${opcode} operand ${position + 1} ` +
            `expected one of ${expected} ` +
            `but received ${actual}.`,
        );
      }
    }

    // Single operand type required.
    else if (actual !== expected) {
      throw new Error(
        `Opcode ${opcode} operand ${position + 1} ` +
          `expected ${expected} ` +
          `but received ${actual}.`,
      );
    }
  }
}
