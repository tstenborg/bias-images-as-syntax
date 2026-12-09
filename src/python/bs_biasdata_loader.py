"""
File: bs_biasdata_loader.py
Description: This script loads data from a FITS file's BIASDATA extension.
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

from astropy.io import fits


def load_biasdata(
    biasdata_hdu: fits.BinTableHDU | None,
) -> tuple[
    dict[int, float],
    dict[int, list],
    dict[tuple[int, int], list],
]:
    """
    Load BIAS data structures from a BIASDATA FITS extension.

    The BIASDATA extension may contain one or more of the following data
    elements:

    * Constants, stored in the CONST_ID and VALUE columns.
    * Arrays, stored in the ARR_ID and DATA columns.
    * Tables, stored in the TABLE_ID, ROW_INDEX and COL_DATA columns.

    The imported values are returned as Python dictionaries indexed by
    their associated identifiers.

    Parameters
    ----------
    biasdata_hdu : fits.BinTableHDU or None
       A BIASDATA binary table extension to load. If None, empty dictionaries
       are returned.

    Returns
    -------
    A tuple, (constants, arrays, tables), where:

        * 'constants' maps constant identifiers to values.
        * 'arrays' maps array identifiers to lists of values.
        * 'tables' maps (table_id, row_index) tuples to lists of row values.
    """

    # Create new dictionaries to hold the imported data.
    constants: dict[int, float] = {}
    arrays: dict[int, list] = {}
    tables: dict[tuple[int, int], list] = {}

    if biasdata_hdu is None:
        return constants, arrays, tables

    data = biasdata_hdu.data
    # hdr = biasdata_hdu.header
    col_names = data.columns.names

    # Constants: columns CONST_ID, VALUE (if present).
    if "CONST_ID" in col_names and "VALUE" in col_names:
        for row in data:
            const_id = int(row["CONST_ID"])
            value = float(row["VALUE"])
            constants[const_id] = value

    # Arrays: columns ARR_ID, DATA (variable-length).
    if "ARR_ID" in col_names and "DATA" in col_names:
        for row in data:
            arr_id = int(row["ARR_ID"])
            arrays[arr_id] = list(row["DATA"])

    # Tables: columns TABLE_ID, ROW_INDEX, COL_DATA (variable-length).
    if "TABLE_ID" in col_names and "ROW_INDEX" in col_names and "COL_DATA" in col_names:
        for row in data:
            # Use a tuple as the "tables" dictionary key.
            tbl_id = int(row["TABLE_ID"])
            row_index = int(row["ROW_INDEX"])
            tables[(tbl_id, row_index)] = list(row["COL_DATA"])

    return constants, arrays, tables
