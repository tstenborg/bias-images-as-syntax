"""
File: bs_operand_classifier.py
Description: This script maps pixel intensity to operand type and value.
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

# Operand classification.

# Upper boundaries of operand bands.
OPERAND_UPPER_BOUNDARIES = [
    4196,  # R0 scalar register (4096 to 4195).
    4296,  # R1 scalar register (4196 to 4295).
    4396,  # R2 scalar register (4296 to 4395).
    4496,  # R3 scalar register (4396 to 4495).
    4596,  # R4 scalar register (4496 to 4595).
    4696,  # R5 scalar register (4596 to 4695).
    4796,  # R6 scalar register (4696 to 4795).
    4896,  # R7 scalar register (4796 to 4895).
    4996,  # R8 scalar register (4896 to 4995).
    5096,  # R9 scalar register (4996 to 5095).
    8192,  # Reserved for future expansion (5096 to 8191).
    8292,  # ARR0 array (8192 to 8291).
    8392,  # ARR1 array (8292 to 8391).
    8492,  # ARR2 array (8392 to 8491).
    8592,  # ARR3 array (8492 to 8591).
    8692,  # ARR4 array (8592 to 8691).
    8792,  # ARR5 array (8692 to 8791).
    8892,  # ARR6 array (8792 to 8891).
    8992,  # ARR7 array (8892 to 8991).
    9092,  # ARR8 array (8992 to 9091).
    9192,  # ARR9 array (9092 to 9191).
    12288,  # Reserved for future expansion (9192 to 12287).
    12348,  # Array index 0 (12288 to 12347).
    12408,  # Array index 1 (12348 to 12407).
    12468,  # Array index 2 (12408 to 12467).
    12528,  # Array index 3 (12468 to 12527).
    12588,  # Array index 4 (12528 to 12587).
    12648,  # Array index 5 (12588 to 12647).
    12708,  # Array index 6 (12648 to 12707).
    12768,  # Array index 7 (12708 to 12767).
    12828,  # Array index 8 (12768 to 12827).
    12888,  # Array index 9 (12828 to 12887).
    12948,  # Array index 10 (12888 to 12947).
    13008,  # Array index 11 (12948 to 13007).
    13068,  # Array index 12 (13008 to 13067).
    13128,  # Array index 13 (13068 to 13127).
    13188,  # Array index 14 (13128 to 13187).
    13248,  # Array index 15 (13188 to 13247).
    13308,  # Array index 16 (13248 to 13307).
    13368,  # Array index 17 (13308 to 13367).
    13428,  # Array index 18 (13368 to 13427).
    13488,  # Array index 19 (13428 to 13487).
    13548,  # Array index 20 (13488 to 13547).
    13608,  # Array index 21 (13548 to 13607).
    13668,  # Array index 22 (13608 to 13667).
    13728,  # Array index 23 (13668 to 13727).
    13788,  # Array index 24 (13728 to 13787).
    13848,  # Array index 25 (13788 to 13847).
    13908,  # Array index 26 (13848 to 13907).
    13968,  # Array index 27 (13908 to 13967).
    14028,  # Array index 28 (13968 to 14027).
    14088,  # Array index 29 (14028 to 14087).
    14148,  # Array index 30 (14088 to 14147).
    14208,  # Array index 31 (14148 to 14207).
    14268,  # Array index 32 (14208 to 14267).
    14328,  # Array index 33 (14268 to 14327).
    14388,  # Array index 34 (14328 to 14387).
    14448,  # Array index 35 (14388 to 14447).
    14508,  # Array index 36 (14448 to 14507).
    14568,  # Array index 37 (14508 to 14567).
    14628,  # Array index 38 (14568 to 14627).
    14688,  # Array index 39 (14628 to 14687).
    14748,  # Array index 40 (14688 to 14747).
    14808,  # Array index 41 (14748 to 14807).
    14868,  # Array index 42 (14808 to 14867).
    14928,  # Array index 43 (14868 to 14927).
    14988,  # Array index 44 (14928 to 14987).
    15048,  # Array index 45 (14988 to 15047).
    15108,  # Array index 46 (15048 to 15107).
    15168,  # Array index 47 (15108 to 15167).
    15228,  # Array index 48 (15168 to 15227).
    15288,  # Array index 49 (15228 to 15287).
    15348,  # Array index 50 (15288 to 15347).
    15408,  # Array index 51 (15348 to 15407).
    15468,  # Array index 52 (15408 to 15467).
    15528,  # Array index 53 (15468 to 15527).
    15588,  # Array index 54 (15528 to 15587).
    15648,  # Array index 55 (15588 to 15647).
    15708,  # Array index 56 (15648 to 15707).
    15768,  # Array index 57 (15708 to 15767).
    15828,  # Array index 58 (15768 to 15827).
    15888,  # Array index 59 (15828 to 15887).
    15948,  # Array index 60 (15888 to 15947).
    16008,  # Array index 61 (15948 to 16007).
    16068,  # Array index 62 (16008 to 16067).
    16128,  # Array index 63 (16068 to 16127).
    16188,  # Array index 64 (16128 to 16187).
    16248,  # Array index 65 (16188 to 16247).
    16308,  # Array index 66 (16248 to 16307).
    16368,  # Array index 67 (16308 to 16367).
    16384,  # Unallocated (16368 to 16383).
    16484,  # CONST 0 (16384 to 16483).
    16584,  # CONST 1 (16484 to 16583).
    16684,  # CONST 2 (16584 to 16683).
    16784,  # CONST 3 (16684 to 16783).
    16884,  # CONST 4 (16784 to 16883).
    16984,  # CONST 5 (16884 to 16983).
    17084,  # CONST 6 (16984 to 17083).
    17184,  # CONST 7 (17084 to 17183).
    17284,  # CONST 8 (17184 to 17283).
    17384,  # CONST 9 (17284 to 17383).
    17484,  # CONST 10 (17384 to 17483).
    17584,  # CONST 11 (17484 to 17583).
    17684,  # CONST 12 (17584 to 17683).
    17784,  # CONST 13 (17684 to 17783).
    17884,  # CONST 14 (17784 to 17883).
    17984,  # CONST 15 (17884 to 17983).
    18084,  # CONST 16 (17984 to 18083).
    18184,  # CONST 17 (18084 to 18183).
    18284,  # CONST 18 (18184 to 18283).
    18384,  # CONST 19 (18284 to 18383).
    18484,  # CONST 20 (18384 to 18483).
    18584,  # CONST 21 (18484 to 18583).
    18684,  # CONST 22 (18584 to 18683).
    18784,  # CONST 23 (18684 to 18783).
    18884,  # CONST 24 (18784 to 18883).
    18984,  # CONST 25 (18884 to 18983).
    19084,  # CONST 26 (18984 to 19083).
    19184,  # CONST 27 (19084 to 19183).
    19284,  # CONST 28 (19184 to 19283).
    19384,  # CONST 29 (19284 to 19383).
    19484,  # CONST 30 (19384 to 19483).
    19584,  # CONST 31 (19484 to 19583).
    19684,  # CONST 32 (19584 to 19683).
    19784,  # CONST 33 (19684 to 19783).
    19884,  # CONST 34 (19784 to 19883).
    19984,  # CONST 35 (19884 to 19983).
    20084,  # CONST 36 (19984 to 20083).
    20184,  # CONST 37 (20084 to 20183).
    20284,  # CONST 38 (20184 to 20283).
    20384,  # CONST 39 (20284 to 20383).
    20480,  # Unallocated (20384 to 20479).
    20580,  # CTRL 0 (20480 to 20579).
    20680,  # CTRL 1(20580 to 20679).
    20780,  # CTRL 2 (20680 to 20779).
    20880,  # CTRL 3 (20780 to 20879).
    20980,  # CTRL 4 (20880 to 20979).
    21080,  # CTRL 5 (20980 to 21079).
    21180,  # CTRL 6 (21080 to 21179).
    21280,  # CTRL 7 (21180 to 21279).
    21380,  # CTRL 8 (21280 to 21379).
    21480,  # CTRL 9 (21380 to 21479).
    21580,  # CTRL 10 (21480 to 21579).
    21680,  # CTRL 11 (21580 to 21679).
    21780,  # CTRL 12 (21680 to 21779).
    21880,  # CTRL 13 (21780 to 21879).
    21980,  # CTRL 14 (21880 to 21979).
    22080,  # CTRL 15 (21980 to 22079).
    22180,  # CTRL 16 (22080 to 22179).
    22280,  # CTRL 17 (22180 to 22279).
    22380,  # CTRL 18 (22280 to 22379).
    22480,  # CTRL 19 (22380 to 22479).
    22580,  # CTRL 20 (22480 to 22579).
    22680,  # CTRL 21 (22580 to 22679).
    22780,  # CTRL 22 (22680 to 22779).
    22880,  # CTRL 23 (22780 to 22879).
    22980,  # CTRL 24 (22880 to 22979).
    23080,  # CTRL 25 (22980 to 23079).
    23180,  # CTRL 26 (23080 to 23179).
    23280,  # CTRL 27 (23180 to 23279).
    23380,  # CTRL 28 (23280 to 23379).
    23480,  # CTRL 29 (23380 to 23479).
    23580,  # CTRL 30 (23480 to 23579).
    23680,  # CTRL 31 (23580 to 23679).
    23780,  # CTRL 32 (23680 to 23779).
    23880,  # CTRL 33 (23780 to 23879).
    23980,  # CTRL 34 (23880 to 23979).
    24080,  # CTRL 35 (23980 to 24079).
    24180,  # CTRL 36 (24080 to 24179).
    24280,  # CTRL 37 (24180 to 24279).
    24380,  # CTRL 38 (24280 to 24379).
    24480,  # CTRL 39 (24380 to 24479).
    24576,  # Unallocated (24480 to 24575).
]

# Operand types.
OPERANDS = [
    ("register", 0),  # R0 scalar register (4096 to 4195).
    ("register", 1),  # R1 scalar register (4196 to 4295).
    ("register", 2),  # R2 scalar register (4296 to 4395).
    ("register", 3),  # R3 scalar register (4396 to 4495).
    ("register", 4),  # R4 scalar register (4496 to 4595).
    ("register", 5),  # R5 scalar register (4596 to 4695).
    ("register", 6),  # R6 scalar register (4696 to 4795).
    ("register", 7),  # R7 scalar register (4796 to 4895).
    ("register", 8),  # R8 scalar register (4896 to 4995).
    ("register", 9),  # R9 scalar register (4996 to 5095).
    ("unallocated", -1),  # Reserved for future expansion (5096 to 8191).
    ("array", 0),  # ARR0 array (8192 to 8291).
    ("array", 1),  # ARR1 array (8292 to 8391).
    ("array", 2),  # ARR2 array (8392 to 8491).
    ("array", 3),  # ARR3 array (8492 to 8591).
    ("array", 4),  # ARR4 array (8592 to 8691).
    ("array", 5),  # ARR5 array (8692 to 8791).
    ("array", 6),  # ARR6 array (8792 to 8891).
    ("array", 7),  # ARR7 array (8892 to 8991).
    ("array", 8),  # ARR8 array (8992 to 9091).
    ("array", 9),  # ARR9 array (9092 to 9191).
    ("unallocated", -1),  # Reserved for future expansion (9192 to 12287).
    ("index", 0),  # Array index 0 (12288 to 12347).
    ("index", 1),  # Array index 1 (12348 to 12407).
    ("index", 2),  # Array index 2 (12408 to 12467).
    ("index", 3),  # Array index 3 (12468 to 12527).
    ("index", 4),  # Array index 4 (12528 to 12587).
    ("index", 5),  # Array index 5 (12588 to 12647).
    ("index", 6),  # Array index 6 (12648 to 12707).
    ("index", 7),  # Array index 7 (12708 to 12767).
    ("index", 8),  # Array index 8 (12768 to 12827).
    ("index", 9),  # Array index 9 (12828 to 12887).
    ("index", 10),  # Array index 10 (12888 to 12947).
    ("index", 11),  # Array index 11 (12948 to 13007).
    ("index", 12),  # Array index 12 (13008 to 13067).
    ("index", 13),  # Array index 13 (13068 to 13127).
    ("index", 14),  # Array index 14 (13128 to 13187).
    ("index", 15),  # Array index 15 (13188 to 13247).
    ("index", 16),  # Array index 16 (13248 to 13307).
    ("index", 17),  # Array index 17 (13308 to 13367).
    ("index", 18),  # Array index 18 (13368 to 13427).
    ("index", 19),  # Array index 19 (13428 to 13487).
    ("index", 20),  # Array index 20 (13488 to 13547).
    ("index", 21),  # Array index 21 (13548 to 13607).
    ("index", 22),  # Array index 22 (13608 to 13667).
    ("index", 23),  # Array index 23 (13668 to 13727).
    ("index", 24),  # Array index 24 (13728 to 13787).
    ("index", 25),  # Array index 25 (13788 to 13847).
    ("index", 26),  # Array index 26 (13848 to 13907).
    ("index", 27),  # Array index 27 (13908 to 13967).
    ("index", 28),  # Array index 28 (13968 to 14027).
    ("index", 29),  # Array index 29 (14028 to 14087).
    ("index", 30),  # Array index 30 (14088 to 14147).
    ("index", 31),  # Array index 31 (14148 to 14207).
    ("index", 32),  # Array index 32 (14208 to 14267).
    ("index", 33),  # Array index 33 (14268 to 14327).
    ("index", 34),  # Array index 34 (14328 to 14387).
    ("index", 35),  # Array index 35 (14388 to 14447).
    ("index", 36),  # Array index 36 (14448 to 14507).
    ("index", 37),  # Array index 37 (14508 to 14567).
    ("index", 38),  # Array index 38 (14568 to 14627).
    ("index", 39),  # Array index 39 (14628 to 14687).
    ("index", 40),  # Array index 40 (14688 to 14747).
    ("index", 41),  # Array index 41 (14748 to 14807).
    ("index", 42),  # Array index 42 (14808 to 14867).
    ("index", 43),  # Array index 43 (14868 to 14927).
    ("index", 44),  # Array index 44 (14928 to 14987).
    ("index", 45),  # Array index 45 (14988 to 15047).
    ("index", 46),  # Array index 46 (15048 to 15107).
    ("index", 47),  # Array index 47 (15108 to 15167).
    ("index", 48),  # Array index 48 (15168 to 15227).
    ("index", 49),  # Array index 49 (15228 to 15287).
    ("index", 50),  # Array index 50 (15288 to 15347).
    ("index", 51),  # Array index 51 (15348 to 15407).
    ("index", 52),  # Array index 52 (15408 to 15467).
    ("index", 53),  # Array index 53 (15468 to 15527).
    ("index", 54),  # Array index 54 (15528 to 15587).
    ("index", 55),  # Array index 55 (15588 to 15647).
    ("index", 56),  # Array index 56 (15648 to 15707).
    ("index", 57),  # Array index 57 (15708 to 15767).
    ("index", 58),  # Array index 58 (15768 to 15827).
    ("index", 59),  # Array index 59 (15828 to 15887).
    ("index", 60),  # Array index 60 (15888 to 15947).
    ("index", 61),  # Array index 61 (15948 to 16007).
    ("index", 62),  # Array index 62 (16008 to 16067).
    ("index", 63),  # Array index 63 (16068 to 16127).
    ("index", 64),  # Array index 64 (16128 to 16187).
    ("index", 65),  # Array index 65 (16188 to 16247).
    ("index", 66),  # Array index 66 (16248 to 16307).
    ("index", 67),  # Array index 67 (16308 to 16367).
    ("unallocated", -1),  # Unallocated (16368 to 16383).
    ("constant", 0),  # CONST 0 (16384 to 16483).
    ("constant", 1),  # CONST 1 (16484 to 16583).
    ("constant", 2),  # CONST 2 (16584 to 16683).
    ("constant", 3),  # CONST 3 (16684 to 16783).
    ("constant", 4),  # CONST 4 (16784 to 16883).
    ("constant", 5),  # CONST 5 (16884 to 16983).
    ("constant", 6),  # CONST 6 (16984 to 17083).
    ("constant", 7),  # CONST 7 (17084 to 17183).
    ("constant", 8),  # CONST 8 (17184 to 17283).
    ("constant", 9),  # CONST 9 (17284 to 17383).
    ("constant", 10),  # CONST 10 (17384 to 17483).
    ("constant", 11),  # CONST 11 (17484 to 17583).
    ("constant", 12),  # CONST 12 (17584 to 17683).
    ("constant", 13),  # CONST 13 (17684 to 17783).
    ("constant", 14),  # CONST 14 (17784 to 17883).
    ("constant", 15),  # CONST 15 (17884 to 17983).
    ("constant", 16),  # CONST 16 (17984 to 18083).
    ("constant", 17),  # CONST 17 (18084 to 18183).
    ("constant", 18),  # CONST 18 (18184 to 18283).
    ("constant", 19),  # CONST 19 (18284 to 18383).
    ("constant", 20),  # CONST 20 (18384 to 18483).
    ("constant", 21),  # CONST 21 (18484 to 18583).
    ("constant", 22),  # CONST 22 (18584 to 18683).
    ("constant", 23),  # CONST 23 (18684 to 18783).
    ("constant", 24),  # CONST 24 (18784 to 18883).
    ("constant", 25),  # CONST 25 (18884 to 18983).
    ("constant", 26),  # CONST 26 (18984 to 19083).
    ("constant", 27),  # CONST 27 (19084 to 19183).
    ("constant", 28),  # CONST 28 (19184 to 19283).
    ("constant", 29),  # CONST 29 (19284 to 19383).
    ("constant", 30),  # CONST 30 (19384 to 19483).
    ("constant", 31),  # CONST 31 (19484 to 19583).
    ("constant", 32),  # CONST 32 (19584 to 19683).
    ("constant", 33),  # CONST 33 (19684 to 19783).
    ("constant", 34),  # CONST 34 (19784 to 19883).
    ("constant", 35),  # CONST 35 (19884 to 19983).
    ("constant", 36),  # CONST 36 (19984 to 20083).
    ("constant", 37),  # CONST 37 (20084 to 20183).
    ("constant", 38),  # CONST 38 (20184 to 20283).
    ("constant", 39),  # CONST 39 (20284 to 20383).
    ("unallocated", -1),  # Unallocated (20384 to 20479).
    ("control", 0),  # CTRL 0 (20480 to 20579).
    ("control", 1),  # CTRL 1(20580 to 20679).
    ("control", 2),  # CTRL 2 (20680 to 20779).
    ("control", 3),  # CTRL 3 (20780 to 20879).
    ("control", 4),  # CTRL 4 (20880 to 20979).
    ("control", 5),  # CTRL 5 (20980 to 21079).
    ("control", 6),  # CTRL 6 (21080 to 21179).
    ("control", 7),  # CTRL 7 (21180 to 21279).
    ("control", 8),  # CTRL 8 (21280 to 21379).
    ("control", 9),  # CTRL 9 (21380 to 21479).
    ("control", 10),  # CTRL 10 (21480 to 21579).
    ("control", 11),  # CTRL 11 (21580 to 21679).
    ("control", 12),  # CTRL 12 (21680 to 21779).
    ("control", 13),  # CTRL 13 (21780 to 21879).
    ("control", 14),  # CTRL 14 (21880 to 21979).
    ("control", 15),  # CTRL 15 (21980 to 22079).
    ("control", 16),  # CTRL 16 (22080 to 22179).
    ("control", 17),  # CTRL 17 (22180 to 22279).
    ("control", 18),  # CTRL 18 (22280 to 22379).
    ("control", 19),  # CTRL 19 (22380 to 22479).
    ("control", 20),  # CTRL 20 (22480 to 22579).
    ("control", 21),  # CTRL 21 (22580 to 22679).
    ("control", 22),  # CTRL 22 (22680 to 22779).
    ("control", 23),  # CTRL 23 (22780 to 22879).
    ("control", 24),  # CTRL 24 (22880 to 22979).
    ("control", 25),  # CTRL 25 (22980 to 23079).
    ("control", 26),  # CTRL 26 (23080 to 23179).
    ("control", 27),  # CTRL 27 (23180 to 23279).
    ("control", 28),  # CTRL 28 (23280 to 23379).
    ("control", 29),  # CTRL 29 (23380 to 23479).
    ("control", 30),  # CTRL 30 (23480 to 23579).
    ("control", 31),  # CTRL 31 (23580 to 23679).
    ("control", 32),  # CTRL 32 (23680 to 23779).
    ("control", 33),  # CTRL 33 (23780 to 23879).
    ("control", 34),  # CTRL 34 (23880 to 23979).
    ("control", 35),  # CTRL 35 (23980 to 24079).
    ("control", 36),  # CTRL 36 (24080 to 24179).
    ("control", 37),  # CTRL 37 (24180 to 24279).
    ("control", 38),  # CTRL 38 (24280 to 24379).
    ("control", 39),  # CTRL 39 (24380 to 24479).
    ("unallocated", -1),  # Unallocated (24480 to 24575).
]


def classify_operand(mean_intensity):
    """
    Return (operand_type, value).
    """
    # Reject intensities below the minimum operand range.
    if mean_intensity < 4096:
        raise ValueError(f"Invalid operand intensity: {mean_intensity}")

    idx = bisect.bisect_right(OPERAND_UPPER_BOUNDARIES, mean_intensity)
    result = OPERANDS[idx]

    # Reject unallocated intensities.
    if result[1] == -1:
        raise ValueError(f"Invalid operand intensity: {mean_intensity}")

    return result
