/*
 * File: bs-regions.ts
 * Description: This script supports BIAS regions management.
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

/* A note on rounding...
 * Python uses banker's rounding. TypeScript always rounds away from zero.
 * Some minor differences between the Python and Typescript implementations
 * may therefore arise for instances of region mean pixel intensities of x.5.
 */

import type { Region } from "./bs-types";

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

function buildRegionConnections(
  regions: Map<number, Region>,
  assigned: number[][],
): void {
  // Populate stride-2 4-connectivity information.

  // Two regions are considered connected if any pixel in region A and any
  // pixel in region B are related via stride-2 4-connectivity.

  const height = assigned.length;
  const width = assigned[0].length;

  for (const region of regions.values()) {
    for (const [px, py] of region.pixels) {
      for (const [nx, ny] of [
        [px + 2, py],
        [px - 2, py],
        [px, py + 2],
        [px, py - 2],
      ]) {
        // Ensure the connected pixel is still within the image bounds.
        if (nx >= 0 && nx < width && ny >= 0 && ny < height) {
          const otherId = assigned[ny][nx];

          if (otherId !== -1 && otherId !== region.id) {
            region.connected.add(otherId);
          }
        }
      }
    }
  }
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

function computeRegionMetadata(image: number[][], region: Region): void {
  // Populate centroid, intensity and kind metadata.

  // Compute metadata: region mean pixel intensity, as an integer.

  const pixels = [...region.pixels];

  const intensities = pixels.map(([px, py]) => image[py][px]);

  region.meanIntensity = Math.round(
    intensities.reduce((a, b) => a + b, 0) / intensities.length,
  );

  // Compute metadata: region centroid, rounded to the nearest pixel.
  const xs = pixels.map(([px]) => px);
  const ys = pixels.map(([, py]) => py);

  region.centroid = [
    Math.round(xs.reduce((a, b) => a + b, 0) / xs.length),
    Math.round(ys.reduce((a, b) => a + b, 0) / ys.length),
  ];

  // Classify region.
  region.kind = region.meanIntensity <= 4095 ? "opcode" : "operand";
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

function floodFillRegion(
  image: number[][],
  assigned: number[][],
  start: [number, number],
  regionId: number,
  backgroundThreshold: number,
): Region {
  // Discover a single region using flood-fill.

  const height = image.length;
  const width = image[0].length;

  const region: Region = {
    id: regionId,
    connected: new Set<number>(),
    centroid: [0, 0],
    entry: false,
    kind: null,
    meanIntensity: 0,
    pixels: new Set<[number, number]>(),
  };

  const stack: Array<[number, number]> = [start];

  while (stack.length > 0) {
    const [px, py] = stack.pop()!;

    if (assigned[py][px] !== -1) {
      // -1 means it's unassigned, so this pixel *is* assigned.
      continue;
    }

    assigned[py][px] = region.id;
    region.pixels.add([px, py]);

    // Use flood-fill to collect all pixels belonging to the region.
    //
    // 4-connected neighbours flood-fill (up, down, left, right).
    // Do not use diagonal connectivity.
    for (const [nx, ny] of [
      [px + 1, py],
      [px - 1, py],
      [px, py + 1],
      [px, py - 1],
    ]) {
      // Ensure the proposed neighbour is still within the image bounds.
      if (nx >= 0 && nx < width && ny >= 0 && ny < height) {
        // Find non-background, unassigned pixels.
        const notBackground = image[ny][nx] < backgroundThreshold;

        if (notBackground && assigned[ny][nx] === -1) {
          stack.push([nx, ny]);
        }
      }
    }
  }

  return region;
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

function discoverRegions(
  image: number[][],
  assigned: number[][],
  backgroundThreshold: number,
): Map<number, Region> {
  // Discover all image regions.

  // Scan the FITS image, top-to-bottom, left-to-right.
  //
  // Caveat: top-left is at x=0, y=height.
  //         Be careful with range(start, stop, step)
  // Caveat: FITS enumerates pixel grids from 0,0.
  //         SAOImageDS9 enumerates pixel grids from 1,1.

  const height = image.length;
  const width = image[0].length;

  const regions = new Map<number, Region>();
  let nextRegionId = 0;

  // Region discovery.
  for (let y = height - 1; y >= 0; y -= 1) {
    for (let x = 0; x < width; x += 1) {
      // Ensure the pixel isn't a background pixel.
      if (image[y][x] >= backgroundThreshold) {
        continue;
      }

      // Ensure the pixel hasn't been assigned to any region.
      if (assigned[y][x] !== -1) {
        continue;
      }

      // Create a new region. Assign region IDs in discovery order.
      const region = floodFillRegion(
        image,
        assigned,
        [x, y],
        nextRegionId,
        backgroundThreshold,
      );

      // Determine region metadata, including whether the region is an opcode
      // or operand.
      computeRegionMetadata(image, region);

      regions.set(region.id, region);

      nextRegionId += 1;
    }
  }

  return regions;
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

function selectEntryPoint(
  coords: Array<[number, number]>,
  imageHeight: number,
): [number, number] {
  // Return the coordinate with the minimum Euclidean distance from the image's
  // top-left corner; (0, image_height - 1).
  // N.B. FITS image grids count from 0.

  // Ties are broken by choosing the coordinate with the smallest clockwise
  // angular displacement from the positive x-axis.

  const originY = imageHeight - 1;

  const key = (coord: [number, number]): [number, number] => {
    const [x, y] = coord;

    const dx = x;
    const dy = y - originY;

    // Squared distance is enough for comparison, square root is unnecessary.
    const dist2 = dx * dx + dy * dy;

    // Anticlockwise angle from +x axis in [0, 2π).
    const ccwAngle =
      ((Math.atan2(dy, dx) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);

    // Convert to clockwise angle in [0, 2π).
    const cwAngle = ((-ccwAngle % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);

    return [dist2, cwAngle];
  };

  let best = coords[0];
  let bestKey = key(best);

  for (const coord of coords.slice(1)) {
    const candidateKey = key(coord);

    const better =
      candidateKey[0] < bestKey[0] ||
      (candidateKey[0] === bestKey[0] && candidateKey[1] < bestKey[1]);

    if (better) {
      best = coord;
      bestKey = candidateKey;
    }
  }

  return best;
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

function markEntryRegion(
  regions: Map<number, Region>,
  imageHeight: number,
): void {
  // Identify the entry opcode region.

  const centroids: Array<[number, number]> = [];

  for (const region of regions.values()) {
    if (region.kind === "opcode") {
      centroids.push(region.centroid);
    }
  }

  if (centroids.length === 0) {
    throw new Error("No opcode regions detected.");
  }

  const entryCentroid = selectEntryPoint(centroids, imageHeight);

  for (const region of regions.values()) {
    if (
      region.kind === "opcode" &&
      region.centroid[0] === entryCentroid[0] &&
      region.centroid[1] === entryCentroid[1]
    ) {
      region.entry = true;
      break;
    }
  }
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------

export function detectRegions(image: number[][]): {
  regions: Map<number, Region>;
  assigned: number[][];
} {
  // Scan a BIAS FITS file and identify regions.

  // Initialisations.
  const backgroundThreshold = 24576; // Background region is intensities >= 24576.
  const assigned = image.map((row) => row.map(() => -1)); // -1 denotes unassigned pixels.

  // Search the FITS file for regions.
  // Store details of any discovered regions in a data structure.
  const regions = discoverRegions(image, assigned, backgroundThreshold);

  buildRegionConnections(regions, assigned);
  markEntryRegion(regions, image.length);

  return {
    regions,
    assigned,
  };
}

// -----------------------------------------------------------------------------
// -----------------------------------------------------------------------------
