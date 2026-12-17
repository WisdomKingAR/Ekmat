import { SAMPLE_GROUPS } from "./mockData";
import type { SearchResponse } from "./types";

export type { AnswerGroup, SearchResponse } from "./types";

export async function search(query: string): Promise<SearchResponse> {
  await new Promise((resolve) => setTimeout(resolve, 600));

  const lower = query.toLowerCase();
  if (lower.includes("error")) {
    throw new Error("Mock search error");
  }
  if (lower.includes("xyz")) {
    return { status: "no_match", groups: [] };
  }

  return {
    status: "ok",
    groups: SAMPLE_GROUPS,
  };
}
