/*
 * File: bs-ep-runtime.ts
 * Description: This script supports runtime and execution pointer management.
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

import type { Direction, Instruction, Operand, Region } from "./bs-types";

// Instantiate a global direction constant.
export const directionVectors: Record<Direction, readonly [number, number]> = {
  RIGHT: [1, 0],
  LEFT: [-1, 0],
  UP: [0, -1],
  DOWN: [0, 1],
};

export class BreakpointHit extends Error {
  // Raised when a BREAKPOINT opcode is executed.
  constructor(message: string) {
    super(message);
    this.name = "BreakpointHit";
  }
}

export class ExecutionPointer {
  /*
   * This class represents the current execution position in a BIAS image.
   *
   * Tracks the execution pointer's coordinates, direction of movement,
   * current region, and halted state during program execution.
   */
  constructor(
    public x: number,
    public y: number,
    public direction: Direction, // "RIGHT", "LEFT", "UP", "DOWN".
    public regionId: number,
    public halted = false,
  ) {}
}

export class RuntimeMemory {
  /*
   * Runtime storage associated with a running BIAS program.
   *
   * Holds registers, arrays, constants, tables and execution stack state
   * independently of the execution pointer.
   */
  constants = new Map<number, number>();

  arrays = new Map<number, number[]>();

  outputs: Array<number | number[]> = [];

  registers = new Array<number>(10).fill(0);

  stack: number[] = [];

  tables = new Map<number, Map<number, number[]>>();
}

export class RuntimeState {
  /*
   * This class represents the execution state of a running BIAS program.
   *
   * It maintains program data, including registers, arrays, constants,
   * tables, and the execution stack, together with the execution pointer
   * used to traverse and execute instructions within a BIAS image.
   */

  private assigned: number[][];
  private instructions: Map<number, Instruction>;
  private regions: Map<number, Region>;
  public readonly ep: ExecutionPointer;
  public readonly memory: RuntimeMemory;

  private requireConstant(constId: number): number {
    const constant = this.memory.constants.get(constId);
    if (constant === undefined) {
      throw new Error(`Constant ${constId} does not exist.`);
    }
    return constant;
  }

  private requireArray(arrId: number): number[] {
    const arr = this.memory.arrays.get(arrId);
    if (arr === undefined) {
      throw new Error(`Array ${arrId} does not exist.`);
    }
    return arr;
  }

  private requireArrayPair(arrA: number, arrB: number): [number[], number[]] {
    // Ensure the arrays in an array pair both exist and are the same length.

    const a = this.requireArray(arrA);
    const b = this.requireArray(arrB);

    if (a.length !== b.length) {
      throw new Error("Array lengths must match.");
    }
    return [a, b];
  }

  private binaryArrayOp(
    destArr: number,
    arrA: number,
    arrB: number,
    operation: (a: number, b: number) => number,
  ): void {
    // Apply a binary operation elementwise to two arrays.

    const [a, b] = this.requireArrayPair(arrA, arrB);
    this.memory.arrays.set(
      destArr,
      a.map((value, index) => operation(value, b[index])),
    );
  }

  private enterRegion(regionId: number, x: number, y: number): void {
    this.ep.x = x;
    this.ep.y = y;
    this.ep.regionId = regionId;
  }

  private operandValues(operands: Operand[]): number[] {
    // Return operand values, discarding operand type information.
    return operands.map(([, value]) => value);
  }

  private executeAdd(operands: Operand[]): void {
    const [dest, a, b] = this.operandValues(operands);
    this.memory.registers[dest] =
      this.memory.registers[a] + this.memory.registers[b];
  }

  private executeSub(operands: Operand[]): void {
    const [dest, a, b] = this.operandValues(operands);
    this.memory.registers[dest] =
      this.memory.registers[a] - this.memory.registers[b];
  }

  private executeMul(operands: Operand[]): void {
    const [dest, a, b] = this.operandValues(operands);
    this.memory.registers[dest] =
      this.memory.registers[a] * this.memory.registers[b];
  }

  private executeDiv(operands: Operand[]): void {
    const [dest, a, b] = this.operandValues(operands);

    if (this.memory.registers[b] === 0) {
      throw new Error("DIV attempted division by zero.");
    }

    this.memory.registers[dest] =
      this.memory.registers[a] / this.memory.registers[b];
  }

  private executeNeg(operands: Operand[]): void {
    const [dest, src] = this.operandValues(operands);
    this.memory.registers[dest] = -this.memory.registers[src];
  }

