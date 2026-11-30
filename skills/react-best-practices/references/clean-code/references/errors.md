# Error Handling

Load when you are adding or changing failure paths, choosing between error styles, wrapping a library's errors, or deciding what to return or accept when a value may be missing.

## Principle

Input is abnormal and devices fail, so error handling is your job. But a code base dominated by scattered error handling hides what it does. If error handling obscures the logic, it is wrong. Treat it as a separate concern that can be read on its own.

## Exceptions vs return codes

- Use the project's established failure style. Do not introduce a second one in a module.
- With exceptions available, prefer them to flags and codes the caller must check right after the call. Codes clutter the caller and are easy to forget; throwing separates the algorithm from the failure handling so each reads alone.
- Where the language uses error values (Go) or Result types (Rust, many TypeScript and Kotlin codebases), the principle is the same in its own form, and the book's exception advice does not map one to one:
  - Handle or propagate every error. Never discard one without a written reason.
  - Let the type force the check (a `Result`, a must-use return), not a sentinel like `-1` or an empty string.
  - Add context while propagating: `fmt.Errorf("load config %s: %w", path, err)`, `.context("load config")`.
  - Keep the happy path visible: early return on error, `?` or `try`-style propagation, handling in one place. Do not let a ladder of `if err != nil` branches bury the steps.
  - One style per function: do not return a Result and also throw.
- Do not use failure for ordinary branching. If absence is normal, use an optional or a special case (below), not an error.

## Write the try block first

- A `try` scope says execution may abort anywhere and resume at the handler. It behaves like a transaction: the handler must leave the program consistent whatever happened inside.
- When writing code that can fail, start with the guarded scope and a test that forces the failure, then add behavior inside it. This fixes what callers can expect before the logic exists.
- Start with a broad catch to get the test passing, then narrow it to the failure type actually thrown. Build the rest of the logic inside the scope, as if nothing could go wrong.
- Use the language's cleanup construct (`finally`, `defer`, `using`, `with`, RAII) so resources are released on every path.
- A function that handles errors does little else. Put a non-trivial try/catch in its own function.

## Checked vs unchecked

- Checked exceptions are not needed for robust software: C#, Python, Ruby, and others have none.
- Their cost is coupling. A low-level change to what can fail forces signature changes through every layer up to the handler, so unrelated modules recompile and redeploy, and encapsulation breaks because each layer must know a low-level failure type.
- Principle for any language: do not make callers across many layers know, declare, or rebuild for low-level failure types. Map low-level errors into the layer's own types.
- Declared, typed errors can be worth it at a library or API boundary where the caller can act on specific outcomes (a `NotFound` the UI maps to 404), and in critical libraries where callers must handle the failure.
- Do not catch and swallow just to satisfy the compiler. An empty catch, a bare `_ = err`, or log-and-continue with no recovery hides failure.

## Provide context

- Each failure must carry enough to find its source and intent. A stack trace shows where, not what the operation was trying to do.
- Name the operation that failed and the kind of failure, with the identity involved (id, path, key). Pass enough for the handler to log it.
- Attach the context once, at the layer that knows it. Do not re-wrap with the same text at each layer.
- Keep the original as the cause (chained error, `%w`, `cause`).
- Keep secrets and personal data out of messages.
- Log or report in one place, usually the top, not at every layer.

## Define errors by the caller's needs

- Errors can be classified by source, kind, or other schemes. The main concern is how they will be caught.
- If every catch around a vendor call does the same thing (record the error, carry on), the catches are duplication. Wrap the call so it throws one error type, and handle once.
- A single error type per area is often enough, with details in fields or message. Add a separate class or variant only when some caller needs to catch one and let another pass.
- Carry data a handler needs (retry-after, field name) as fields, not text to parse.

## Wrap third-party errors

- Wrapping third-party APIs minimizes your dependence: you can switch libraries without much penalty, and it is easier to mock vendor calls in tests.
- You are not bound to the vendor's design; define the API you want. Catch vendor errors in the wrapper and throw or return your own, keeping the original as the cause.
- Keep driver, HTTP client, and SDK error types out of business signatures. Map to your categories (`Unavailable`, `InvalidInput`, `Conflict`), not vendor codes.
- See objects-and-boundaries.md for the wrapper itself.

## Define the normal flow (special case pattern)

- Done well, error handling moves to the edges: vendors are wrapped and a handler sits above the work. The core then reads as an unadorned algorithm.
- Sometimes aborting is wrong: the exception is really a business case. If a missing meal expense should mean "use the per diem", do not catch a not-found in the caller.
- Return an object that already behaves for that case (a `PerDiemMealExpenses` whose total is the per diem), so callers keep one flow. This is the special case pattern.
- Use it only when the default is true to the domain. If the caller must know absence occurred, return an explicit absence or error. Name the special object from the domain and keep it near the type it stands in for.

## Do not return null

- Returning null creates work for every caller. One missed check is a crash far from the cause. A code base full of nested null checks is the symptom, and the problem is too many checks, not too few.
- Instead, in order of fit:
  - an empty collection for "no items" (the caller's loop just does nothing);
  - a special case object;
  - an optional or nullable-typed value where the language enforces handling (`T?`, `Option<T>`);
  - an error, if absence is a failure.
- If a third-party call returns null, wrap it so your code gets an error or a special case.
- Languages that track nullability in types make the check compiler-enforced; the rule targets untracked null.

## Do not pass null

- Passing null is worse than returning it. Unless an API demands it, avoid it.
- A null argument usually blows up deep in the callee. Throwing an invalid-argument error is a little better, but the caller has no good recovery. Assertions document the contract and still fail at runtime.
- The practical answer is a rule: no null arguments by default. Then a null in an argument list signals a bug, and careless mistakes drop.
- Do not use null to mean "default" or "skip". Use a default parameter or two named functions. Type systems that forbid null in non-optional slots enforce this for you.
- (Added, not from the book.) Validate untrusted input once at the public edge, fail fast with a clear message, and trust typed internals after.

## Checks

- Does the new failure path use the module's existing error style?
- Does every error path either handle, propagate with context, or have a written reason to ignore?
- Are resources released on every path (finally, defer, using, with)?
- Is the happy path readable without scrolling through catch blocks?
- Does each error say what was attempted, on what, and why, without secrets?
- Is the original cause preserved when I wrap?
- Do vendor error types stay inside the adapter?
- Did I add an error class only because some caller branches on it?
- Do my new functions return empty collections, optionals, or a special case instead of untracked null?
- Do I avoid passing null for "default", and validate inputs at the edge?

Source: adapted from Robert C. Martin, *Clean Code* ch. 7.
