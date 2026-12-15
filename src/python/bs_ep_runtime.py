"""
File: bs_ep_runtime.py
Description: This script supports runtime and execution pointer management.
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
from collections.abc import Callable
from dataclasses import dataclass, field

from bs_regions import Region

# Instantiate a global direction dictionary.
direction_vectors = {
    "RIGHT": (1, 0),
    "LEFT": (-1, 0),
    "UP": (0, -1),
    "DOWN": (0, 1),
}


class BreakpointHit(RuntimeError):
    """Raised when a BREAKPOINT opcode is executed."""


# Using "slots=true" disables dynamic attributes, but lowers memory usage.
@dataclass(slots=True)
class ExecutionPointer:
    """
    This class represents the current execution position in a BIAS image.

    Tracks the execution pointer's coordinates, direction of movement, current
    region, and halted state during program execution.
    """

    x: int
    y: int
    direction: str  # "RIGHT", "LEFT", "UP", "DOWN".
    region_id: int
    halted: bool = False


@dataclass(slots=True)
class RuntimeMemory:
    """
    Runtime storage associated with a running BIAS program.

    Holds registers, arrays, constants, tables and execution stack state
    independently of the execution pointer.
    """

    constants: dict[int, float] = field(default_factory=dict)

    arrays: dict[int, list[float]] = field(default_factory=dict)

    outputs: list[float | list[float]] = field(default_factory=list)

    registers: list[float] = field(default_factory=lambda: [0.0] * 10)

    stack: list[float] = field(default_factory=list)

    tables: dict[int, dict[int, list[float]]] = field(default_factory=dict)


class RuntimeState:
    """
    This class represents the execution state of a running BIAS program.

    It maintains program data, including registers, arrays, constants, tables,
    and the execution stack, together with the execution pointer used to
    traverse and execute instructions within a BIAS image.
    """

    @staticmethod
    def _operand_values(operands) -> tuple:
        """Return operand values, discarding operand type information."""

        return tuple(value for _, value in operands)

    def _binary_array_op(
        self,
        dest_arr: int,
        arr_a: int,
        arr_b: int,
        operation: Callable[[float, float], float],
    ) -> None:
        """Apply a binary operation elementwise to two arrays."""

        if len(self.memory.arrays[arr_a]) != len(self.memory.arrays[arr_b]):
            raise ValueError("Array lengths must match.")

        self.memory.arrays[dest_arr] = [
            operation(a, b)
            for a, b in zip(
                self.memory.arrays[arr_a],
                self.memory.arrays[arr_b],
            )
        ]

    def _enter_region(self, region_id: int, x: int, y: int) -> None:
        self.ep.x = x
        self.ep.y = y
        self.ep.region_id = region_id

    def _execute_add(self, operands):
        dest, a, b = self._operand_values(operands)
        self.memory.registers[dest] = (
            self.memory.registers[a] + self.memory.registers[b]
        )

    def _execute_sub(self, operands):
        dest, a, b = self._operand_values(operands)
        self.memory.registers[dest] = (
            self.memory.registers[a] - self.memory.registers[b]
        )

    def _execute_mul(self, operands):
        dest, a, b = self._operand_values(operands)
        self.memory.registers[dest] = (
            self.memory.registers[a] * self.memory.registers[b]
        )

    def _execute_div(self, operands):
        dest, a, b = self._operand_values(operands)

        if self.memory.registers[b] == 0:
            raise ZeroDivisionError("DIV attempted division by zero.")

        self.memory.registers[dest] = (
            self.memory.registers[a] / self.memory.registers[b]
        )

    def _execute_neg(self, operands):
        dest, src = self._operand_values(operands)
        self.memory.registers[dest] = -self.memory.registers[src]

    def _execute_abs(self, operands):
        dest, src = self._operand_values(operands)
        self.memory.registers[dest] = abs(self.memory.registers[src])

    def _execute_pow(self, operands):
        dest, a, b = self._operand_values(operands)
        self.memory.registers[dest] = (
            self.memory.registers[a] ** self.memory.registers[b]
        )

    def _execute_sqrt(self, operands):
        dest, src = self._operand_values(operands)

        if self.memory.registers[src] < 0:
            raise ValueError("SQRT attempted square root of negative value.")

        self.memory.registers[dest] = math.sqrt(self.memory.registers[src])

    def _execute_exp(self, operands):
        dest, src = self._operand_values(operands)
        self.memory.registers[dest] = math.exp(self.memory.registers[src])

    def _execute_log(self, operands):
        dest, src = self._operand_values(operands)

        if self.memory.registers[src] <= 0:
            raise ValueError("LOG attempted logarithm of non-positive value.")

        self.memory.registers[dest] = math.log(self.memory.registers[src])

    def _execute_min(self, operands):
        dest, a, b = self._operand_values(operands)
        self.memory.registers[dest] = min(
            self.memory.registers[a], self.memory.registers[b]
        )

    def _execute_max(self, operands):
        dest, a, b = self._operand_values(operands)
        self.memory.registers[dest] = max(
            self.memory.registers[a], self.memory.registers[b]
        )

    def _execute_arrload(self, operands):
        dest_reg, arr_id, idx = self._operand_values(operands)
        self.memory.registers[dest_reg] = self.memory.arrays[arr_id][idx]

    def _execute_arrstore(self, operands):
        arr_id, idx, src_reg = self._operand_values(operands)
        self.memory.arrays[arr_id][idx] = self.memory.registers[src_reg]

    def _execute_arrlen(self, operands):
        dest_reg, arr_id = self._operand_values(operands)
        self.memory.registers[dest_reg] = len(self.memory.arrays[arr_id])

    def _execute_arrnew(self, operands):
        (arr_id,) = self._operand_values(operands)
        self.memory.arrays[arr_id] = []

    def _execute_arrappend(self, operands):
        arr_id, src_reg = self._operand_values(operands)
        self.memory.arrays[arr_id].append(self.memory.registers[src_reg])

    def _execute_arrslice(self, operands):
        dest_arr, src_arr, start_idx, end_idx = self._operand_values(operands)
        self.memory.arrays[dest_arr] = self.memory.arrays[src_arr][start_idx:end_idx]

    def _execute_arradd(self, operands):
        dest_arr, arr_a, arr_b = self._operand_values(operands)
        self._binary_array_op(dest_arr, arr_a, arr_b, lambda a, b: a + b)

    def _execute_arrsub(self, operands):
        dest_arr, arr_a, arr_b = self._operand_values(operands)
        self._binary_array_op(dest_arr, arr_a, arr_b, lambda a, b: a - b)

    def _execute_arrmuls(self, operands):
        dest_arr, src_arr, scalar_reg = self._operand_values(operands)
        scalar = self.memory.registers[scalar_reg]

        self.memory.arrays[dest_arr] = [x * scalar for x in self.memory.arrays[src_arr]]

    def _execute_arrdot(self, operands):
        dest_reg, arr_a, arr_b = self._operand_values(operands)

        if len(self.memory.arrays[arr_a]) != len(self.memory.arrays[arr_b]):
            raise ValueError("Array lengths must match.")

        self.memory.registers[dest_reg] = sum(
            a * b
            for a, b in zip(
                self.memory.arrays[arr_a],
                self.memory.arrays[arr_b],
            )
        )

    def _execute_arrnorm(self, operands):
        dest_reg, arr_id = self._operand_values(operands)

        norm_squared = sum(x * x for x in self.memory.arrays[arr_id])
        self.memory.registers[dest_reg] = math.sqrt(norm_squared)

    def _execute_jump(self, operands):
        (target_region,) = self._operand_values(operands)
        self._jump_to_region(target_region)

    def _execute_cjump(self, operands):
        cond_reg, target_region = self._operand_values(operands)
        if self.memory.registers[cond_reg] != 0:
            self._jump_to_region(target_region)

    def _execute_halt(self, operands):
        # It's assumed "operands" is a single-element list holding a region ID.
        print(f"Halting at region {operands[0]}.")
        self.ep.halted = True

    def _execute_push(self, operands):
        (src_reg,) = self._operand_values(operands)
        self.memory.stack.append(self.memory.registers[src_reg])

    def _execute_pop(self, operands):
        if not self.memory.stack:
            raise RuntimeError("POP on empty stack.")

        (dest_reg,) = self._operand_values(operands)
        self.memory.registers[dest_reg] = self.memory.stack.pop()

    def _execute_peek(self, operands):
        if not self.memory.stack:
            raise RuntimeError("PEEK on empty stack.")

        (dest_reg,) = self._operand_values(operands)
        self.memory.registers[dest_reg] = self.memory.stack[-1]

    def _execute_cmpeq(self, operands):
        dest, a, b = self._operand_values(operands)
        self.memory.registers[dest] = float(
            self.memory.registers[a] == self.memory.registers[b]
        )

    def _execute_cmpgt(self, operands):
        dest, a, b = self._operand_values(operands)
        self.memory.registers[dest] = float(
            self.memory.registers[a] > self.memory.registers[b]
        )

    def _execute_cmplt(self, operands):
        dest, a, b = self._operand_values(operands)
        self.memory.registers[dest] = float(
            self.memory.registers[a] < self.memory.registers[b]
        )

    def _execute_cmpne(self, operands):
        dest, a, b = self._operand_values(operands)
        self.memory.registers[dest] = float(
            self.memory.registers[a] != self.memory.registers[b]
        )

    def _execute_loadconst(self, operands):
        dest_reg, cnst_id = self._operand_values(operands)
        self.memory.registers[dest_reg] = self.memory.constants[cnst_id]

    def _execute_constadd(self, operands):
        dest_reg, cnst_id, src_reg = self._operand_values(operands)
        self.memory.registers[dest_reg] = (
            self.memory.constants[cnst_id] + self.memory.registers[src_reg]
        )

    def _execute_constsub(self, operands):
        dest_reg, cnst_id, src_reg = self._operand_values(operands)
        self.memory.registers[dest_reg] = (
            self.memory.constants[cnst_id] - self.memory.registers[src_reg]
        )

    def _execute_rowload(self, operands):
        array_id, table_id, row_index = self._operand_values(operands)
        try:
            self.memory.arrays[array_id] = self.memory.tables[table_id][
                row_index
            ].copy()

        except KeyError as exc:
            raise RuntimeError(
                f"ROWLOAD failed: table {table_id}, row {row_index} does not exist."
            ) from exc

    def _execute_rowstore(self, operands):
        table_id, row_index, array_id = self._operand_values(operands)

        # Create the table on first use.
        if table_id not in self.memory.tables:
            self.memory.tables[table_id] = {}

        self.memory.tables[table_id][row_index] = self.memory.arrays[array_id].copy()

    def _execute_output(self, operands):
        # Operands are stored as tuples, e.g., ("register", 0).
        # Parse the operand tuple's components.
        operand_type, operand_value = operands[0]

        if operand_type == "register":
            self.memory.outputs.append(self.memory.registers[operand_value])

        elif operand_type == "array":
            self.memory.outputs.append(self.memory.arrays[operand_value].copy())

        else:
            raise ValueError(f"OUTPUT does not support operand type: {operand_type}")

    def _execute_trace(self, operands):
        # Operands are stored as tuples, e.g., ("array", 0).
        # Parse the operand tuple's components.
        operand_type, operand_value = operands[0]

        if operand_type == "register":
            print(f"TRACE R{operand_value} = {self.memory.registers[operand_value]}")
        elif operand_type == "array":
            print(f"TRACE ARR{operand_value} = {self.memory.arrays[operand_value]}")
        else:
            raise ValueError(f"TRACE does not support operand type: {operand_type}")

    def _execute_breakpoint(self, operands):
        # It's assumed "operands" is a single-element list holding a region ID.
        raise BreakpointHit(
            f"Breakpoint reached at region {operands[0]} ({self.ep.x}, {self.ep.y}), "
            f"direction={self.ep.direction}."
        )

    def _find_entry_region(self) -> Region | None:
        # Get all opcode regions.
        opcode_regions = [r for r in self.regions.values() if r.kind == "opcode"]

        # Get the entry opcode region by searching the regions' "entry" property.
        # Assumes only one opcode region has an "entry" property that's True.
        return next((r for r in opcode_regions if r.entry is True), None)

    def __init__(self, instructions, regions, assigned, biasdir="RIGHT"):
        self.assigned = assigned
        self.instructions = instructions
        self.regions = regions

        # Runtime data.
        self.memory = RuntimeMemory()

        # Execution pointer initialisation.
        entry_region: Region | None = self._find_entry_region()
        if entry_region is None:
            raise ValueError("No entry opcode region found.")

        entry_id = entry_region.id
        cx, cy = self.regions[entry_id].centroid
        self.ep = ExecutionPointer(
            x=cx,
            y=cy,
            direction=biasdir,
            region_id=entry_id,
        )

    def _jump_to_region(self, region_id: int) -> None:
        if region_id not in self.regions:
            raise ValueError(f"Jump target region {region_id} does not exist.")

        cx, cy = self.regions[region_id].centroid
        self._enter_region(region_id, cx, cy)

    ############################################################################
    ############################################################################
    # --------------------------------------------------------------------------
    # Instruction execution.
    # --------------------------------------------------------------------------
    def _execute_instruction(self, region_id: int) -> None:
        handlers = {
            "ADD": self._execute_add,
            "SUB": self._execute_sub,
            "MUL": self._execute_mul,
            "DIV": self._execute_div,
            "NEG": self._execute_neg,
            "ABS": self._execute_abs,
            "POW": self._execute_pow,
            "SQRT": self._execute_sqrt,
            "EXP": self._execute_exp,
            "LOG": self._execute_log,
            "MIN": self._execute_min,
            "MAX": self._execute_max,
            "ARRLOAD": self._execute_arrload,
            "ARRSTORE": self._execute_arrstore,
            "ARRLEN": self._execute_arrlen,
            "ARRNEW": self._execute_arrnew,
            "ARRAPPEND": self._execute_arrappend,
            "ARRSLICE": self._execute_arrslice,
            "ARRADD": self._execute_arradd,
            "ARRSUB": self._execute_arrsub,
            "ARRMULS": self._execute_arrmuls,
            "ARRDOT": self._execute_arrdot,
            "ARRNORM": self._execute_arrnorm,
            "JUMP": self._execute_jump,
            "CJUMP": self._execute_cjump,
            "HALT": self._execute_halt,
            "PUSH": self._execute_push,
            "POP": self._execute_pop,
            "PEEK": self._execute_peek,
            "CMPEQ": self._execute_cmpeq,
            "CMPGT": self._execute_cmpgt,
            "CMPLT": self._execute_cmplt,
            "CMPNE": self._execute_cmpne,
            "LOADCONST": self._execute_loadconst,
            "CONSTADD": self._execute_constadd,
            "CONSTSUB": self._execute_constsub,
            "ROWLOAD": self._execute_rowload,
            "ROWSTORE": self._execute_rowstore,
            "OUTPUT": self._execute_output,
            "TRACE": self._execute_trace,
            "BREAKPOINT": self._execute_breakpoint,
        }

        instr = self.instructions[region_id]
        opcode = instr.opcode
        operands = instr.operands

        if opcode in handlers:
            # Pass region ID to HALT and BREAKPOINT.
            if opcode in ["HALT", "BREAKPOINT"]:
                operands = [region_id]

            # Opcode execution.
            handlers[opcode](operands)
        else:
            raise ValueError(f"Unknown opcode: {opcode}")

    ############################################################################
    ############################################################################

    ############################################################################
    ############################################################################

    # Operand skipping.
    def _skip_operands(self):
        dx, dy = direction_vectors[self.ep.direction]

        height, width = self.assigned.shape

        while True:
            nx = self.ep.x + dx
            ny = self.ep.y + dy

            # Halt if the edge of the BIAS image has been reached.
            if not (0 <= nx < width and 0 <= ny < height):
                self.ep.halted = True
                return

            next_region = self.assigned[ny, nx]

            # On reaching background pixels, return.
            if next_region == -1:
                self.ep.x = nx
                self.ep.y = ny
                return

            if self.regions[next_region].kind == "operand":
                # Keep skipping.
                self.ep.x = nx
                self.ep.y = ny
                continue

            if self.regions[next_region].kind == "opcode":
                # Enter and execute.
                self._enter_region(next_region, nx, ny)
                self._execute_instruction(next_region)
                return

    ############################################################################
    ############################################################################

    ############################################################################
    ############################################################################

    # --------------------------------------------------------------------------
    # Execution pointer movement.
    # --------------------------------------------------------------------------
    def step(self) -> None:
        """
        Advance the execution pointer by one step.

        Moves the execution pointer in its current direction. Operand regions
        are skipped automatically, while entering an opcode region causes the
        associated instruction to be executed. Execution halts if the edge of
        the BIAS image is reached.
        """

        if self.ep.halted:
            return

        dx, dy = direction_vectors[self.ep.direction]

        nx = self.ep.x + dx
        ny = self.ep.y + dy

        # Halt if the edge of the BIAS image has been reached.
        height, width = self.assigned.shape
        if not (0 <= nx < width and 0 <= ny < height):
            self.ep.halted = True
            return

        next_region = self.assigned[ny, nx]

        # If the pointer reaches background pixels, return.
        if next_region == -1:
            self.ep.x = nx
            self.ep.y = ny
            return

        # If in the same opcode region, move inside the region.
        if next_region == self.ep.region_id:
            self.ep.x = nx
            self.ep.y = ny
            return

        # If in an operand region, skip until reaching an opcode or background.
        if self.regions[next_region].kind == "operand":
            self._skip_operands()
            return

        # If in a new opcode region, enter and execute it.
        if self.regions[next_region].kind == "opcode":
            self._enter_region(next_region, nx, ny)
            self._execute_instruction(next_region)
            return

    ############################################################################
    ############################################################################

    ############################################################################
    ############################################################################

    # Run BIAS program.
    def run(self, max_steps=100000) -> None:
        """
        Execute a BIAS program.

        Executes the entry instruction, then repeatedly advances the execution
        pointer until the program halts or the maximum number of steps is
        reached.

        Args:
            max_steps: Maximum number of execution steps to perform.
        """

        # Execute the entry instruction.
        self._execute_instruction(self.ep.region_id)

        # Step through image to find other instructions.
        for _ in range(max_steps):
            if self.ep.halted:
                break
            self.step()


###############################################################################
###############################################################################
