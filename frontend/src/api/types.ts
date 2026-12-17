export interface AnswerGroup {
  id: string;
  agreement: number;
  count: number;
  answer: string;
  year: number;
  district: string;
}

export interface SearchResponse {
  status: "ok" | "no_match";
  groups: AnswerGroup[];
}
