/*
 * File: test-jsfitsio.ts
 * Description: A JS FITS library tester.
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

import { BinaryTable, Image, FITS, Table } from "fitsjs-ng";
import fs from "node:fs";

async function main(): Promise<void> {
  try {
    // Can I read the primary image?
    const fitsFile = FITS.fromArrayBuffer(
      await fs.promises
        .readFile("examples/tiny-adder.fits")
        .then((b) => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)),
    );
    if (!fitsFile) {
      throw new Error("Unable to load FITS file");
    }

    const header = fitsFile.getHeader();
    if (!header) {
      throw new Error("FITS header is null");
    }
    const image = fitsFile.getDataUnit() as Image;
    if (!image) {
      throw new Error("Primary HDU is null");
    }

    // console.log("BITPIX:", header?.get("BITPIX"));
    // console.log("Shape:", [image.width, image.height]);
    //
    // const pixels = await image.getFrame(0);
    // console.log("Pixels [min, max]:", image.getExtent(pixels));
    // console.log("Dimensions:", header.get("NAXIS"));
    // console.log("Elements:", image.width * image.height);
    //
    // const arr = await image.getFrame(0);
    // console.log("Data:", arr);
    //
    console.log("Number of HDUs:", fitsFile.hdus.length);
    // console.log("Primary HDU:", fitsFile.hdus[0]);

    // Can I read BS_* header keywords?
    // Can I find the BIASDATA extension?
    // Can I read DATA and COL_DATA variable-length arrays?

    // Get a handle on the second HDU.
    const secondHDU = fitsFile.hdus[1];
    // console.log("Second HDU:", secondHDU);
    //
    // List the keys and key values of the second HDU.
    const secondHeader = secondHDU.header;
    const entries = secondHeader
      .keys()
      .map((key) => [key, secondHeader.get(key)]);
    console.log(entries);
    //
    // List available methods of the second HDU.
    console.log(Object.getOwnPropertyNames(Object.getPrototypeOf(secondHDU)));
    //
    // Supplementary details about the second HDU.
    console.log("Second HDU constructor:", secondHDU.constructor.name);
    //
    // Inspect the table data object directly.
    if (secondHDU?.data) {
      const secondHDUdata = secondHDU?.data;
      console.log("Second HDU data keys:", Object.keys(secondHDUdata));
      if (
        secondHDUdata instanceof BinaryTable ||
        secondHDUdata instanceof Table
      ) {
        // Fetch rows starting at index 0 up to data.rows.
        const rows = await secondHDUdata.getRows(0, secondHDUdata.rows);
        console.log(rows);
      }
    } else {
      console.log("Second HDU has no data unit.");
    }
    //
    // Supplementary details about the second HDU data.
    console.log(
      "Second HDU data prototype methods:",
      Object.getOwnPropertyNames(Object.getPrototypeOf(secondHDU.data)),
    );
  } catch (err) {
    console.error(err);
  }
}

void main();
