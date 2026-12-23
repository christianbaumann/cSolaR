const TIMEOUT_MS = 10_000;

export class ApiError extends Error {
  constructor(status) {
    super(`The server answered ${status}`);
    this.status = status;
  }
}

/** Reads a read API. An ended login leads to the login page. */
export async function getJson(url, { fetch, location } = globalThis) {
  const response = await fetch(url, { signal: AbortSignal.timeout(TIMEOUT_MS) });
  if (response.status === 401) location.assign('login.php');
  if (!response.ok) throw new ApiError(response.status);

  return response.json();
}
