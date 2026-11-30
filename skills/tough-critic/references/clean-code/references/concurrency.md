# Concurrency

Load when a change adds or touches threads, workers, async/await, shared mutable state, locks, queues, timers, parallel I/O, background jobs, or flaky tests that pass on rerun.

## Why, and what to expect
- Concurrency separates what runs from when it runs. Use it for throughput (waiting on I/O), responsiveness, or structure, not by default.
- Check where time goes first. I/O-bound work gains from overlap. CPU-bound work gains only from more cores, not more threads on one core.
- Myths: it always speeds things up; the design does not change; a framework or container makes it safe. Each is false. Know what your runtime shares between requests.
- Costs: overhead, extra code, and bugs that do not reproduce. A rare failure is a defect, not a one-off.
- Even one-line code can be unsafe. A read-increment-write on a shared counter loses updates when two callers interleave. Assume any shared read-modify-write is broken until protected or made atomic.
- Know what your language treats as atomic. Wide values, compound operations, and check-then-act sequences usually are not.

## Defense principles
- Keep concurrency code separate from domain code (one reason to change). Thread, pool, queue, and lock handling lives in a few small places; domain classes do not know they run concurrently and can be tested alone.
- Example split: connection acceptance, request processing, scheduling policy, and shutdown policy are four jobs. A scheduler with one `schedule(task)` method holds the whole thread policy, so swapping raw threads for a pool changes one file.
- Limit the scope of shared data. Fewer places that touch it means fewer places to forget a guard, fewer duplicated guards, fewer places to search when it fails. Encapsulate shared state and expose operations, not fields.
- Prefer copies and immutable values. Hand each worker its own copy or a read-only snapshot, collect results, and merge in one place. Measure before assuming copies cost more than locking.
- Make workers independent. Partition input into subsets; each worker uses only its arguments and locals. A request handler with no shared fields cannot race.
- Shared resources still exist (connection pools, caches, files). Name them, and treat each as a design decision.

## Know your library
- Use the standard tools before hand-rolling: thread-safe collections, atomics, queues, executors or pools, futures/promises, semaphores, channels, concurrency-safe caches.
- Prefer composite operations the library provides (put-if-absent, compute, compare-and-set). A check followed by a write across two calls is a race even when each call is safe.
- Prefer non-blocking primitives for simple counters and flags; they update optimistically and retry on conflict instead of holding a lock.
- Know which common types are not safe to share: formatters, many parsers, DB connections and sessions, plain maps and lists, request-scoped objects. Check the docs.
- Use a pool or bounded worker set, not a thread or task per request. Unbounded creation exhausts memory and handles under load.
- Futures, promises, and tasks let work run and return a result; wait for the result at the point you need it.
- In async/await or event-loop code the same rules hold. A single thread removes preemption mid-statement, but any `await` is a point where other code runs. State read before an await may be stale after it. Keep invariant updates within one await-free stretch, or guard them (mutex, queue, single owner task).

## Recognize the standard shapes
- Producer-consumer: bounded queue between makers and takers. Decide what happens when full (block, drop, reject) and when empty. Use a library queue, not hand-made signaling.
- Readers-writers: many reads, rare writes. Naive priority starves one side. Choose deliberately (read-write lock, copy-on-write snapshot, versioned replace) and accept the trade-off.
- Dining philosophers: tasks needing several shared resources at once. The risk is deadlock, livelock, or starvation. See deadlock below.
- Most real problems are a variation of one of these. Name the shape in a comment or type name so the next reader knows what invariants to keep.

## Dependencies between synchronized calls
- Two individually safe calls are not safe together. "Is there more?" then "give me next" has a window between them; another caller can empty the source in that window and the second call fails, usually only at the last item.
- Prefer one call that does the whole job atomically: `takeNextOrNull()`, `putIfAbsent`, `compute`. Change the API to match how it is used concurrently.
- If a multi-call sequence is unavoidable, pick one:
  - Server-based locking (prefer): the owner exposes one method that locks, runs the sequence, unlocks. The policy lives in one place, clients cannot forget, and a single-threaded deployment can swap in an unlocked version.
  - Adapter: when you do not own the server, wrap it and expose the atomic operation.
  - Client-based locking (last resort): every caller locks the shared object across the whole sequence. One missed site breaks everything and is hard to find. Use only for third-party types you cannot wrap.
  - Tolerate the failure only if it is truly harmless, and say why in a comment.

