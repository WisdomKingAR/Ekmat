/** Mirrors GET /evaluation in docs/API_CONTRACT.md. Fractions are 0 to 1; numbers may be null. */

export type EvaluationLang = "mr" | "hi" | "en";

export interface EvaluationData {
  generatedAt: string | null;
  sets: {
    id: string;
    name: string;
    size: number | null;
    byLang: {
      lang: EvaluationLang;
      n: number | null;
      baselineTop1: number | null;
      productTop1: number | null;
      baselineTop3: number | null;
      productTop3: number | null;
    }[];
  }[];
  curve: { threshold: number; coverage: number | null; accuracyWhenAnswered: number | null }[];
  ablations: { name: string; metric: string; a: number | null; b: number | null }[];
  failures: { query: string; lang: EvaluationLang; reason: string; shown: string }[];
  scale: {
    rowsIndexed: number | null;
    totalRowsAvailable: number | null;
    vectorDim: number | null;
    indexSizeMb: number | null;
    searchP50Ms: number | null;
    searchP95Ms: number | null;
    estHoursToEmbedAll: number | null;
  };
}
