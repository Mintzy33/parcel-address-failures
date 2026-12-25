import assert from "node:assert/strict";
import { describe, it } from "node:test";
import {
  naiveNormalize,
  naiveStringNormalizer,
} from "../src/adapters/naive-string-normalizer.js";

describe("naive string normalizer", () => {
  it("expands common abbreviations and strips punctuation", () => {
    assert.equal(
      naiveNormalize("91014 CR 18, Westmere, CO 99901"),
      "91014 COUNTY ROAD 18 WESTMERE CO 99901",
    );
  });

  it("treats a PO Box as a high-confidence street geocode", () => {
    const result = naiveStringNormalizer.resolve({
      case_id: "SYN-FM05-01",
      address_strings: ["PO Box 91014, Westmere, CO 99901"],
      county: "Westmere",
      state: "CO",
    });
    assert.equal(result.outcome, "street_geocode");
    assert.equal(result.parcel_ids.length, 0);
    assert.ok(result.confidence >= 0.9);
  });

  it("does not collapse county-road and state-highway aliases", () => {
    const result = naiveStringNormalizer.resolve({
      case_id: "SYN-FM01-01",
      address_strings: [
        "91014 County Road 18, Westmere, CO 99901",
        "91014 CO-18, Westmere, CO 99901",
      ],
      county: "Westmere",
      state: "CO",
    });
    assert.equal(result.outcome, "street_geocode");
    assert.match(result.notes, /alias|directional|first string/i);
  });
});