## Small critical sections
- Guard only the shared read-modify-write. Do slow work (network, disk, parsing, logging) outside the lock; copy what you need under the lock, release it, then work.
- Big locks cause contention and hide the real invariant. Several tiny scattered locks cause missed guards. Aim for few, short, obvious ones.
- Never call unknown code (callbacks, overridable methods, user handlers) while holding a lock.
- Avoid calling one locked section from another. If you must, define an order (see deadlock).

## Shutdown and cancellation
- Design shutdown at the start; it takes longer than expected. Stuck states: a parent waits on a child that is blocked, or a consumer waits on a producer that already exited.
- Give every blocking wait a timeout or a cancellation path. Send a clear stop signal through the queue (a sentinel or closed channel) so consumers drain and exit.
- Join or await all workers with a bound; report any that do not finish.
- In async code: propagate cancellation, release resources in `finally` or the project's cleanup construct, and do not swallow cancellation errors. Do not leave fire-and-forget tasks whose failures nobody sees; hold the handle and await or log it.
- Test shutdown while work is in flight, not only when idle.

## Deadlock
All four conditions must hold. Break one:
- Mutual exclusion: use resources that allow shared use (atomics, immutable data, read-only), or have at least as many resources as competing tasks. Seldom fully possible.
- Lock and wait: acquire all or none. Try each resource without waiting; on failure release everything and retry (with backoff). Watch for starvation (one task never wins) and livelock (tasks retry in lockstep, burning CPU).
- No preemption: allow a requester to ask the holder to release, or let an overdue hold expire. Tricky to get right; use a library timeout.
- Circular wait: define one global order for acquiring resources and always follow it. Cheapest and most common fix. It fails when the second resource's identity depends on the first, and it may hold resources longer than needed.
- Example: one path takes a DB connection then a queue connection; another takes them in reverse. Under load with both pools exhausted, each side holds what the other needs. Fix by one agreed order.
- Do not debug with prints alone; they shift timing and hide the problem. Reason from the four conditions.
- Keep thread policy isolated so strategies can be swapped and tuned.

## Testing threaded code
- Tests cannot prove correctness, but good ones cut risk. Write tests that can expose the race, run them often, and vary configuration and load.
- Treat spurious failures as threading bugs until disproved. A failure that disappears on rerun is evidence, not noise.
- Get non-concurrent logic working first, in plain testable units. Do not chase logic bugs and race bugs together.
- Make concurrent code pluggable: one thread or many, real or fake collaborators, fast or slow fakes, adjustable iterations. A scheduler interface with an inline implementation lets most tests run deterministically.
- Make it tunable: worker count and queue size configurable and measurable. Find the right balance by trial.
- Run with more threads or tasks than cores, many iterations (a loop in the tens of thousands is normal), and on every target platform and runtime. Schedulers differ.
- To expose a race, call the suspect operation from several workers many times, then assert an invariant (final count equals start plus calls). Add a failing-first test to prove the bug, then fix.
- Jiggle: insert hooks (random yield, short sleep) at risky points to shuffle ordering. Make hooks no-ops in production and active in tests. Failure after adding a jiggle means the code was already broken. Prefer an automated hook point to hand-edited sleeps. Use race detectors and sanitizers where the language has them.
- Fake time and use deterministic schedulers or virtual clocks for async tests instead of real sleeps.

## Checks
- Is the concurrency policy (what runs in parallel, pool size, queue, shutdown) in one named place, separate from domain logic?
- Is shared mutable state minimized, encapsulated, and guarded at every access, or replaced by copies or immutable values?
- Did you use a library primitive (concurrent collection, atomic, executor, queue) instead of hand-made locking?
- Is any check-then-act or read-modify-write spread across calls or awaits without being atomic?
- Are locks held only around the shared update, with no slow work or foreign callbacks inside?
- Is lock or resource acquisition ordered consistently, with timeouts where waits can block forever?
- Do shutdown and cancellation work with in-flight work, and are background tasks tracked?
- Is the non-threaded logic tested alone, and does a stress test (many workers, many iterations) cover the shared part?
- Did you treat any intermittent failure as a real bug?

Source: adapted from Robert C. Martin, *Clean Code* ch. 13 and Appendix A (Brett L. Schuchert).
