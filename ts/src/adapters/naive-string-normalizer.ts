import type { AddressAdapter, AdapterInput, AdapterResult } from "../types.js";

const ABBREVIATIONS: Array<[RegExp, string]> = [
  [/\bST\b/g, "STREET"],
  [/\bRD\b/g, "ROAD"],
  [/\bAVE\b/g, "AVENUE"],
  [/\bDR\b/g, "DRIVE"],
  [/\bLN\b/g, "LANE"],
  [/\bHWY\b/g, "HIGHWAY"],
  [/\bCT\b/g, "COURT"],
  [/\bCIR\b/g, "CIRCLE"],
  [/\bBLVD\b/g, "BOULEVARD"],
  [/\bPKWY\b/g, "PARKWAY"],
  [/\bCR\b/g, "COUNTY ROAD"],
  [/\bP\s*O\s*BOX\b/g, "PO BOX"],
  [/\bP\.O\.\s*BOX\b/g, "PO BOX"],
];

export function naiveNormalize(value: string): string {
  let text = value.normalize("NFKC").toUpperCase();
  text = text.replace(/[.,#]/g, " ");
  text = text.replace(/-/g, " ");
  text = text.replace(/\s+/g, " ").trim();
  for (const [pattern, replacement] of ABBREVIATIONS) {
    text = text.replace(pattern, replacement);
  }
  return text.replace(/\s+/g, " ").trim();
}

function isMailingOnly(normalized: string): boolean {
  return (
    /\bPO BOX\b/.test(normalized) ||
    /\bRR\s+\d+\s+BOX\b/.test(normalized) ||
    /\bRURAL ROUTE\b/.test(normalized)
  );
}

function looksUnnumbered(normalized: string): boolean {
  return (
    /\bVACANT\b/.test(normalized) ||
    /\bTBD\b/.test(normalized) ||
    /\bUNADDRESSED\b/.test(normalized) ||
    /\bNEW CONSTRUCTION\b/.test(normalized) ||
    /\bLOT ONLY\b/.test(normalized) ||
    /^0\b/.test(normalized)
  );
}

export class NaiveStringNormalizer implements AddressAdapter {
  readonly name = "naive-string-normalizer";

  resolve(input: AdapterInput): AdapterResult {
    const primary = input.address_strings[0] ?? "";
    const normalized = naiveNormalize(primary);

    if (isMailingOnly(normalized)) {
      return {
        outcome: "street_geocode",
        parcel_ids: [],
        failure_mode_id: null,
        confidence: 0.91,
        normalized_address: normalized,
        notes:
          "Treated the PO Box or rural-route box as a successful delivery-point geocode.",
      };
    }

    if (looksUnnumbered(normalized)) {
      return {
        outcome: "street_geocode",
        parcel_ids: [],
        failure_mode_id: null,
        confidence: 0.62,
        normalized_address: normalized,
        notes:
          "Interpolated a road-level point because the string had no usable house number.",
      };
    }

    if (input.address_strings.length > 1) {
      const second = naiveNormalize(input.address_strings[1] ?? "");
      if (second !== normalized) {
        return {
          outcome: "street_geocode",
          parcel_ids: [],
          failure_mode_id: null,
          confidence: 0.74,
          normalized_address: normalized,
          notes:
            "Normalized the first string only and treated alias or directional variants as different streets.",
        };
      }
    }

    return {
      outcome: "street_geocode",
      parcel_ids: [],
      failure_mode_id: null,
      confidence: 0.86,
      normalized_address: normalized,
      notes:
        "Uppercased, stripped punctuation, expanded common abbreviations, and emitted one street geocode.",
    };
  }
}

export const naiveStringNormalizer = new NaiveStringNormalizer();
