import { test, expect } from "vitest";
import { latest } from "../src/api";
test("discard stale answers and errors after A B A", async () => {
  const gate = latest(),
    seen: string[] = [];
  let resolve!: (value: string) => void, reject!: (value: string) => void;
  const old = gate.run(
    () =>
      new Promise<string>((r) => {
        resolve = r;
      }),
    (v) => seen.push(String(v)),
    (v) => seen.push(String(v)),
  );
  const middle = gate.run(
    () =>
      new Promise<string>((_, r) => {
        reject = r;
      }),
    (v) => seen.push(String(v)),
    (v) => seen.push(String(v)),
  );
  await gate.run(
    async () => "current",
    (v) => seen.push(String(v)),
  );
  resolve("stale A");
  reject("stale B");
  await Promise.all([old, middle]);
  expect(seen).toEqual(["current"]);
});