  private executeAbs(operands: Operand[]): void {
    const [dest, src] = this.operandValues(operands);
    this.memory.registers[dest] = Math.abs(this.memory.registers[src]);
  }

  private executePow(operands: Operand[]): void {
    const [dest, a, b] = this.operandValues(operands);
    this.memory.registers[dest] =
      this.memory.registers[a] ** this.memory.registers[b];
  }

  private executeSqrt(operands: Operand[]): void {
    const [dest, src] = this.operandValues(operands);

    if (this.memory.registers[src] < 0) {
      throw new Error("SQRT attempted square root of negative value.");
    }

    this.memory.registers[dest] = Math.sqrt(this.memory.registers[src]);
  }

  private executeExp(operands: Operand[]): void {
    const [dest, src] = this.operandValues(operands);
    this.memory.registers[dest] = Math.exp(this.memory.registers[src]);
  }

  private executeLog(operands: Operand[]): void {
    const [dest, src] = this.operandValues(operands);

    if (this.memory.registers[src] <= 0) {
      throw new Error("LOG attempted logarithm of non-positive value.");
    }

    this.memory.registers[dest] = Math.log(this.memory.registers[src]);
  }

  private executeMin(operands: Operand[]): void {
    const [dest, a, b] = this.operandValues(operands);
    this.memory.registers[dest] = Math.min(
      this.memory.registers[a],
      this.memory.registers[b],
    );
  }

  private executeMax(operands: Operand[]): void {
    const [dest, a, b] = this.operandValues(operands);
    this.memory.registers[dest] = Math.max(
      this.memory.registers[a],
      this.memory.registers[b],
    );
  }

  private executeArrLoad(operands: Operand[]): void {
    const [destReg, arrId, idx] = this.operandValues(operands);
    const arr = this.requireArray(arrId);
    this.memory.registers[destReg] = arr[idx];
  }

  private executeArrStore(operands: Operand[]): void {
    const [arrId, idx, srcReg] = this.operandValues(operands);
    const arr = this.requireArray(arrId);
    arr[idx] = this.memory.registers[srcReg];
  }

  private executeArrLen(operands: Operand[]): void {
    const [destReg, arrId] = this.operandValues(operands);
    const arr = this.requireArray(arrId);
    this.memory.registers[destReg] = arr.length;
  }

  private executeArrNew(operands: Operand[]): void {
    const [arrId] = this.operandValues(operands);
    this.memory.arrays.set(arrId, []);
  }

  private executeArrAppend(operands: Operand[]): void {
    const [arrId, srcReg] = this.operandValues(operands);
    const arr = this.requireArray(arrId);
    arr.push(this.memory.registers[srcReg]);
  }

  private executeArrSlice(operands: Operand[]): void {
    const [destArr, srcArr, startIdx, endIdx] = this.operandValues(operands);
    const source = this.requireArray(srcArr);
    this.memory.arrays.set(destArr, source.slice(startIdx, endIdx));
  }

  private executeArrAdd(operands: Operand[]): void {
    const [destArr, arrA, arrB] = this.operandValues(operands);
    this.binaryArrayOp(destArr, arrA, arrB, (a, b) => a + b);
  }

  private executeArrSub(operands: Operand[]): void {
    const [destArr, arrA, arrB] = this.operandValues(operands);
    this.binaryArrayOp(destArr, arrA, arrB, (a, b) => a - b);
  }

  private executeArrMuls(operands: Operand[]): void {
    const [destArr, srcArr, scalarReg] = this.operandValues(operands);
    const source = this.requireArray(srcArr);
    const scalar = this.memory.registers[scalarReg];

    this.memory.arrays.set(
      destArr,
      source.map((x) => x * scalar),
    );
  }

  private executeArrDot(operands: Operand[]): void {
    const [destReg, arrA, arrB] = this.operandValues(operands);
    const [a, b] = this.requireArrayPair(arrA, arrB);

    this.memory.registers[destReg] = a.reduce(
      (total, value, index) => total + value * b[index],
      0,
    );
  }

  private executeArrNorm(operands: Operand[]): void {
    const [destReg, arrId] = this.operandValues(operands);
    const arr = this.requireArray(arrId);
    const normSquared = arr.reduce((total, value) => total + value * value, 0);
    this.memory.registers[destReg] = Math.sqrt(normSquared);
  }

  private executeJump(operands: Operand[]): void {
    const [targetRegion] = this.operandValues(operands);
    this.jumpToRegion(targetRegion);
  }

