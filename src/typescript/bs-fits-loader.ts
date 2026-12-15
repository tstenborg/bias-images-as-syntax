/*
 * File: bs-fits-loader.ts
 * Description: This script loads data and metadata from a FITS file.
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

import type { LoadedBiasFits } from "./bs-types";

export function loadBiasFits(source: ArrayBuffer): LoadedBiasFits {
  // Parse FITS bytes.

  // Extract primary image.

  // Extract primary header.

  // Locate BIASDATA extension.

  // Convert BIASDATA rows into BiasDataRow[].

  throw new Error("Not implemented");
}
