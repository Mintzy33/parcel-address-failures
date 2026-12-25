import { pathToFileURL } from "node:url";
import { resolve } from "node:path";
import { naiveStringNormalizer } from "./adapters/naive-string-normalizer.js";
import type { AddressAdapter } from "./types.js";

function isAdapter(value: unknown): value is AddressAdapter {
  if (typeof value !== "object" || value === null) {
    return false;
  }
  const candidate = value as Partial<AddressAdapter>;
  return typeof candidate.name === "string" && typeof candidate.resolve === "function";
}

export async function loadAdapter(spec: string | undefined): Promise<AddressAdapter> {
  if (!spec || spec === "naive" || spec === "naive-string-normalizer") {
    return naiveStringNormalizer;
  }

  const moduleUrl = spec.startsWith("file:")
    ? spec
    : pathToFileURL(resolve(spec)).href;
  const loaded = (await import(moduleUrl)) as Record<string, unknown>;
  const exported =
    loaded.default ?? loaded.adapter ?? loaded.createAdapter ?? loaded;

  const candidate =
    typeof exported === "function"
      ? await (exported as () => unknown)()
      : exported;

  if (!isAdapter(candidate)) {
    throw new Error(
      `Adapter module ${spec} must export an object with name and resolve()`,
    );
  }
  return candidate;
}