  private executeCJump(operands: Operand[]): void {
    const [condReg, targetRegion] = this.operandValues(operands);
    if (this.memory.registers[condReg] !== 0) {
      this.jumpToRegion(targetRegion);
    }
  }

  private executeHalt(operands: number[]): void {
    // It's assumed "operands" is a single-element list holding a region ID.
    const [regionId] = operands;
    console.log(`Halting at region ${regionId}.`);
    this.ep.halted = true;
  }

  private executePush(operands: Operand[]): void {
    const [srcReg] = this.operandValues(operands);
    this.memory.stack.push(this.memory.registers[srcReg]);
  }

  private executePop(operands: Operand[]): void {
    if (this.memory.stack.length === 0) {
      throw new Error("POP on empty stack.");
    }

    const [destReg] = this.operandValues(operands);
    this.memory.registers[destReg] = this.memory.stack.pop()!;
  }

  private executePeek(operands: Operand[]): void {
    if (this.memory.stack.length === 0) {
      throw new Error("PEEK on empty stack.");
    }

    const [destReg] = this.operandValues(operands);
    this.memory.registers[destReg] =
      this.memory.stack[this.memory.stack.length - 1];
  }

  private executeCmpeq(operands: Operand[]): void {
    const [dest, a, b] = this.operandValues(operands);
    this.memory.registers[dest] = Number(
      this.memory.registers[a] === this.memory.registers[b],
    );
  }

  private executeCmpgt(operands: Operand[]): void {
    const [dest, a, b] = this.operandValues(operands);
    this.memory.registers[dest] = Number(
      this.memory.registers[a] > this.memory.registers[b],
    );
  }

  private executeCmplt(operands: Operand[]): void {
    const [dest, a, b] = this.operandValues(operands);
    this.memory.registers[dest] = Number(
      this.memory.registers[a] < this.memory.registers[b],
    );
  }

  private executeCmpne(operands: Operand[]): void {
    const [dest, a, b] = this.operandValues(operands);
    this.memory.registers[dest] = Number(
      this.memory.registers[a] !== this.memory.registers[b],
    );
  }

  private executeLoadConst(operands: Operand[]): void {
    const [destReg, constId] = this.operandValues(operands);
    const value = this.requireConstant(constId);
    this.memory.registers[destReg] = value;
  }

  private executeConstAdd(operands: Operand[]): void {
    const [destReg, constId, srcReg] = this.operandValues(operands);
    const constant = this.requireConstant(constId);
    this.memory.registers[destReg] = constant + this.memory.registers[srcReg];
  }

  private executeConstSub(operands: Operand[]): void {
    const [destReg, constId, srcReg] = this.operandValues(operands);
    const constant = this.requireConstant(constId);
    this.memory.registers[destReg] = constant - this.memory.registers[srcReg];
  }

  private executeRowLoad(operands: Operand[]): void {
    const [arrayId, tableId, rowIndex] = this.operandValues(operands);
    const table = this.memory.tables.get(tableId);
    const row = table?.get(rowIndex);
    if (row === undefined) {
      throw new Error(
        `ROWLOAD failed: table ${tableId}, row ${rowIndex} does not exist.`,
      );
    }

    this.memory.arrays.set(arrayId, [...row]);
  }

  private executeRowStore(operands: Operand[]): void {
    const [tableId, rowIndex, arrayId] = this.operandValues(operands);
    const array = this.requireArray(arrayId);

    let table = this.memory.tables.get(tableId);
    if (table === undefined) {
      table = new Map<number, number[]>();
      this.memory.tables.set(tableId, table);
    }

    table.set(rowIndex, [...array]);
  }

  private executeOutput(operands: Operand[]): void {
    const [operandType, operandValue] = operands[0];

    if (operandType === "register") {
      this.memory.outputs.push(this.memory.registers[operandValue]);
    } else if (operandType === "array") {
      const arr = this.requireArray(operandValue);
      this.memory.outputs.push([...arr]);
    } else {
      throw new Error(`OUTPUT does not support operand type: ${operandType}`);
    }
  }

  private executeTrace(operands: Operand[]): void {
    const [operandType, operandValue] = operands[0];

    if (operandType === "register") {
      console.log(
        `TRACE R${operandValue} = ${this.memory.registers[operandValue]}`,
      );
    } else if (operandType === "array") {
      const arr = this.requireArray(operandValue);
      console.log(`TRACE ARR${operandValue} =`, arr);
    } else {
      throw new Error(`TRACE does not support operand type: ${operandType}`);
    }
  }

