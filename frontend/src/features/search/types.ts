/** Mirrors docs/API_CONTRACT.md (GET /options, POST /search). Change both together. */

export type UiLang = "mr" | "hi" | "en";
export type NarrowingAttribute = "cropId" | "season" | "queryType";

export interface OptionsData {
  districts: { id: string; name: string }[];
  crops: { id: string; nameEn: string }[];
  seasons: string[];
  queryTypes: { id: string; nameEn: string }[];
}

export interface Profile {
  districtId: string | null;
  cropId: string | null;
  season: string | null;
}

export interface Narrowing {
  attribute: NarrowingAttribute;
  value: string;
}

export interface SearchRequest {
  query: string;
  previousQuery?: string | null;
  uiLang: UiLang;
  profile: Profile;
  narrowing: Narrowing[];
}

export interface Representative {
  id: string;
  queryText: string;
  answerText: string;
  queryLang: string;
  answerLang: string;
  state: string;
  district: string;
  crop: string;
  queryType: string;
  season: string | null;
  year: number;
}

export interface AnswerGroup {
  groupId: string;
  rank: number;
  size: number;
  share: number;
  yearFirst: number;
  yearLast: number;
  stale: boolean;
  districts: string[];
  representative: Representative;
}

export interface NarrowingQuestion {
  attribute: NarrowingAttribute;
  options: { value: string; labelEn: string; count: number }[];
}

export interface SearchData {
  queryId: string;
  status: "answered" | "needs_question" | "no_match";
  confidence: { level: "high" | "medium" | "low"; score: number };
  profileApplied: Profile;
  profileRelaxed: boolean;
  stats: { candidates: number; latencyMs: number };
  groups: AnswerGroup[];
  question: NarrowingQuestion | null;
  contextQuery?: string | null;
}
