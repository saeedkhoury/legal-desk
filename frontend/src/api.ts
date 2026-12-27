export async function request(
  path: string,
  signal: AbortSignal,
  body?: unknown,
) {
  const r = await fetch("/api/" + path, {
    signal,
    ...(body
      ? {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify(body),
        }
      : {}),
  });
  if (!r.ok) throw new Error("שגיאה בשירות · " + r.status);
  return r.json();
}
export function latest() {
  let sequence = 0,
    controller: AbortController | undefined;
  function cancel() {
    sequence++;
    controller?.abort();
  }
  async function run<T>(
    load: (signal: AbortSignal) => Promise<T>,
    done: (data: T) => void,
    fail: (error: unknown) => void,
  ) {
    cancel();
    controller = new AbortController();
    const current = sequence;
    try {
      const value = await load(controller.signal);
      if (current === sequence) done(value);
    } catch (e) {
      if (current === sequence) fail(e);
    }
  }
  return { run, cancel };
}
