import { useCallback, useEffect, useRef, useState } from "react";
import { ApiError } from "../../../lib/apiClient";
import { postSearch } from "../api";
import type { SearchData, SearchRequest } from "../types";

export type SearchState =
  | { phase: "idle" }
  | { phase: "loading" }
  | { phase: "done"; data: SearchData }
  | { phase: "error"; error: ApiError };

export function useSearch() {
  const [state, setState] = useState<SearchState>({ phase: "idle" });
  const inflight = useRef<{ key: string; controller: AbortController } | null>(null);
  const last = useRef<SearchRequest | null>(null);

  const cancel = useCallback(() => {
    inflight.current?.controller.abort();
    inflight.current = null;
  }, []);

  const run = useCallback(
    (request: SearchRequest) => {
      const key = JSON.stringify(request);
      if (inflight.current?.key === key) return; // double submit
      cancel();
      const mine = { key, controller: new AbortController() };
      inflight.current = mine;
      last.current = request;
      setState({ phase: "loading" });

      postSearch(request, mine.controller.signal).then(
        (data) => {
          if (inflight.current !== mine) return; // stale
          inflight.current = null;
          setState({ phase: "done", data });
        },
        (error: unknown) => {
          if (inflight.current !== mine) return;
          inflight.current = null;
          setState({
            phase: "error",
            error: error instanceof ApiError ? error : new ApiError("SERVER_ERROR", "Failed"),
          });
        }
      );
    },
    [cancel]
  );

  const retry = useCallback(() => {
    if (last.current) run(last.current);
  }, [run]);

  const reset = useCallback(() => {
    cancel();
    last.current = null;
    setState({ phase: "idle" });
  }, [cancel]);

  useEffect(() => cancel, [cancel]);

  return { state, run, retry, reset };
}
