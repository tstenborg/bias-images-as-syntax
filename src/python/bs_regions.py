"""
File: bs_regions.py
Description: This script supports BIAS regions management.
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
from collections.abc import Iterable
from dataclasses import dataclass, field

import numpy as np

# The goal in this script is to build a "region graph".
#    a) set of regions and their metadata, and.
#    b) an adjacency map.


@dataclass
class Region:
    """Metadata describing a BIAS region."""

    # N.B. Fields without defaults must appear before this with defaults.
    id: int

    # Set of integer region_ids.
    connected: set[int] = field(default_factory=set)

    # Integer coordinate tuple.
    centroid: tuple[int, int] = (0, 0)

    # A Boolean flag holding entry region status.
    entry: bool = False

    # "kind" is intended to hold "opcode" or "operand".
    kind: str | None = None

    # Mean pixel intensity.
    mean_intensity: int = 0

    # A set of coordinate tuples, e.g.,  {(0, 0), (0, 1), (1, 0)}.
    pixels: set[tuple[int, int]] = field(default_factory=set)


###############################################################################
###############################################################################


def _build_region_connections(
    regions: dict[int, Region],
    assigned: np.ndarray,
) -> None:
    """
    Populate stride-2 4-connectivity information.

    Two regions are considered connected if any pixel in region A and any
    pixel in region B are related via stride-2 4-connectivity.
    """

    height, width = assigned.shape

    for reg in regions.values():
        for px, py in reg.pixels:
            for nx, ny in (
                (px + 2, py),
                (px - 2, py),
                (px, py + 2),
                (px, py - 2),
            ):
                # Ensure the connected pixel is still within the image bounds.
                if 0 <= nx < width and 0 <= ny < height:
                    other_id = assigned[ny, nx]

                    if other_id not in (-1, reg.id):
                        reg.connected.add(other_id)


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _compute_region_metadata(
    image: np.ndarray,
    region: Region,
) -> None:
    """Populate centroid, intensity and kind metadata."""

    # Compute metadata: region mean pixel intensity, as an integer.
    intensities = [image[py, px] for (px, py) in region.pixels]
    region.mean_intensity = round(np.mean(intensities))

    # Compute metadata: region centroid, rounded to the nearest pixel.
    xs = [px for (px, _) in region.pixels]
    ys = [py for (_, py) in region.pixels]
    region.centroid = (int(np.round(np.mean(xs))), int(np.round(np.mean(ys))))

    # Classify region.
    region.kind = "opcode" if 0 <= region.mean_intensity <= 4095 else "operand"


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _flood_fill_region(
    image: np.ndarray,
    assigned: np.ndarray,
    start: tuple[int, int],
    region_id: int,
    background_threshold: int,
) -> Region:
    """Discover a single region using flood-fill."""

    height, width = image.shape

    reg = Region(region_id)
    stack = [start]

    while stack:
        px, py = stack.pop()

        if assigned[py, px] != -1:
            # -1 means it's unassigned, so this pixel *is* assigned.
            continue

        assigned[py, px] = reg.id
        reg.pixels.add((px, py))

        # Use flood-fill to collect all pixels belonging to the region.
        #
        # 4-connected neighbours flood-fill (up, down, left, right).
        # Do not use diagonal connectivity.
        for nx, ny in (
            (px + 1, py),
            (px - 1, py),
            (px, py + 1),
            (px, py - 1),
        ):
            # Ensure the proposed neighbour is still within the image bounds.
            if 0 <= nx < width and 0 <= ny < height:
                # Find non-background, unassigned pixels.
                not_background = image[ny, nx] < background_threshold
                if not_background and assigned[ny, nx] == -1:
                    stack.append((nx, ny))

    return reg


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _discover_regions(
    image: np.ndarray,
    assigned: np.ndarray,
    background_threshold: int,
) -> dict[int, Region]:
    """Discover all image regions."""

    # Scan the FITS image, top-to-bottom, left-to-right.
    #
    # Caveat: top-left is at x=0, y=height.
    #         Be careful with range(start, stop, step)
    # Caveat: FITS enumerates pixel grids from 0,0.
    #         SAOImageDS9 enumerates pixel grids from 1,1.

    height, width = image.shape

    regions: dict[int, Region] = {}
    next_region_id = 0

    # Region discovery.
    for y in range(height - 1, -1, -1):
        for x in range(width):
            # Ensure the pixel isn't a background pixel.
            if image[y, x] >= background_threshold:
                continue

            # Ensure the pixel hasn't been assigned to any region.
            if assigned[y, x] != -1:
                continue

            # Create a new region. Assign region IDs in discovery order.
            reg = _flood_fill_region(
                image=image,
                assigned=assigned,
                start=(x, y),
                region_id=next_region_id,
                background_threshold=background_threshold,
            )

            # Determine region metadata, including whether the region is an
            # opcode or operand.
            _compute_region_metadata(image, reg)

            regions[reg.id] = reg
            next_region_id += 1

    return regions


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _select_entry_point(
    coords: Iterable[tuple[int, int]],
    image_height: int,
) -> tuple[int, int]:
    """
    Return the coordinate with the minimum Euclidean distance from the image's
    top-left corner; (0, image_height - 1).
    N.B. FITS image grids count from 0.

    Ties are broken by choosing the coordinate with the smallest clockwise
    angular displacement from the positive x-axis.
    """

    # origin_x = 0
    origin_y = image_height - 1

    def key(coord: tuple[int, int]) -> tuple[int, float]:
        x, y = coord

        dx = x
        dy = y - origin_y

        # Squared distance is enough for comparison, square root is unnecessary.
        dist2 = dx * dx + dy * dy

        # Anticlockwise angle from +x axis in [0, 2π).
        # N.B. math.tau is 2π.
        ccw_angle = math.atan2(dy, dx) % math.tau

        # Convert to clockwise angle in [0, 2π).
        cw_angle = (-ccw_angle) % math.tau

        return dist2, cw_angle

    return min(coords, key=key)


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def _mark_entry_region(
    regions: dict[int, Region],
    image_height: int,
) -> None:
    """Identify the entry opcode region."""

    centroids = [reg.centroid for reg in regions.values() if reg.kind == "opcode"]

    if not centroids:
        raise ValueError("No opcode regions detected.")

    entry_centroid = _select_entry_point(centroids, image_height)

    for reg in regions.values():
        if reg.kind == "opcode" and reg.centroid == entry_centroid:
            reg.entry = True
            break


###############################################################################
###############################################################################

###############################################################################
###############################################################################


def detect_regions(image: np.ndarray) -> tuple[dict[int, Region], np.ndarray]:
    """
    Scan a BIAS FITS file and identify regions.
    """
    # Initialisations.
    background_threshold = 24576  # Background region is intensities >= 24576.
    assigned = -np.ones_like(image, dtype=int)  # -1 denotes unassigned pixels.

    # Search the FITS file for regions.
    # Store details of any discovered regions in a dictionary.
    regions = _discover_regions(
        image=image,
        assigned=assigned,
        background_threshold=background_threshold,
    )

    _build_region_connections(regions=regions, assigned=assigned)
    _mark_entry_region(regions=regions, image_height=image.shape[0])

    return regions, assigned


###############################################################################
###############################################################################