  private executeBreakpoint(operands: number[]): void {
    // It's assumed "operands" is a single-element list holding a region ID.
    throw new BreakpointHit(
      `Breakpoint reached at region ${
        operands[0]
      } (${this.ep.x}, ${this.ep.y}), ` + `direction=${this.ep.direction}.`,
    );
  }

  private findEntryRegion(): Region | null {
    // Get all opcode regions.
    const opcodeRegions = [...this.regions.values()].filter(
      (r) => r.kind === "opcode",
    );

    // Get the entry opcode region by searching the regions' "entry" property.
    // Assumes only one opcode region has an "entry" property that's True.
    return opcodeRegions.find((r) => r.entry) ?? null;
  }

  constructor(
    instructions: Map<number, Instruction>,
    regions: Map<number, Region>,
    assigned: number[][],
    biasdir: Direction = "RIGHT",
  ) {
    this.assigned = assigned;
    this.instructions = instructions;
    this.regions = regions;

    // Runtime data.
    this.memory = new RuntimeMemory();

    const entryRegion = this.findEntryRegion();
    if (!entryRegion) {
      throw new Error("No entry opcode region found.");
    }

    // Execution pointer initialisation.
    const [cx, cy] = entryRegion.centroid;
    this.ep = new ExecutionPointer(cx, cy, biasdir, entryRegion.id);
  }

  private jumpToRegion(regionId: number): void {
    const region = this.regions.get(regionId);
    if (!region) {
      throw new Error(`Jump target region ${regionId} does not exist.`);
    }

    const [cx, cy] = region.centroid;
    this.enterRegion(regionId, cx, cy);
  }

  // -------------------------------------------------------------------------
  // -------------------------------------------------------------------------
  // -------------------------------------------------------------------------
  // Instruction execution.
  // -------------------------------------------------------------------------
  private executeInstruction(regionId: number): void {
    const instruction = this.instructions.get(regionId);
    if (!instruction) {
      throw new Error(`No instruction found for region ${regionId}.`);
    }

    const opcode = instruction.opcode;
    const operands = instruction.operands;

    // Opcode execution.
    switch (opcode) {
      case "ADD":
        this.executeAdd(operands);
        return;

      case "SUB":
        this.executeSub(operands);
        return;

      case "MUL":
        this.executeMul(operands);
        return;

      case "DIV":
        this.executeDiv(operands);
        return;

      case "NEG":
        this.executeNeg(operands);
        return;

      case "ABS":
        this.executeAbs(operands);
        return;

      case "POW":
        this.executePow(operands);
        return;

      case "SQRT":
        this.executeSqrt(operands);
        return;

      case "EXP":
        this.executeExp(operands);
        return;

      case "LOG":
        this.executeLog(operands);
        return;

      case "MIN":
        this.executeMin(operands);
        return;

      case "MAX":
        this.executeMax(operands);
        return;

      case "ARRLOAD":
        this.executeArrLoad(operands);
        return;

      case "ARRSTORE":
        this.executeArrStore(operands);
        return;

      case "ARRLEN":
        this.executeArrLen(operands);
        return;

      case "ARRNEW":
        this.executeArrNew(operands);
        return;

      case "ARRAPPEND":
        this.executeArrAppend(operands);
        return;

      case "ARRSLICE":
        this.executeArrSlice(operands);
        return;

      case "ARRADD":
        this.executeArrAdd(operands);
        return;

      case "ARRSUB":
        this.executeArrSub(operands);
        return;

      case "ARRMULS":
        this.executeArrMuls(operands);
        return;

      case "ARRDOT":
        this.executeArrDot(operands);
        return;

      case "ARRNORM":
        this.executeArrNorm(operands);
        return;

      case "JUMP":
        this.executeJump(operands);
        return;

      case "CJUMP":
        this.executeCJump(operands);
        return;

      case "HALT":
        // Pass region ID to HALT.
        this.executeHalt([regionId]);
        return;

      case "PUSH":
        this.executePush(operands);
        return;

      case "POP":
        this.executePop(operands);
        return;

      case "PEEK":
        this.executePeek(operands);
        return;

      case "CMPEQ":
        this.executeCmpeq(operands);
        return;

      case "CMPGT":
        this.executeCmpgt(operands);
        return;

      case "CMPLT":
        this.executeCmplt(operands);
        return;

      case "CMPNE":
        this.executeCmpne(operands);
        return;

      case "LOADCONST":
        this.executeLoadConst(operands);
        return;

      case "CONSTADD":
        this.executeConstAdd(operands);
        return;

      case "CONSTSUB":
        this.executeConstSub(operands);
        return;

      case "ROWLOAD":
        this.executeRowLoad(operands);
        return;

      case "ROWSTORE":
        this.executeRowStore(operands);
        return;

      case "OUTPUT":
        this.executeOutput(operands);
        return;

      case "TRACE":
        this.executeTrace(operands);
        return;

      case "BREAKPOINT":
        // Pass region ID to BREAKPOINT.
        this.executeBreakpoint([regionId]);
        return;

      default:
        throw new Error(`Unknown opcode: ${opcode}`);
    }
  }

