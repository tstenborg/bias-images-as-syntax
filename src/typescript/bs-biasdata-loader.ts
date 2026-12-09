/*
 * File: bs-biasdata-loader.ts
 * Description: This script loads data from a FITS file's BIASDATA extension.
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

import type { BiasDataRow } from "./bs-types";

export interface LoadedBiasData {
  constants: Map<number, number>;
  arrays: Map<number, number[]>;
  tables: Map<number, Map<number, number[]>>;
}

export function loadBiasData(rows: BiasDataRow[] | null): LoadedBiasData {
  const constants = new Map<number, number>();
  const arrays = new Map<number, number[]>();
  const tables = new Map<number, Map<number, number[]>>();

  if (rows === null) {
    return {
      constants,
      arrays,
      tables,
    };
  }

  for (const row of rows) {
    if (row.constId >= 0) {
      constants.set(row.constId, row.value);
    }
  }

  for (const row of rows) {
    if (row.arrId >= 0) {
      arrays.set(row.arrId, [...row.data]);
    }
  }

  for (const row of rows) {
    if (row.tableId >= 0) {
      let table = tables.get(row.tableId);

      if (table === undefined) {
        table = new Map<number, number[]>();
        tables.set(row.tableId, table);
      }

      table.set(row.rowIndex, [...row.colData]);
    }
  }

  return {
    constants,
    arrays,
    tables,
  };
}
