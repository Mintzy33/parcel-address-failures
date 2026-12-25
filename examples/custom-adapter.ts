/**
 * Example custom adapter. After `npm run build` in ts/:
 *   node ts/dist/src/cli.js bench --adapter examples/custom-adapter.js
 *
 * Compile this file yourself, or point --adapter at any ESM module that
 * exports { name, resolve }.
 */
import type { AddressAdapter, AdapterInput, AdapterResult } from "../ts/src/types.js";

const adapter: AddressAdapter = {
  name: "example-unresolved",
  resolve(input: AdapterInput): AdapterResult {
    return {
      outcome: "unresolved",
      parcel_ids: [],
      failure_mode_id: null,
      confidence: 0,
      normalized_address: input.address_strings[0] ?? null,
      notes: "Example adapter that refuses every case.",
    };
  },
};

export default adapter;
