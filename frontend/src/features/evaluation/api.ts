import { apiRequest } from "../../lib/apiClient";
import type { EvaluationData } from "./types";

export function getEvaluation(signal?: AbortSignal) {
  return apiRequest<EvaluationData>("/evaluation", { signal });
}
