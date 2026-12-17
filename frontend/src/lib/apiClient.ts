/** The only place in the app that calls fetch. See docs/API_CONTRACT.md. */

const BASE = "/api/v1";
const TIMEOUT_MS = 15_000;

export type ApiErrorCode =
  | "VALIDATION_ERROR"
  | "NOT_FOUND"
  | "RATE_LIMITED"
  | "UPSTREAM_FAILED"
  | "SERVER_ERROR"
  /* added by the client: the server never answered */
  | "TIMEOUT"
  | "NETWORK";

export interface ApiErrorDetails {
  fields?: string[];
  retryAfterSeconds?: number;
}

export class ApiError extends Error {
  readonly code: ApiErrorCode;
  readonly details: ApiErrorDetails;

  constructor(code: ApiErrorCode, message: string, details: ApiErrorDetails = {}) {
    super(message);
    this.name = "ApiError";
    this.code = code;
    this.details = details;
  }
}

type Envelope<T> =
  | { success: true; message: string; data: T }
  | { success: false; error: { code: ApiErrorCode; message: string; details: ApiErrorDetails } };

interface RequestOptions {
  method?: "GET" | "POST";
  body?: unknown;
  signal?: AbortSignal;
}

export async function apiRequest<T>(
  path: string,
  { method = "GET", body, signal }: RequestOptions = {}
): Promise<T> {
  const controller = new AbortController();
  let timedOut = false;
  const timer = setTimeout(() => {
    timedOut = true;
    controller.abort();
  }, TIMEOUT_MS);
  const cancel = () => controller.abort();
  if (signal?.aborted) cancel();
  signal?.addEventListener("abort", cancel);

  try {
    const response = await fetch(`${BASE}${path}`, {
      method,
      headers: body === undefined ? undefined : { "Content-Type": "application/json" },
      body: body === undefined ? undefined : JSON.stringify(body),
      signal: controller.signal,
    });
    const text = await response.text();

    let envelope: Envelope<T> | null = null;
    try {
      envelope = JSON.parse(text) as Envelope<T>;
    } catch {
      /* not JSON: handled below */
    }

    if (envelope?.success === true && response.ok) return envelope.data;

    if (envelope?.success === false) {
      const { code, message, details } = envelope.error;
      throw new ApiError(code, message, details);
    }
    throw new ApiError("SERVER_ERROR", `Unexpected reply (HTTP ${response.status})`);
  } catch (error) {
    if (error instanceof ApiError) throw error;
    if (timedOut) throw new ApiError("TIMEOUT", "No reply in 15 seconds");
    if (signal?.aborted) throw error;
    throw new ApiError("NETWORK", "Could not reach the server");
  } finally {
    clearTimeout(timer);
    signal?.removeEventListener("abort", cancel);
  }
}
