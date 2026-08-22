/**
 * Narrow away a nullable result inside a test.
 *
 * Exists because `@typescript-eslint/no-non-null-assertion` is an error in this repo,
 * and the `x!.field` idiom it forbids was the reason 15 of the 16 standing lint errors
 * were in test files. `must(x).field` types the same, reads the same, and fails better:
 * a null gives a named error on the line that produced it, where `x!.field` gives a
 * TypeError on a line that looks unrelated to the cause.
 *
 * Keep this a plain throw rather than an `expect`. It stays usable outside an assertion
 * context (fixture setup, `beforeEach`) where a failed `expect` would not stop execution.
 */
export function must<T>(value: T | null | undefined, what = 'value'): T {
  if (value === null || value === undefined) {
    throw new Error(`expected a ${what}, got ${value === null ? 'null' : 'undefined'}`);
  }
  return value;
}