  // -------------------------------------------------------------------------
  // -------------------------------------------------------------------------

  // -------------------------------------------------------------------------
  // -------------------------------------------------------------------------
  // Operand skipping.
  private skipOperands(): void {
    const [dx, dy] = directionVectors[this.ep.direction];

    const height = this.assigned.length;
    const width = this.assigned[0].length;

    while (true) {
      const nx = this.ep.x + dx;
      const ny = this.ep.y + dy;

      // Halt if the edge of the BIAS image has been reached.
      if (nx < 0 || nx >= width || ny < 0 || ny >= height) {
        this.ep.halted = true;
        return;
      }

      const nextRegion = this.assigned[ny][nx];

      // On reaching background pixels, return.
      if (nextRegion === -1) {
        this.ep.x = nx;
        this.ep.y = ny;
        return;
      }

      const region = this.regions.get(nextRegion);
      if (region?.kind === "operand") {
        // Keep skipping.
        this.ep.x = nx;
        this.ep.y = ny;
        continue;
      }

      if (region?.kind === "opcode") {
        // Enter and execute.
        this.enterRegion(nextRegion, nx, ny);
        this.executeInstruction(nextRegion);
        return;
      }
    }
  }
  // -------------------------------------------------------------------------
  // -------------------------------------------------------------------------

  // -------------------------------------------------------------------------
  // -------------------------------------------------------------------------

  // -------------------------------------------------------------------------
  // Execution pointer movement.
  // -------------------------------------------------------------------------
  public step(): void {
    /*
     * Advance the execution pointer by one step.
     *
     * Moves the execution pointer in its current direction. Operand regions
     * are skipped automatically, while entering an opcode region causes the
     * associated instruction to be executed. Execution halts if the edge of
     * the BIAS image is reached.
     */
    if (this.ep.halted) {
      return;
    }
    const [dx, dy] = directionVectors[this.ep.direction];
    const nx = this.ep.x + dx;
    const ny = this.ep.y + dy;

    /* jscpd:ignore-start */
    // Halt if the edge of the BIAS image has been reached.
    const height = this.assigned.length;
    const width = this.assigned[0].length;
    if (nx < 0 || nx >= width || ny < 0 || ny >= height) {
      this.ep.halted = true;
      return;
    }

    const nextRegion = this.assigned[ny][nx];

    // If the pointer reaches background pixels, return.
    if (nextRegion === -1) {
      this.ep.x = nx;
      this.ep.y = ny;
      return;
    }

    // If in the same opcode region, move inside the region.
    if (nextRegion === this.ep.regionId) {
      this.ep.x = nx;
      this.ep.y = ny;
      return;
    }
    /* jscpd:ignore-end */

    // If in an operand region, skip until reaching an opcode or background.
    const region = this.regions.get(nextRegion);
    if (region?.kind === "operand") {
      this.skipOperands();
      return;
    }

    // If in a new opcode region, enter and execute it.
    if (region?.kind === "opcode") {
      this.enterRegion(nextRegion, nx, ny);
      this.executeInstruction(nextRegion);
      return;
    }
  }

  // -------------------------------------------------------------------------
  // -------------------------------------------------------------------------

  // -------------------------------------------------------------------------
  // -------------------------------------------------------------------------

  // Run BIAS program.
  public run(maxSteps = 100000): void {
    /*
     * Execute a BIAS program.
     *
     * Executes the entry instruction, then repeatedly advances the
     * execution pointer until the program halts or the maximum number of
     * steps is reached.
     *
     * Args:
     *   max_steps: Maximum number of execution steps to perform.
     */

    // Execute the entry instruction.
    this.executeInstruction(this.ep.regionId);

    // Step through image to find other instructions.
    for (let i = 0; i < maxSteps; i += 1) {
      if (this.ep.halted) {
        break;
      }
      this.step();
    }
  }

  // -----------------------------------------------------------------------------
  // -----------------------------------------------------------------------------
}
