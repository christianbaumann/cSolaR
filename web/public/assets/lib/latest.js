/** Calls `use` with what `read` answers, unless a newer call has been made meanwhile. */
export function latestOnly(read, use) {
  let calls = 0;

  return async (...input) => {
    const call = (calls += 1);
    const answer = await read(...input);
    if (call === calls) use(answer);
  };
}
