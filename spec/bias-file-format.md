# BIAS (Bias Images As Syntax): File Format

BIAS files are valid astronomical FITS files, compatible with tools like
[SAOImageDS9](https://sites.google.com/cfa.harvard.edu/saoimageds9)
(colloquially, DS9).

## Table of Contents

- [FITS Introduction](#fits-introduction)
- [Program Data](#program-data)
- [Program Logic as FITS Data Units](#program-logic-as-fits-data-units)

## FITS Introduction

Flexible Image Transport System (FITS) files consist of Header-Data Unit
(HDUs). HDUs themselves comprise two parts.

- FITS Header: A collection of key-value text pairs holding HDU metadata.
- FITS Data Unit: Main data storage.

A FITS file can hold one or more HDUs. The first HDU is called the _primary
extension_. Subsequent HDUs are referred to as _extensions_.

### FITS Extension Types

The primary extension must be of type `PrimaryHDU`.

Standard types for other extensions include:

- `IMAGE` for an _N_-dimensional array of pixels.
- `BINTABLE` for data tables allowing mixed data types, scalars and arrays. Binary-formatted.
- `TABLE` for data tables allowing plain text values. Text-formatted.

## Program Data

BIAS employs a hybrid sidecar model; small, simple data and metadata in the
primary extension FITS header, and bulk numerical data in the FITS data units
of an extension _BIASDATA_.

---

<figure>
  <img src="../assets/bias-hybrid-data-sidecar.png" alt="Screenshot of BIAS hybrid sidecar data storage using FITS headers and a binary-table FITS extension." width="900">
  <figcaption>Figure 2. Example BIAS hybrid data sidecar. FITS header data, viewed with DS9 (top), and BIASDATA extension, viewed with <i>fv</i> (bottom).</figcaption>
</figure>

---

### Program Data and Metadata as FITS Headers

The FITS primary extension header is used as a sidecar to pass data and
metadata to BIAS programs. Headers are structured as sets of key-value pairs.
Key-value pairs are stored as lines of 80-character ASCII text known as _cards_.
Standard FITS header key names are limited to eight characters. If header keys
are associated with text values, the values are padded to at least eight
characters for compliance with the FITS specification.

To avoid conflicts with non-BIAS header keys, giving BIAS-specific keys a
prefix such as "BS\_" is encouraged.

Presence of _BIASDATA_ extension may be made more obvious by using an header
key such as:

`BS_EXTEN= 'BIASDATA'`

#### BIAS Primary Extension Header Key Specification

| Key                  | Optionality         | Notes                                                                                            |
| :------------------- | :------------------ | :----------------------------------------------------------------------------------------------- |
| `BS_BIAS`            | Mandatory           | bool (T). Marks a FITS file as a BIAS program.                                                   |
| `BS_DESC`            | Mandatory           | str. Short description of the program.                                                           |
| `BS_EPDIR`<br>&nbsp; | Mandatory<br>&nbsp; | str. Initial EP direction ("RIGHT", "LEFT", "UP", "DOWN").<br>&nbsp;&nbsp;&nbsp;Default "RIGHT". |
| `BS_EXTEN`           | Optional            | str. Set to `BIASDATA` by BIAS's FITS constructors.                                              |
| `BS_NAME`            | Mandatory           | str. Human-readable program name.                                                                |
| `BS_VERSN`           | Mandatory           | int. BIAS language version. E.g., 1.0.                                                           |

### Program Data as FITS Data Units: BIASDATA

The structure or volume of some program data may be difficult to include as
key-value pairs in FITS header files. For such cases, the data may be included
in an extension _BIASDATA_ of type `BINTABLE`.

N.B. FITS utilities such as _fv_ provide a GUI for browsing non-pixel data in
FITS extensions.

_BIASDATA_ contains three conceptual sections, each represented as
`BINTABLE` columns:

- Scalar constants.
- Arrays.
- Tables.

#### Constants Section

Constants are stored as rows in a simple table:

| Column     | Type            | Notes                                                  |
| :--------- | :-------------- | :----------------------------------------------------- |
| `CONST_ID` | 16-bit integer. | The constant's ID (matches an operand intensity band). |
| `VALUE`    | 64-bit float.   | The constant's numeric value.                          |

Example rows:

| CONST_ID | VALUE     |
| :------- | :-------- |
| 0        | 0.001     |
| 1        | 1.0       |
| 2        | 6.674E-11 |

This allows BIAS to reference constants via `LOADCONST`, `CONSTADD`, etc.

Data in the constants section are loaded on program initialisation.

#### Arrays Section

Arrays are stored in a variable-length binary column. Each array is one row in
the table.

| Column   | Type                                 | Notes                                               |
| :------- | :----------------------------------- | :-------------------------------------------------- |
| `ARR_ID` | 16-bit integer.                      | The array's ID (matches an operand intensity band). |
| `DATA`   | 64-bit float array, variable-length. | The array's numeric value(s).                       |

Example rows:

| ARR_ID | DATA            |
| :----- | :-------------- |
| 0      | [1.0, 2.0, 3.0] |
| 1      | [0.5, 0.5, 0.5] |
| 2      | [10.0]          |

This supports arbitrary-dimension vectors, matrices (flattened), or any list of
scalars.

Data in the arrays section are loaded on program initialisation.

#### Tables Section

Tables are stored as structured rows, each row representing a record.

| Column      | Type                                 | Notes                              |
| :---------- | :----------------------------------- | :--------------------------------- |
| `TABLE_ID`  | 16-bit integer.                      | A table ID.                        |
| `ROW_INDEX` | 32-bit integer.                      | A row index.                       |
| `COL_DATA`  | 64-bit float array, variable-length. | All column data for one table row. |

Example rows:

| TABLE_ID | ROW_INDEX | DATA               |
| :------- | :-------- | :----------------- |
| 0        | 0         | [0.2, 6.0, 2001.0] |
| 0        | 1         | [0.3, 2010.0]      |
| 1        | 0         | [117.0]            |

Each row stores all of its columns in a single variable-length array. The array
lengths may be different within and between tables. This allows arbitrary table
schemas.

Data in the tables section are manipulated on-demand via the `ROWLOAD` and
`ROWSTORE` operations.

## Program Logic as FITS Data Units

BIAS program logic is encoded in a two-dimensional data array, in a FITS
primary extension data unit. 16-bit (0&ndash;65535) pixel intensities are
assumed.

BIAS operations and operands are represented by pixel regions of mean pixel
intensity. Control flow is determined by a combination of:

- control flow operations,
- image edges,
- region transitions,
- stepping direction.

### Hub and Spoke Instruction Topology

Each instruction comprises a main, hub region specifying an operation code
(opcode), with smaller, associated spoke regions specifying operands. E.g., a
hub region specifying an ADD operation, with two associated spoke operand
regions specifying the values 1 and 1.

### Opcode Rules

Opcode regions must:

- Not touch other regions.

Adjacent region pixels belonging to different regions should not be placed so
that they become 4-connected. Such pixels will be merged into a single region
during flood-fill detection and interpreted as one region.

### Operand Rules

Operand regions must:

- Be associated with an opcode via stride-2 4-connectivity. I.e. an operand
  should be placed two pixels away from an opcode, horizontally or vertically.
- Not touch other regions.

### Operand Angular Order Encoding

Operand order is specified by the clockwise angular displacement of their
centroid from the positive Cartesian x-axis. The x-axis is defined with respect
to an opcode's centroid.

The first operand is located at the smallest angle, the next operand at the
next smallest angle and so forth.

---

<figure>
  <picture>
    <source media="(prefers-color-scheme: dark)"
     srcset="../assets/bias-opcodes-operands-dm.svg">
    <img src="../assets/bias-opcodes-operands-lm.svg" alt="Diagram of a BIAS
     program instruction showing how opcode and operands are encoded and
     ordered." width="559">
  </picture>
  <br>
  <figcaption>Figure 3. Opcodes appear as central pixel regions surrounded by
  satellite operand regions. Operands are ordered by clockwise angular
  displacement measured from the positive x-axis of a Cartesian plane centred
  on the opcode centroid.</figcaption>
</figure>

---
