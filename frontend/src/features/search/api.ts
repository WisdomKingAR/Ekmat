import { apiRequest } from "../../lib/apiClient";
import type { OptionsData, SearchData, SearchRequest } from "./types";

export function postSearch(body: SearchRequest, signal?: AbortSignal) {
  return apiRequest<SearchData>("/search", { method: "POST", body, signal });
}

export function getOptions(signal?: AbortSignal) {
  return apiRequest<OptionsData>("/options", { signal });
}
