"""
File: bs_opcode_classifier.py
Description: This script maps opcode intensity to an opcode enum.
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

import bisect

# Opcode classification.

# Upper boundaries of opcode bands.
OPCODE_UPPER_BOUNDARIES = [
    42,  # ADD (0 to 41).
    84,  # SUB (42 to 83).
    126,  # MUL (84 to 125).
    168,  # DIV (126 to 167).
    210,  # NEG (168 to 209).
    252,  # ABS (210 to 251).
    294,  # POW (252 to 293).
    336,  # SQRT (294 to 335).
    378,  # EXP (336 to 377).
    420,  # LOG (378 to 419).
    462,  # MIN (420 to 461).
    504,  # MAX (462 to 503).
    512,  # Unallocated (504 to 511).
    640,  # ARRLOAD (512 to 639).
    768,  # ARRSTORE (640 to 767).
    832,  # ARRLEN (768 to 831).
    896,  # ARRNEW (832 to 895).
    960,  # ARRAPPEND (896 to 959).
    1024,  # ARRSLICE (960 to 1023).
    1075,  # ARRADD (1024 to 1074).
    1126,  # ARRSUB (1075 to 1125).
    1177,  # ARRMULS (1126 to 1176).
    1228,  # ARRDOT (1177 to 1227).
    1279,  # ARRNORM (1228 to 1278).
    1280,  # Unallocated (1279).
    1366,  # JUMP (1280 to 1365).
    1451,  # CJUMP (1366 to 1450).
    1536,  # HALT (1451 to 1535).
    1621,  # PUSH (1536 to 1620).
    1706,  # POP (1621 to 1705).
    1791,  # PEEK (1706 to 1790).
    1792,  # Unallocated (1791).
    1856,  # CMPEQ (1792 to 1855).
    1920,  # CMPGT (1856 to 1919).
    1984,  # CMPLT (1920 to 1983).
    2048,  # CMPNE (1984 to 2047).
    2133,  # LOADCONST (2048 to 2132).
    2218,  # CONSTADD (2133 to 2217).
    2303,  # CONSTSUB (2218 to 2302).
    2304,  # Unallocated (2303).
    2368,  # ROWLOAD (2304 to 2367).
    2432,  # ROWSTORE (2368 to 2431).
    2560,  # Unallocated (2432 to 2559).
    2688,  # OUTPUT (2560 to 2687).
    2816,  # Unallocated (2688 to 2815).
    2944,  # TRACE (2816 to 2943).
    3072,  # BREAKPOINT (2944 to 3071).
    4096,  # Unallocated (3072 to 4095).
]

# Opcode types.
OPCODES = [
    "ADD",  # ADD (0 to 41).
    "SUB",  # SUB (42 to 83).
    "MUL",  # MUL (84 to 125).
    "DIV",  # DIV (126 to 167).
    "NEG",  # NEG (168 to 209).
    "ABS",  # ABS (210 to 251).
    "POW",  # POW (252 to 293).
    "SQRT",  # SQRT (294 to 335).
    "EXP",  # EXP (336 to 377).
    "LOG",  # LOG (378 to 419).
    "MIN",  # MIN (420 to 461).
    "MAX",  # MAX (462 to 503).
    "Unallocated",  # Unallocated (504 to 511).
    "ARRLOAD",  # ARRLOAD (512 to 639).
    "ARRSTORE",  # ARRSTORE (640 to 767).
    "ARRLEN",  # ARRLEN (768 to 831).
    "ARRNEW",  # ARRNEW (832 to 895).
    "ARRAPPEND",  # ARRAPPEND (896 to 959).
    "ARRSLICE",  # ARRSLICE (960 to 1023).
    "ARRADD",  # ARRADD (1024 to 1074).
    "ARRSUB",  # ARRSUB (1075 to 1125).
    "ARRMULS",  # ARRMULS (1126 to 1176).
    "ARRDOT",  # ARRDOT (1177 to 1227).
    "ARRNORM",  # ARRNORM (1228 to 1278).
    "Unallocated",  # Unallocated (1279).
    "JUMP",  # JUMP (1280 to 1365).
    "CJUMP",  # CJUMP (1366 to 1450).
    "HALT",  # HALT (1451 to 1535).
    "PUSH",  # PUSH (1536 to 1620).
    "POP",  # POP (1621 to 1705).
    "PEEK",  # PEEK (1706 to 1790).
    "Unallocated",  # Unallocated (1791).
    "CMPEQ",  # CMPEQ (1792 to 1855).
    "CMPGT",  # CMPGT (1856 to 1919).
    "CMPLT",  # CMPLT (1920 to 1983).
    "CMPNE",  # CMPNE (1984 to 2047).
    "LOADCONST",  # LOADCONST (2048 to 2132).
    "CONSTADD",  # CONSTADD (2133 to 2217).
    "CONSTSUB",  # CONSTSUB (2218 to 2302).
    "Unallocated",  # Unallocated (2303).
    "ROWLOAD",  # ROWLOAD (2304 to 2367).
    "ROWSTORE",  # ROWSTORE (2368 to 2431).
    "Unallocated",  # Unallocated (2432 to 2559).
    "OUTPUT",  # OUTPUT (2560 to 2687).
    "Unallocated",  # Unallocated (2688 to 2815).
    "TRACE",  # TRACE (2816 to 2943).
    "BREAKPOINT",  # BREAKPOINT (2944 to 3071).
    "Unallocated",  # Unallocated (3072 to 4095).
]


def classify_opcode(mean_intensity):
    """
    Return (opcode_type, value).
    """
    # Reject intensities below the minimum opcode range.
    if mean_intensity < 0:
        raise ValueError(f"Invalid opcode intensity: {mean_intensity}")

    idx = bisect.bisect_right(OPCODE_UPPER_BOUNDARIES, mean_intensity)
    result = OPCODES[idx]

    # Reject unallocated intensities.
    if result == "Unallocated":
        raise ValueError(f"Invalid opcode intensity: {mean_intensity}")

    return result
