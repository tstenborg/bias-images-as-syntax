/*
 * File: bs-types.ts
 * Description: This script defines shared BIAS types.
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

// General BIAS types.

export type Direction = "RIGHT" | "LEFT" | "UP" | "DOWN";

export type Opcode =
  | "ADD"
  | "SUB"
  | "MUL"
  | "DIV"
  | "NEG"
  | "ABS"
  | "POW"
  | "SQRT"
  | "EXP"
  | "LOG"
  | "MIN"
  | "MAX"
  | "ARRLOAD"
  | "ARRSTORE"
  | "ARRLEN"
  | "ARRNEW"
  | "ARRAPPEND"
  | "ARRSLICE"
  | "ARRADD"
  | "ARRSUB"
  | "ARRMULS"
  | "ARRDOT"
  | "ARRNORM"
  | "JUMP"
  | "CJUMP"
  | "HALT"
  | "PUSH"
  | "POP"
  | "PEEK"
  | "CMPEQ"
  | "CMPGT"
  | "CMPLT"
  | "CMPNE"
  | "LOADCONST"
  | "CONSTADD"
  | "CONSTSUB"
  | "ROWLOAD"
  | "ROWSTORE"
  | "OUTPUT"
  | "TRACE"
  | "BREAKPOINT";

export type OperandType =
  "register" | "constant" | "array" | "index" | "control";

export type Operand = [OperandType, number];

export interface Instruction {
  regionId: number;
  centroid: [number, number];
  opcode: Opcode;
  operands: Operand[];
}

export interface Region {
  id: number;
  connected: Set<number>;
  centroid: [number, number];
  entry: boolean;
  kind: "opcode" | "operand" | null;
  meanIntensity: number;
  pixels: Set<[number, number]>;
}

// FITS-related types.

export interface BiasDataRow {
  constId: number;
  value: number;

  arrId: number;
  data: number[];

  tableId: number;
  rowIndex: number;
  colData: number[];
}

export interface LoadedBiasFits {
  image: number[][];
  header: Map<string, unknown>;
  biasDataRows: BiasDataRow[] | null;
}
