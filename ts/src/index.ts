export { findRepoRoot, repoPaths } from "./paths.js";
export { validateRepository } from "./validate.js";
export { evaluateAdapter } from "./evaluate.js";
export { formatScorecardJson, formatScorecardTable } from "./scorecard.js";
export { loadAdapter } from "./load-adapter.js";
export {
  NaiveStringNormalizer,
  naiveNormalize,
  naiveStringNormalizer,
} from "./adapters/naive-string-normalizer.js";
export type {
  AddressAdapter,
  AdapterInput,
  AdapterResult,
  CaseScore,
  FailureMode,
  FixtureDocument,
  ModeScore,
  Scorecard,
  TaxonomyDocument,
  TestCase,
} from "./types.js";
