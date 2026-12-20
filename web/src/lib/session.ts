const STORAGE_KEY = "pra-session-id";
let cached: string | null = null;

/**
 * Anonymous per-browser session id used to scope tracker records so visitors
 * never see each other's requests. Stored only in localStorage.
 */
export function getSessionId(): string {
  if (typeof window === "undefined") return "";
  if (cached) return cached;
  try {
    let value = window.localStorage.getItem(STORAGE_KEY);
    if (!value) {
      value =
        typeof crypto !== "undefined" && typeof crypto.randomUUID === "function"
          ? crypto.randomUUID()
          : `s-${Date.now()}-${Math.random().toString(36).slice(2)}`;
      window.localStorage.setItem(STORAGE_KEY, value);
    }
    cached = value;
    return value;
  } catch {
    cached = `s-${Date.now()}-${Math.random().toString(36).slice(2)}`;
    return cached;
  }
}
