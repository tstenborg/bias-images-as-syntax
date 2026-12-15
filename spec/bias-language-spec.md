# BIAS (Bias Images As Syntax): Language Specification

BIAS is a programming language that encodes programs as astronomical CCD bias
frames. BIAS programs are stored as valid FITS files.

This document provides a BIAS language specification. That includes its
syntax, semantics and pixel rules.

BIAS programs support floating point operations.

## Table of Contents

- [Data Structures](#data-structures)
- [Instruction Set](#instruction-set)
  - [Scalar Mathematics Operations](#scalar-mathematics-operations)
  - [Array Element Operations](#array-element-operations)
  - [Array Structural Operations](#array-structural-operations)
  - [Array Mathematics Operations](#array-mathematics-operations)
  - [Flow Control Operations](#flow-control-operations)
  - [Memory Operations](#memory-operations)
  - [Comparison Operations](#comparison-operations)
  - [Constant Operations](#constant-operations)
  - [Table Operations](#table-operations)
  - [Output Operations](#output-operations)
  - [Debug Operations](#debug-operations)
- [Pixel to Instruction Mapping](#pixel-to-instruction-mapping)

## Data Structures

Supported data structures.

- Scalars.
- Arrays.

Arrays may be up to 68 elements long. Each array element is a scalar.

## Instruction Set

### Scalar Mathematics Operations

The operations in this section operate on the scalar registers R0&ndash;R9.

#### ADD

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = \text{register\\_source\\_a} + \text{register\\_source\\_b}$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source_a, register_source_b.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Addition. Adds the values from two source registers and stores the result in a specified destination register.

#### SUB

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = \text{register\\_source\\_a} - \text{register\\_source\\_b}$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source_a, register_source_b.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Subtraction. Subtracts the value in one source register from the value in another source register, and stores the result in a specified destination register.

#### MUL

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = \text{register\\_source\\_a} \times \text{register\\_source\\_b}$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source_a, register_source_b.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Multiplication. Multiplies the values from two source registers and stores the result in a specified destination register.

#### DIV

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = \text{register\\_source\\_a} \div \text{register\\_source\\_b}$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source_a, register_source_b.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Division. Divides the value in one source register by the value in another source register, and stores the result in a specified destination register.

#### NEG

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = -\text{register\\_source}$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Arithmetic negation. Negates the value in a source register and stores the result in a specified destination register.

#### ABS

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = \vert \text{register\\_source} \vert$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Absolute value. Computes the absolute value of a value in a source register, and stores the result in a specified destination register.

#### POW

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = {\text{register\\_base}}^{\text{register\\_exponent}}$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_base, register_exponent.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Power. Raises the value of a base in a register to the value of an exponent in another register, and stores the result in a specified destination register.

#### SQRT

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = \sqrt{\text{register\\_source}}$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Square root. Computes the square root of a value in a source register and stores the result in a specified destination register.

#### EXP

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = e^{\text{register\\_source}}$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Exponential. Computes the exponential function of the value in a source register and stores the result in a specified destination register.

#### LOG

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = \ln{\text{register\\_source}}$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Logarithm. Computes the natural logarithm of the value in a source register and stores the result in a specified destination register.

#### MIN

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = \text{min} \( \text{register\\_source\\_a}, \text{register\\_source\\_b} \)$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source_a, register_source_b.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Minimum. Compares a value in a source register with a value in another source register, and returns the minimum value to a specified destination register.

#### MAX

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** $\text{register\\_destination} = \text{max} \( \text{register\\_source\\_a}, \text{register\\_source\\_b} \)$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source_a, register_source_b.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Maximum. Compares a value in a source register with a value in another source register, and returns the maximum value to a specified destination register.

### Array Element Operations

The operations in this section operate on the arrays ARR0&ndash;ARR9. The two
operations support arbitrary-dimension vector mathematics.

#### ARRLOAD

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** register = array[index]

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register, array_id, index.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Array load. Copies a value from an array element to a scalar register.

#### ARRSTORE

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** array[index] = register

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** array_id, index, register.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Array store. Copies a value from a scalar register to an array element.

### Array Structural Operations

The operations in this section operate on the arrays ARR0&ndash;ARR9.

#### ARRLEN

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** register = length(array)

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register, array_id

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Array length. Computes the length of a specified array, and stores the result in a specified register.

#### ARRNEW

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** array = []

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** array_id

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Creates a new empty array.

#### ARRAPPEND

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** array.push(register)

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** array_id, register

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Appends the value in a register to a specified array.

#### ARRSLICE

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** array_destination = array_source[index_start : index_end]

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** array_id_destination, array_id_source, index_start, index_end

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Array slice. Extracts the contents of a source array, from elements starting from a specified start index, through to a specified end index, and copies them to a specified destination array.

### Array Mathematics Operations

The operations in this section operate, elementwise, on the arrays
ARR0&ndash;ARR9.

#### ARRADD

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** array_destination[i] = array_source_a[i] + array_source_b[i]

<!-- jscpd:ignore-start -->

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** array_destination, array_source_a, array_source_b

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Elementwise addition. Every \_i_th element of one source array is added to the corresponding \_i_th element in another source array, and the result stored in a specified destination array.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;E.g., for arrays $$\underline{a}$$, $$\underline{b}$$,

<!-- jscpd:ignore-end -->

$$
\begin{eqnarray}
\underline{a} &=& (a_1, a_2, a_3),\\
\underline{b} &=& (b_1, b_2, b_3),\\
\underline{a} + \underline{b} &=& \( a_1 + b_1, a_2 + b_2, a_3 + b_3 \).
\end{eqnarray}
$$

#### ARRSUB

<!-- jscpd:ignore-start -->

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** array_destination[i] = array_source_a[i] $-$ array_source_b[i]

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** array_destination, array_source_a, array_source_b

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Elementwise subtraction. Every \_i_th element of one source array is subtracted from the corresponding \_i_th element in another source array, and the result stored in a specified destination array.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;E.g., for arrays $$\underline{a}$$, $$\underline{b}$$,

$$
\begin{eqnarray}
\underline{a} &=& (a_1, a_2, a_3),\\
\underline{b} &=& (b_1, b_2, b_3),\\
\underline{a} - \underline{b} &=& \( a_1 - b_1, a_2 - b_2, a_3 - b_3 \).
\end{eqnarray}
$$

<!-- jscpd:ignore-end -->

#### ARRMULS

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** array_destination[i] = array_source[i] $\times$ register

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** array_id_destination, array_id_source, register

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Multiplication by a scalar. Every element of a source array is multiplied by a value in a scalar register, and the result stored in a specified destination array.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;E.g., for array $$\underline{a}$$,

$$
\begin{eqnarray}
\underline{a} &=& (a_1, a_2, a_3),\\
\underline{a} \times 2 &=& \( 2a_1, 2a_2, 2a_3 \).
\end{eqnarray}
$$

#### ARRDOT

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** register = ${\sum_{i=1}^{n}}$ array_source_a[i] \* array_source_b[i]

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register, array_id_source_a, array_id_source_b

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Dot product. The dot product of two source arrays, each of _n_ elements, is calculated and the result stored in a specified destination register.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;E.g., for arrays $$\underline{a}$$, $$\underline{b}$$,

$$
\begin{eqnarray}
\underline{a} &=& (a_1, a_2, a_3),\\
\underline{b} &=& (b_1, b_2, b_3),\\
\underline{a} \cdot \underline{b} &=& \sum_{i=1}^{n} a_ib_i = a_1b_1 + a_2b_2 + a_3b_3.
\end{eqnarray}
$$

#### ARRNORM

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** register = $\vert\vert$ array_source $\vert\vert$

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register, array_id_source

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Euclidean norm. The Euclidean norm of a source array is computed, and the result stored in a specified destination register.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;E.g., for array $\underline{a}$,

$$
\begin{eqnarray}
\underline{a} &=& (a_1, a_2, a_3),\\
\left\lVert \underline{a} \right\rVert &=& \sqrt{a_1^2 + a_2^2 + a_3^2}.
\end{eqnarray}
$$

### Flow Control Operations

#### JUMP

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** control_operand

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Jump. Moves the execution
pointer to the centroid of another opcode region. The jump target is specified
by a control operand.

#### CJUMP

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register, control_operand

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Conditional jump. If the
value in a specified register is != 0, a jump to another opcode region centroid
is performed. The jump target is specified by a control operand.

#### HALT

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Halt. Terminates a
program.

### Memory Operations

The operations in this section provide BIAS with stack manipulation support.

#### PUSH

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Push. Pushes (copies) the
value of a scalar register onto the top of the stack.

#### POP

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Pop. Pops the value at the
top of the stack off the stack, and into a specified register.

#### PEEK

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Peek. Reads the value at
the top of the stack, into a specified register, without removing it from the
stack.

### Comparison Operations

#### CMPEQ

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** register_destination = (register_source_a == register_source_b) ? 1 : 0

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source_a, register_source_b.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** A comparison test that returns 1 if the value in a register is equal to the value in another register. Returns 0 otherwise. Stores the result in a specified destination register.

#### CMPGT

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** register_destination = (register_source_a > register_source_b) ? 1 : 0

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source_a, register_source_b.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** A comparison test that returns 1 if the value in a register is greater than the value in another register. Returns 0 otherwise. Stores the result in a specified destination register.

#### CMPLT

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** register_destination = (register_source_a < register_source_b) ? 1 : 0

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source_a, register_source_b.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** A comparison test that returns 1 if the value in a register is less than the value in another register. Returns 0 otherwise. Stores the result in a specified destination register.

#### CMPNE

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** register_destination = (register_source_a != register_source_b) ? 1 : 0

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, register_source_a, register_source_b.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** A comparison test that returns 1 if the value in a register is not equal to the value in another register. Returns 0 otherwise. Stores the result in a specified destination register.

### Constant Operations

The operations in this section support BIAS using constant values stored in
FITS sidecars (data from the primary header or _BIASDATA_ extension).

#### LOADCONST

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** register = constant

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register, constant_id.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Constant load. Copies a
value from a constant operand to a scalar register.

#### CONSTADD

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** register_destination = constant + register_source

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, constant_id, register_source.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Constant addition. Adds a
value in a source register to the value of a constant operand, then stores the
result in a specified destination register.

#### CONSTSUB

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Operation:** register_destination = constant - register_source

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** register_destination, constant_id, register_source.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Constant subtraction.
Subtracts a value in a source register from the value of a constant operand,
then stores the result in a specified destination register.

### Table Operations

The operations in this section operate on tables stored in the extension
_BIASDATA_.

#### ROWLOAD

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** array_id, table_id, row_index.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Copies row _i_ of a
specified table, into a specified array.

#### ROWSTORE

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** table_id, row_index, array_id.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Stores a copy of a
specified array into row _i_ of a specified table. If the specified table does
not exist, it is created automatically. If the specified row does not exist, it
is created automatically. If the specified row already exists, it is replaced.

### Output Operations

#### OUTPUT

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** operand

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Stores the current value
of a register or array in the runtime output buffer. The output buffer
accumulates program results and may later be consumed by external tools or
exported to other formats. The operand parameter, a tuple, specifies a scalar
register ID or array ID, e.g., ("register", 0).

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Notes:**

- Register outputs are stored as scalar values.
- Array outputs are stored as array values.
- OUTPUT does not write directly to standard output.
- Use TRACE to emit diagnostic information to standard output.

### Debug Operations

#### TRACE

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Ordered parameters:** operand

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Emits the current state of
a register or array to standard output (stdout). The operand parameter, a
tuple, specifies a scalar register ID or array ID, e.g., ("array", 0).

#### BREAKPOINT

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Description:** Interrupts program
execution and raises a breakpoint event, enabling inspection of program state.
Uses no parameters.

## Pixel to Instruction Mapping

16-bit (0&ndash;65535) pixel intensities are assumed. Different intensity
bands are reserved for different instructions. The bands are tabulated below.

### Pixel Intensity Bands, Summary

| Intensity Band              | Instruction                                           |
| :-------------------------- | :---------------------------------------------------- |
| 0&ndash;4095                | Opcodes.                                              |
| 4096&ndash;8191             | Scalar register operands.                             |
| 8192&ndash;12287            | Array ID operands.                                    |
| 12288&ndash;16383           | Array index operands.                                 |
| 16384&ndash;20479           | Constant operands.                                    |
| 20480&ndash;24575           | Control operands.                                     |
| 24576&ndash;65535<br>&nbsp; | Background region<br>/ reserved for future expansion. |

### Pixel Intensity Bands, Detailed

| Intensity Band                                      | Instruction                                           |
| :-------------------------------------------------- | :---------------------------------------------------- |
| 0&ndash;4095                                        | Opcodes.                                              |
| &nbsp;&nbsp;&nbsp;0&ndash;511                       | &nbsp;&nbsp;&nbsp;Scalar mathematics operations.      |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;0&ndash;41      | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ADD.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;42&ndash;83     | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;SUB.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;84&ndash;125    | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;MUL.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;126&ndash;167   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;DIV.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;168&ndash;209   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;NEG.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;210&ndash;251   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ABS.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;252&ndash;293   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;POW.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;294&ndash;335   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;SQRT.             |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;336&ndash;377   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;EXP.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;378&ndash;419   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;LOG.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;420&ndash;461   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;MIN.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;462&ndash;503   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;MAX.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;504&ndash;511   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-                 |
| &nbsp;&nbsp;&nbsp;512&ndash;767                     | &nbsp;&nbsp;&nbsp;Array element operations.           |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;512&ndash;639   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ARRLOAD.          |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;640&ndash;767   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ARRSTORE.         |
| &nbsp;&nbsp;&nbsp;768&ndash;1023                    | &nbsp;&nbsp;&nbsp;Array structural operations.        |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;768&ndash;831   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ARRLEN.           |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;832&ndash;895   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ARRNEW.           |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;896&ndash;959   | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ARRAPPEND.        |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;960&ndash;1023  | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ARRSLICE.         |
| &nbsp;&nbsp;&nbsp;1024&ndash;1279                   | &nbsp;&nbsp;&nbsp;Array mathematics operations.       |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1024&ndash;1074 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ARRADD.           |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1075&ndash;1125 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ARRSUB.           |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1126&ndash;1176 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ARRMULS.          |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1177&ndash;1227 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ARRDOT.           |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1228&ndash;1278 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ARRNORM.          |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1279            | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-                 |
| &nbsp;&nbsp;&nbsp;1280&ndash;1535                   | &nbsp;&nbsp;&nbsp;Flow control operations.            |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1280&ndash;1365 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;JUMP.             |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1366&ndash;1450 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;CJUMP.            |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1451&ndash;1535 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;HALT.             |
| &nbsp;&nbsp;&nbsp;1536&ndash;1791                   | &nbsp;&nbsp;&nbsp;Memory operations.                  |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1536&ndash;1620 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;PUSH.             |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1621&ndash;1705 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;POP.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1706&ndash;1790 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;PEEK.             |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1791            | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-                 |
| &nbsp;&nbsp;&nbsp;1792&ndash;2047                   | &nbsp;&nbsp;&nbsp;Comparison operations.              |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1792&ndash;1855 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;CMPEQ.            |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1856&ndash;1919 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;CMPGT.            |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1920&ndash;1983 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;CMPLT.            |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;1984&ndash;2047 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;CMPNE.            |
| &nbsp;&nbsp;&nbsp;2048&ndash;2303                   | &nbsp;&nbsp;&nbsp;Constant operations.                |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2048&ndash;2132 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;LOADCONST.        |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2133&ndash;2217 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;CONSTADD.         |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2218&ndash;2302 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;CONSTSUB.         |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2303            | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-                 |
| &nbsp;&nbsp;&nbsp;2304&ndash;2559                   | &nbsp;&nbsp;&nbsp;Table operations.                   |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2304&ndash;2367 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ROWLOAD.          |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2368&ndash;2431 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;ROWSTORE.         |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2432&ndash;2559 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-                 |
| &nbsp;&nbsp;&nbsp;2560&ndash;2815                   | &nbsp;&nbsp;&nbsp;Output operations.                  |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2560&ndash;2687 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;OUTPUT.           |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2688&ndash;2815 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;-                 |
| &nbsp;&nbsp;&nbsp;2816&ndash;3071                   | &nbsp;&nbsp;&nbsp;Debug operations.                   |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2816&ndash;2943 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;TRACE.            |
| &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;2944&ndash;3071 | &nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;BREAKPOINT.       |
| &nbsp;&nbsp;&nbsp;3072&ndash;4095                   | &nbsp;&nbsp;&nbsp;Reserved for future expansion.      |
| 4096&ndash;8191                                     | Scalar register operands.                             |
| &nbsp;&nbsp;&nbsp;4096&ndash;4195                   | &nbsp;&nbsp;&nbsp;R0 scalar register.                 |
| &nbsp;&nbsp;&nbsp;4196&ndash;4295                   | &nbsp;&nbsp;&nbsp;R1 scalar register.                 |
| &nbsp;&nbsp;&nbsp;4296&ndash;4395                   | &nbsp;&nbsp;&nbsp;R2 scalar register.                 |
| &nbsp;&nbsp;&nbsp;4396&ndash;4495                   | &nbsp;&nbsp;&nbsp;R3 scalar register.                 |
| &nbsp;&nbsp;&nbsp;4496&ndash;4595                   | &nbsp;&nbsp;&nbsp;R4 scalar register.                 |
| &nbsp;&nbsp;&nbsp;4596&ndash;4695                   | &nbsp;&nbsp;&nbsp;R5 scalar register.                 |
| &nbsp;&nbsp;&nbsp;4696&ndash;4795                   | &nbsp;&nbsp;&nbsp;R6 scalar register.                 |
| &nbsp;&nbsp;&nbsp;4796&ndash;4895                   | &nbsp;&nbsp;&nbsp;R7 scalar register.                 |
| &nbsp;&nbsp;&nbsp;4896&ndash;4995                   | &nbsp;&nbsp;&nbsp;R8 scalar register.                 |
| &nbsp;&nbsp;&nbsp;4996&ndash;5095                   | &nbsp;&nbsp;&nbsp;R9 scalar register.                 |
| &nbsp;&nbsp;&nbsp;5096&ndash;8191                   | &nbsp;&nbsp;&nbsp;Reserved for future expansion.      |
| 8192&ndash;12287                                    | Array ID operands.                                    |
| &nbsp;&nbsp;&nbsp;8192&ndash;8291                   | &nbsp;&nbsp;&nbsp;ARR0 array.                         |
| &nbsp;&nbsp;&nbsp;8292&ndash;8391                   | &nbsp;&nbsp;&nbsp;ARR1 array.                         |
| &nbsp;&nbsp;&nbsp;8392&ndash;8491                   | &nbsp;&nbsp;&nbsp;ARR2 array.                         |
| &nbsp;&nbsp;&nbsp;8492&ndash;8591                   | &nbsp;&nbsp;&nbsp;ARR3 array.                         |
| &nbsp;&nbsp;&nbsp;8592&ndash;8691                   | &nbsp;&nbsp;&nbsp;ARR4 array.                         |
| &nbsp;&nbsp;&nbsp;8692&ndash;8791                   | &nbsp;&nbsp;&nbsp;ARR5 array.                         |
| &nbsp;&nbsp;&nbsp;8792&ndash;8891                   | &nbsp;&nbsp;&nbsp;ARR6 array.                         |
| &nbsp;&nbsp;&nbsp;8892&ndash;8991                   | &nbsp;&nbsp;&nbsp;ARR7 array.                         |
| &nbsp;&nbsp;&nbsp;8992&ndash;9091                   | &nbsp;&nbsp;&nbsp;ARR8 array.                         |
| &nbsp;&nbsp;&nbsp;9092&ndash;9191                   | &nbsp;&nbsp;&nbsp;ARR9 array.                         |
| &nbsp;&nbsp;&nbsp;9192&ndash;12287                  | &nbsp;&nbsp;&nbsp;Reserved for future expansion.      |
| 12288&ndash;16383                                   | Array index operands.                                 |
| &nbsp;&nbsp;&nbsp;12288&ndash;12347                 | &nbsp;&nbsp;&nbsp;Array index 0.                      |
| &nbsp;&nbsp;&nbsp;12348&ndash;12407                 | &nbsp;&nbsp;&nbsp;Array index 1.                      |
| &nbsp;&nbsp;&nbsp;12408&ndash;12467                 | &nbsp;&nbsp;&nbsp;Array index 2.                      |
| &nbsp;&nbsp;&nbsp;12468&ndash;12527                 | &nbsp;&nbsp;&nbsp;Array index 3.                      |
| &nbsp;&nbsp;&nbsp;12528&ndash;12587                 | &nbsp;&nbsp;&nbsp;Array index 4.                      |
| &nbsp;&nbsp;&nbsp;12588&ndash;12647                 | &nbsp;&nbsp;&nbsp;Array index 5.                      |
| &nbsp;&nbsp;&nbsp;12648&ndash;12707                 | &nbsp;&nbsp;&nbsp;Array index 6.                      |
| &nbsp;&nbsp;&nbsp;12708&ndash;12767                 | &nbsp;&nbsp;&nbsp;Array index 7.                      |
| &nbsp;&nbsp;&nbsp;12768&ndash;12827                 | &nbsp;&nbsp;&nbsp;Array index 8.                      |
| &nbsp;&nbsp;&nbsp;12828&ndash;12887                 | &nbsp;&nbsp;&nbsp;Array index 9.                      |
| &nbsp;&nbsp;&nbsp;12888&ndash;12947                 | &nbsp;&nbsp;&nbsp;Array index 10.                     |
| &nbsp;&nbsp;&nbsp;12948&ndash;13007                 | &nbsp;&nbsp;&nbsp;Array index 11.                     |
| &nbsp;&nbsp;&nbsp;13008&ndash;13067                 | &nbsp;&nbsp;&nbsp;Array index 12.                     |
| &nbsp;&nbsp;&nbsp;13068&ndash;13127                 | &nbsp;&nbsp;&nbsp;Array index 13.                     |
| &nbsp;&nbsp;&nbsp;13128&ndash;13187                 | &nbsp;&nbsp;&nbsp;Array index 14.                     |
| &nbsp;&nbsp;&nbsp;13188&ndash;13247                 | &nbsp;&nbsp;&nbsp;Array index 15.                     |
| &nbsp;&nbsp;&nbsp;13248&ndash;13307                 | &nbsp;&nbsp;&nbsp;Array index 16.                     |
| &nbsp;&nbsp;&nbsp;13308&ndash;13367                 | &nbsp;&nbsp;&nbsp;Array index 17.                     |
| &nbsp;&nbsp;&nbsp;13368&ndash;13427                 | &nbsp;&nbsp;&nbsp;Array index 18.                     |
| &nbsp;&nbsp;&nbsp;13428&ndash;13487                 | &nbsp;&nbsp;&nbsp;Array index 19.                     |
| &nbsp;&nbsp;&nbsp;13488&ndash;13547                 | &nbsp;&nbsp;&nbsp;Array index 20.                     |
| &nbsp;&nbsp;&nbsp;13548&ndash;13607                 | &nbsp;&nbsp;&nbsp;Array index 21.                     |
| &nbsp;&nbsp;&nbsp;13608&ndash;13667                 | &nbsp;&nbsp;&nbsp;Array index 22.                     |
| &nbsp;&nbsp;&nbsp;13668&ndash;13727                 | &nbsp;&nbsp;&nbsp;Array index 23.                     |
| &nbsp;&nbsp;&nbsp;13728&ndash;13787                 | &nbsp;&nbsp;&nbsp;Array index 24.                     |
| &nbsp;&nbsp;&nbsp;13788&ndash;13847                 | &nbsp;&nbsp;&nbsp;Array index 25.                     |
| &nbsp;&nbsp;&nbsp;13848&ndash;13907                 | &nbsp;&nbsp;&nbsp;Array index 26.                     |
| &nbsp;&nbsp;&nbsp;13908&ndash;13967                 | &nbsp;&nbsp;&nbsp;Array index 27.                     |
| &nbsp;&nbsp;&nbsp;13968&ndash;14027                 | &nbsp;&nbsp;&nbsp;Array index 28.                     |
| &nbsp;&nbsp;&nbsp;14028&ndash;14087                 | &nbsp;&nbsp;&nbsp;Array index 29.                     |
| &nbsp;&nbsp;&nbsp;14088&ndash;14147                 | &nbsp;&nbsp;&nbsp;Array index 30.                     |
| &nbsp;&nbsp;&nbsp;14148&ndash;14207                 | &nbsp;&nbsp;&nbsp;Array index 31.                     |
| &nbsp;&nbsp;&nbsp;14208&ndash;14267                 | &nbsp;&nbsp;&nbsp;Array index 32.                     |
| &nbsp;&nbsp;&nbsp;14268&ndash;14327                 | &nbsp;&nbsp;&nbsp;Array index 33.                     |
| &nbsp;&nbsp;&nbsp;14328&ndash;14387                 | &nbsp;&nbsp;&nbsp;Array index 34.                     |
| &nbsp;&nbsp;&nbsp;14388&ndash;14447                 | &nbsp;&nbsp;&nbsp;Array index 35.                     |
| &nbsp;&nbsp;&nbsp;14448&ndash;14507                 | &nbsp;&nbsp;&nbsp;Array index 36.                     |
| &nbsp;&nbsp;&nbsp;14508&ndash;14567                 | &nbsp;&nbsp;&nbsp;Array index 37.                     |
| &nbsp;&nbsp;&nbsp;14568&ndash;14627                 | &nbsp;&nbsp;&nbsp;Array index 38.                     |
| &nbsp;&nbsp;&nbsp;14628&ndash;14687                 | &nbsp;&nbsp;&nbsp;Array index 39.                     |
| &nbsp;&nbsp;&nbsp;14688&ndash;14747                 | &nbsp;&nbsp;&nbsp;Array index 40.                     |
| &nbsp;&nbsp;&nbsp;14748&ndash;14807                 | &nbsp;&nbsp;&nbsp;Array index 41.                     |
| &nbsp;&nbsp;&nbsp;14808&ndash;14867                 | &nbsp;&nbsp;&nbsp;Array index 42.                     |
| &nbsp;&nbsp;&nbsp;14868&ndash;14927                 | &nbsp;&nbsp;&nbsp;Array index 43.                     |
| &nbsp;&nbsp;&nbsp;14928&ndash;14987                 | &nbsp;&nbsp;&nbsp;Array index 44.                     |
| &nbsp;&nbsp;&nbsp;14988&ndash;15047                 | &nbsp;&nbsp;&nbsp;Array index 45.                     |
| &nbsp;&nbsp;&nbsp;15048&ndash;15107                 | &nbsp;&nbsp;&nbsp;Array index 46.                     |
| &nbsp;&nbsp;&nbsp;15108&ndash;15167                 | &nbsp;&nbsp;&nbsp;Array index 47.                     |
| &nbsp;&nbsp;&nbsp;15168&ndash;15227                 | &nbsp;&nbsp;&nbsp;Array index 48.                     |
| &nbsp;&nbsp;&nbsp;15228&ndash;15287                 | &nbsp;&nbsp;&nbsp;Array index 49.                     |
| &nbsp;&nbsp;&nbsp;15288&ndash;15347                 | &nbsp;&nbsp;&nbsp;Array index 50.                     |
| &nbsp;&nbsp;&nbsp;15348&ndash;15407                 | &nbsp;&nbsp;&nbsp;Array index 51.                     |
| &nbsp;&nbsp;&nbsp;15408&ndash;15467                 | &nbsp;&nbsp;&nbsp;Array index 52.                     |
| &nbsp;&nbsp;&nbsp;15468&ndash;15527                 | &nbsp;&nbsp;&nbsp;Array index 53.                     |
| &nbsp;&nbsp;&nbsp;15528&ndash;15587                 | &nbsp;&nbsp;&nbsp;Array index 54.                     |
| &nbsp;&nbsp;&nbsp;15588&ndash;15647                 | &nbsp;&nbsp;&nbsp;Array index 55.                     |
| &nbsp;&nbsp;&nbsp;15648&ndash;15707                 | &nbsp;&nbsp;&nbsp;Array index 56.                     |
| &nbsp;&nbsp;&nbsp;15708&ndash;15767                 | &nbsp;&nbsp;&nbsp;Array index 57.                     |
| &nbsp;&nbsp;&nbsp;15768&ndash;15827                 | &nbsp;&nbsp;&nbsp;Array index 58.                     |
| &nbsp;&nbsp;&nbsp;15828&ndash;15887                 | &nbsp;&nbsp;&nbsp;Array index 59.                     |
| &nbsp;&nbsp;&nbsp;15888&ndash;15947                 | &nbsp;&nbsp;&nbsp;Array index 60.                     |
| &nbsp;&nbsp;&nbsp;15948&ndash;16007                 | &nbsp;&nbsp;&nbsp;Array index 61.                     |
| &nbsp;&nbsp;&nbsp;16008&ndash;16067                 | &nbsp;&nbsp;&nbsp;Array index 62.                     |
| &nbsp;&nbsp;&nbsp;16068&ndash;16127                 | &nbsp;&nbsp;&nbsp;Array index 63.                     |
| &nbsp;&nbsp;&nbsp;16128&ndash;16187                 | &nbsp;&nbsp;&nbsp;Array index 64.                     |
| &nbsp;&nbsp;&nbsp;16188&ndash;16247                 | &nbsp;&nbsp;&nbsp;Array index 65.                     |
| &nbsp;&nbsp;&nbsp;16248&ndash;16307                 | &nbsp;&nbsp;&nbsp;Array index 66.                     |
| &nbsp;&nbsp;&nbsp;16308&ndash;16367                 | &nbsp;&nbsp;&nbsp;Array index 67.                     |
| &nbsp;&nbsp;&nbsp;16368&ndash;16383                 | &nbsp;&nbsp;&nbsp;-                                   |
| 16384&ndash;20479                                   | Constant operands.                                    |
| &nbsp;&nbsp;&nbsp;16384&ndash;16483                 | &nbsp;&nbsp;&nbsp;CONST 0.                            |
| &nbsp;&nbsp;&nbsp;16484&ndash;16583                 | &nbsp;&nbsp;&nbsp;CONST 1.                            |
| &nbsp;&nbsp;&nbsp;16584&ndash;16683                 | &nbsp;&nbsp;&nbsp;CONST 2.                            |
| &nbsp;&nbsp;&nbsp;16684&ndash;16783                 | &nbsp;&nbsp;&nbsp;CONST 3.                            |
| &nbsp;&nbsp;&nbsp;16784&ndash;16883                 | &nbsp;&nbsp;&nbsp;CONST 4.                            |
| &nbsp;&nbsp;&nbsp;16884&ndash;16983                 | &nbsp;&nbsp;&nbsp;CONST 5.                            |
| &nbsp;&nbsp;&nbsp;16984&ndash;17083                 | &nbsp;&nbsp;&nbsp;CONST 6.                            |
| &nbsp;&nbsp;&nbsp;17084&ndash;17183                 | &nbsp;&nbsp;&nbsp;CONST 7.                            |
| &nbsp;&nbsp;&nbsp;17184&ndash;17283                 | &nbsp;&nbsp;&nbsp;CONST 8.                            |
| &nbsp;&nbsp;&nbsp;17284&ndash;17383                 | &nbsp;&nbsp;&nbsp;CONST 9.                            |
| &nbsp;&nbsp;&nbsp;17384&ndash;17483                 | &nbsp;&nbsp;&nbsp;CONST 10.                           |
| &nbsp;&nbsp;&nbsp;17484&ndash;17583                 | &nbsp;&nbsp;&nbsp;CONST 11.                           |
| &nbsp;&nbsp;&nbsp;17584&ndash;17683                 | &nbsp;&nbsp;&nbsp;CONST 12.                           |
| &nbsp;&nbsp;&nbsp;17684&ndash;17783                 | &nbsp;&nbsp;&nbsp;CONST 13.                           |
| &nbsp;&nbsp;&nbsp;17784&ndash;17883                 | &nbsp;&nbsp;&nbsp;CONST 14.                           |
| &nbsp;&nbsp;&nbsp;17884&ndash;17983                 | &nbsp;&nbsp;&nbsp;CONST 15.                           |
| &nbsp;&nbsp;&nbsp;17984&ndash;18083                 | &nbsp;&nbsp;&nbsp;CONST 16.                           |
| &nbsp;&nbsp;&nbsp;18084&ndash;18183                 | &nbsp;&nbsp;&nbsp;CONST 17.                           |
| &nbsp;&nbsp;&nbsp;18184&ndash;18283                 | &nbsp;&nbsp;&nbsp;CONST 18.                           |
| &nbsp;&nbsp;&nbsp;18284&ndash;18383                 | &nbsp;&nbsp;&nbsp;CONST 19.                           |
| &nbsp;&nbsp;&nbsp;18384&ndash;18483                 | &nbsp;&nbsp;&nbsp;CONST 20.                           |
| &nbsp;&nbsp;&nbsp;18484&ndash;18583                 | &nbsp;&nbsp;&nbsp;CONST 21.                           |
| &nbsp;&nbsp;&nbsp;18584&ndash;18683                 | &nbsp;&nbsp;&nbsp;CONST 22.                           |
| &nbsp;&nbsp;&nbsp;18684&ndash;18783                 | &nbsp;&nbsp;&nbsp;CONST 23.                           |
| &nbsp;&nbsp;&nbsp;18784&ndash;18883                 | &nbsp;&nbsp;&nbsp;CONST 24.                           |
| &nbsp;&nbsp;&nbsp;18884&ndash;18983                 | &nbsp;&nbsp;&nbsp;CONST 25.                           |
| &nbsp;&nbsp;&nbsp;18984&ndash;19083                 | &nbsp;&nbsp;&nbsp;CONST 26.                           |
| &nbsp;&nbsp;&nbsp;19084&ndash;19183                 | &nbsp;&nbsp;&nbsp;CONST 27.                           |
| &nbsp;&nbsp;&nbsp;19184&ndash;19283                 | &nbsp;&nbsp;&nbsp;CONST 28.                           |
| &nbsp;&nbsp;&nbsp;19284&ndash;19383                 | &nbsp;&nbsp;&nbsp;CONST 29.                           |
| &nbsp;&nbsp;&nbsp;19384&ndash;19483                 | &nbsp;&nbsp;&nbsp;CONST 30.                           |
| &nbsp;&nbsp;&nbsp;19484&ndash;19583                 | &nbsp;&nbsp;&nbsp;CONST 31.                           |
| &nbsp;&nbsp;&nbsp;19584&ndash;19683                 | &nbsp;&nbsp;&nbsp;CONST 32.                           |
| &nbsp;&nbsp;&nbsp;19684&ndash;19783                 | &nbsp;&nbsp;&nbsp;CONST 33.                           |
| &nbsp;&nbsp;&nbsp;19784&ndash;19883                 | &nbsp;&nbsp;&nbsp;CONST 34.                           |
| &nbsp;&nbsp;&nbsp;19884&ndash;19983                 | &nbsp;&nbsp;&nbsp;CONST 35.                           |
| &nbsp;&nbsp;&nbsp;19984&ndash;20083                 | &nbsp;&nbsp;&nbsp;CONST 36.                           |
| &nbsp;&nbsp;&nbsp;20084&ndash;20183                 | &nbsp;&nbsp;&nbsp;CONST 37.                           |
| &nbsp;&nbsp;&nbsp;20184&ndash;20283                 | &nbsp;&nbsp;&nbsp;CONST 38.                           |
| &nbsp;&nbsp;&nbsp;20284&ndash;20383                 | &nbsp;&nbsp;&nbsp;CONST 39.                           |
| &nbsp;&nbsp;&nbsp;20384&ndash;20479                 | &nbsp;&nbsp;&nbsp;-                                   |
| 20480&ndash;24575                                   | Control operands.                                     |
| &nbsp;&nbsp;&nbsp;20480&ndash;20579                 | &nbsp;&nbsp;&nbsp;CTRL 0.                             |
| &nbsp;&nbsp;&nbsp;20580&ndash;20679                 | &nbsp;&nbsp;&nbsp;CTRL 1.                             |
| &nbsp;&nbsp;&nbsp;20680&ndash;20779                 | &nbsp;&nbsp;&nbsp;CTRL 2.                             |
| &nbsp;&nbsp;&nbsp;20780&ndash;20879                 | &nbsp;&nbsp;&nbsp;CTRL 3.                             |
| &nbsp;&nbsp;&nbsp;20880&ndash;20979                 | &nbsp;&nbsp;&nbsp;CTRL 4.                             |
| &nbsp;&nbsp;&nbsp;20980&ndash;21079                 | &nbsp;&nbsp;&nbsp;CTRL 5.                             |
| &nbsp;&nbsp;&nbsp;21080&ndash;21179                 | &nbsp;&nbsp;&nbsp;CTRL 6.                             |
| &nbsp;&nbsp;&nbsp;21180&ndash;21279                 | &nbsp;&nbsp;&nbsp;CTRL 7.                             |
| &nbsp;&nbsp;&nbsp;21280&ndash;21379                 | &nbsp;&nbsp;&nbsp;CTRL 8.                             |
| &nbsp;&nbsp;&nbsp;21380&ndash;21479                 | &nbsp;&nbsp;&nbsp;CTRL 9.                             |
| &nbsp;&nbsp;&nbsp;21480&ndash;21579                 | &nbsp;&nbsp;&nbsp;CTRL 10.                            |
| &nbsp;&nbsp;&nbsp;21580&ndash;21679                 | &nbsp;&nbsp;&nbsp;CTRL 11.                            |
| &nbsp;&nbsp;&nbsp;21680&ndash;21779                 | &nbsp;&nbsp;&nbsp;CTRL 12.                            |
| &nbsp;&nbsp;&nbsp;21780&ndash;21879                 | &nbsp;&nbsp;&nbsp;CTRL 13.                            |
| &nbsp;&nbsp;&nbsp;21880&ndash;21979                 | &nbsp;&nbsp;&nbsp;CTRL 14.                            |
| &nbsp;&nbsp;&nbsp;21980&ndash;22079                 | &nbsp;&nbsp;&nbsp;CTRL 15.                            |
| &nbsp;&nbsp;&nbsp;22080&ndash;22179                 | &nbsp;&nbsp;&nbsp;CTRL 16.                            |
| &nbsp;&nbsp;&nbsp;22180&ndash;22279                 | &nbsp;&nbsp;&nbsp;CTRL 17.                            |
| &nbsp;&nbsp;&nbsp;22280&ndash;22379                 | &nbsp;&nbsp;&nbsp;CTRL 18.                            |
| &nbsp;&nbsp;&nbsp;22380&ndash;22479                 | &nbsp;&nbsp;&nbsp;CTRL 19.                            |
| &nbsp;&nbsp;&nbsp;22480&ndash;22579                 | &nbsp;&nbsp;&nbsp;CTRL 20.                            |
| &nbsp;&nbsp;&nbsp;22580&ndash;22679                 | &nbsp;&nbsp;&nbsp;CTRL 21.                            |
| &nbsp;&nbsp;&nbsp;22680&ndash;22779                 | &nbsp;&nbsp;&nbsp;CTRL 22.                            |
| &nbsp;&nbsp;&nbsp;22780&ndash;22879                 | &nbsp;&nbsp;&nbsp;CTRL 23.                            |
| &nbsp;&nbsp;&nbsp;22880&ndash;22979                 | &nbsp;&nbsp;&nbsp;CTRL 24.                            |
| &nbsp;&nbsp;&nbsp;22980&ndash;23079                 | &nbsp;&nbsp;&nbsp;CTRL 25.                            |
| &nbsp;&nbsp;&nbsp;23080&ndash;23179                 | &nbsp;&nbsp;&nbsp;CTRL 26.                            |
| &nbsp;&nbsp;&nbsp;23180&ndash;23279                 | &nbsp;&nbsp;&nbsp;CTRL 27.                            |
| &nbsp;&nbsp;&nbsp;23280&ndash;23379                 | &nbsp;&nbsp;&nbsp;CTRL 28.                            |
| &nbsp;&nbsp;&nbsp;23380&ndash;23479                 | &nbsp;&nbsp;&nbsp;CTRL 29.                            |
| &nbsp;&nbsp;&nbsp;23480&ndash;23579                 | &nbsp;&nbsp;&nbsp;CTRL 30.                            |
| &nbsp;&nbsp;&nbsp;23580&ndash;23679                 | &nbsp;&nbsp;&nbsp;CTRL 31.                            |
| &nbsp;&nbsp;&nbsp;23680&ndash;23779                 | &nbsp;&nbsp;&nbsp;CTRL 32.                            |
| &nbsp;&nbsp;&nbsp;23780&ndash;23879                 | &nbsp;&nbsp;&nbsp;CTRL 33.                            |
| &nbsp;&nbsp;&nbsp;23880&ndash;23979                 | &nbsp;&nbsp;&nbsp;CTRL 34.                            |
| &nbsp;&nbsp;&nbsp;23980&ndash;24079                 | &nbsp;&nbsp;&nbsp;CTRL 35.                            |
| &nbsp;&nbsp;&nbsp;24080&ndash;24179                 | &nbsp;&nbsp;&nbsp;CTRL 36.                            |
| &nbsp;&nbsp;&nbsp;24180&ndash;24279                 | &nbsp;&nbsp;&nbsp;CTRL 37.                            |
| &nbsp;&nbsp;&nbsp;24280&ndash;24379                 | &nbsp;&nbsp;&nbsp;CTRL 38.                            |
| &nbsp;&nbsp;&nbsp;24380&ndash;24479                 | &nbsp;&nbsp;&nbsp;CTRL 39.                            |
| &nbsp;&nbsp;&nbsp;24480&ndash;24575                 | &nbsp;&nbsp;&nbsp;-                                   |
| 24576&ndash;65535<br>&nbsp;                         | Background region<br>/ reserved for future expansion. |
