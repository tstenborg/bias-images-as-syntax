# BIAS (Bias Images As Syntax): Execution Model

A BIAS program has three high-level initialisation steps.

- Load a BIAS FITS file.
- Load sidecar data and metadata into floating-point registers and arrays.
- Inspect pixels of the primary extension to identify a program entry region.

BIAS then maintains an execution pointer, which traverses a FITS image, parsing
instructions from pixel regions as it goes.

## Table of Contents

- [Program Initialisation](#program-initialisation)
- [Regions](#regions)
  - [Region Discovery Rules](#region-discovery-rules)
  - [Flood-fill Rules](#flood-fill-rules)
  - [Region Classification](#region-classification)
  - [Region Centroid Rule](#region-centroid-rule)
  - [Region Connection Rules](#region-connection-rules)
  - [Region Ordering Rules](#region-ordering-rules)
  - [Entry Region Rules](#entry-region-rules)
  - [Region Validity Rules](#region-validity-rules)
- [Execution Pointer](#execution-pointer)
  - [Execution Pointer State](#execution-pointer-state)
  - [Initial Execution Pointer State](#initial-execution-pointer-state)
  - [Intraregion Movement](#intraregion-movement)
  - [Interregion Movement](#interregion-movement)
  - [Execution Pointer Control](#execution-pointer-control)
- [Instructions Execution](#instructions-execution)

## Program Initialisation

On program commencement, BIAS performs the following steps.

- Open a BIAS FITS file.

- Load sidecar data and metadata into floating-point registers and arrays.
  - Parse BIAS header keys.
  - Load BIASDATA extension (constants, arrays and tables).

- Inspect pixels of the primary extension.
  - Scan the bias frame image.
  - Use a flood‑fill algorithm to find regions.
  - Compute each region's centroid.
  - Compute each region's mean pixel intensity.
  - Classify regions using opcode and operand pixel intensity mappings.
  - Build a region graph.
    - For each opcode region, find connected operand regions (via 2-stride 4-connectivity).
    - Verify no operands touch each other.
    - Sort operands by angle.
    - Compute the angle of each operand centroid relative to the opcode centroid.
    - Sort the operand regions by angle, clockwise from the positive x-axis.
  - Build instruction objects, each with properties specifying:
    - region ID
    - region centroid (x, y)
    - opcode
    - zero or more sorted operands
  - Identify a program entry region.
  - Initialise the execution pointer state.

## Regions

### Region Discovery Rules

The interpreter scans the BIAS frame pixel grids top-to-bottom, left-to-right.
When the scan encounters a pixel that:

- Has not yet been assigned to any region, and
- is not background intensity,

the interpreter starts a new region.

Regions are assigned integer IDs in the order regions they're discovered in (0,
1, 2, ...).

### Flood-fill Rules

To discover the full region:

- Use 4-connected flood-fill (up, down, left, right).
- Do not use diagonal connectivity.

This ensures operand isolation is respected and region boundaries are crisp.
Flood-fill collects all pixels belonging to the region.

### Region Classification

After flood-fill:

- Compute the region's mean intensity.
- Classify the region by intensity band.

### Region Centroid Rule

For each region, its centroid is computed, rounded to the nearest pixel.
Centroids are used for:

- Operand ordering.
- Execution pointer entry points.
- `JUMP` / `CJUMP` targets.

### Region Connection Rules

For valid BIAS programs:

- Regions must not touch any other region via 4-connectivity (i.e. they may
  share a corner but not an edge).

Two regions (A, B) are considered connected if any pixel in region A and any
pixel in region B are related via stride-2 4-connectivity.

### Region Ordering Rules

After all regions are discovered:

- Region IDs remain in discovery order.
- No reordering is allowed.
- Region IDs are stable and final.

This ensures:

- `JUMP` / `CJUMP` targets refer to stable region IDs.
- Debugging overlays match region IDs.

### Entry Region Rules

The entry region is determined as follows:

- Identify the opcode region with the minimum Euclidean distance from the
  top-left of the BIAS image.

- If multiple opcode regions are tied after Euclidean distance comparison,
  compute their angular displacement relative to the positive x-axis, using the
  top-left image corner as the origin.

- The region with the smallest angular displacement is the entry region.

### Region Validity Rules

A region is invalid if:

- It contains pixels from multiple intensity bands (should never happen in a well-formed program).
- It is an operand connected to more than one opcode region.
- It is an operand touching another operand region (violates operand isolation).
- It has zero pixels (impossible but checked for safety).

Invalid regions cause the interpreter to halt with an error.

#### Example Region ID Assignment

Imagine a small BIAS program:

```text
Row 0:  .  .  A  A  .  B  B
Row 1:  .  .  A  A  .  B  B
Row 2:  C  C  .  .  D  D  .
Row 3:  C  C  .  .  D  D  .
```

The scan order will be:

- First region discovered: A → region_id = 0.
- Next region discovered: B → region_id = 1.
- Next region discovered: C → region_id = 2.
- Next region discovered: D → region_id = 3.

## Execution Pointer

### Execution Pointer State

The execution pointer maintains a four-property state:

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Position:** A pixel coordinate (x, y).

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Direction:** One of four directions;
RIGHT, LEFT, UP, DOWN.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Current region:** The opcode region it's
inside (or null if not in a region).

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Halted state:** Indicates whether program
execution has terminated.

### Initial Execution Pointer State

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Position:** Centroid of the entry region,
rounded to the nearest pixel.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Direction:** Specified by the `BS_EPDIR`
key's value in the primary HDU. Default: RIGHT (+x).

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Current region:** Entry opcode region.

&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;&nbsp;**Halted state:** False.

### Intraregion Movement

While the execution pointer is in an opcode region, it increments its position
by one pixel, along its current direction of travel.

If the next pixel is still part of the same opcode region:

- The pointer moves into that pixel.
- No new instruction is executed yet.

Otherwise, if the next pixel is outside the current opcode region:

- The pointer attempts a region transition.

### Interregion Movement

When the execution pointer leaves an opcode region, the next pixel in the
direction of travel is evaluated.

If the pixel belongs to another region:

- The execution pointer's current region is updated.

If the pixel belongs to an operand region:

- The pointer skips over it in its current direction of travel. Operands are
  non-executable metadata.

If the pixel belongs to another opcode region:

- The pointer executes the region's instructions.
- The pointer then continues stepping in its current direction of travel.

If the pixel belongs to background pixels:

- The pointer skips over it in its current direction of travel.

If the pointer reaches the edge of the BIAS image:

- Execution halts.

### Execution Pointer Control

The `JUMP` and `CJUMP` operations can change the execution pointer's current
region, and update its position to the centroid of the new region.

The `HALT` operation ends program execution.

## Instructions Execution

BIAS performs the following steps during a program's execution phase:

- Execute the entry region's operation.

- While not halted:
  - Move the execution pointer pixel by pixel in its current direction.
  - When entering a new opcode region, execute its associated instruction.

Program runtime state is manifest via a set of scalar registers, constants,
arrays, tables and the stack.
