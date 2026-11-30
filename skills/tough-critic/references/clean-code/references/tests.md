# Tests

Load when you add or change behavior, fix a bug, face a vague requirement, decide what kind of test a check should be, write or refactor test code, or are tempted to skip, loosen, or delete a failing test.

Project conventions (framework, layout, naming, existing helpers) win over anything here. Name the conflict when it changes the result.

## When to write the test first

- Write the failing test first when the expected behavior can be stated before the code exists: a new function with a clear contract, a bug with a reproduction, a rule from an acceptance example. Run it and confirm it fails for the reason you expect, not from a typo or import error.
- The book's three laws: no production code without a failing test; no more test than needed to fail (a compile error counts); no more production code than needed to pass. The two streams grow together in cycles of seconds to a minute or so, so the code is always nearly runnable.
- Why the book insists: certainty (run the suite, ship on green), fewer defects, courage to clean code because breakage shows at once, tests as executable usage examples for every object and function, and design pressure (code you must test first has to be isolated from its neighbors, so it ends up decoupled).
- The book's strongest claim: tests written after the fact are defensive and tend to be weaker, because the author already knows how the problem was solved; tests written first probe the requirement. Treat this as a real risk when you test your own fresh code: ask what the code should do, not what it does.
- Contested: the book calls the debate over, and treats tests-after as inferior. Many experienced engineers still write tests just after the code, or spike first, and ship well. The book itself concedes that TDD is not a religion or a guarantee (you can write bad code and bad tests test-first) and that in rare cases the laws are impractical or do more harm than good. Practical rule: test-first for bugs and for logic with a clear contract. For exploratory or UI-shaped work, spike, then rebuild or cover it under tests before you finish. Never finish with changed behavior unverified.
- A test written after the code must still be able to fail: break the code once, or revert the fix, and watch it go red.
- Do not mirror the implementation. Assert what a caller can observe, not which private helpers ran.

## Pin a bug

1. Reproduce it as the smallest failing test at the lowest layer that can show it.
2. Confirm it fails with the symptom the report describes.
3. Fix the cause, not the symptom. The test goes green.
4. Keep the test. Its name states the rule that was broken, not the ticket number.
5. Look for sibling cases near the defect (T6). Bugs cluster: test the neighbors (other boundaries, other callers of the same code path) and look at which cases fail together for a pattern (T7).

## Never turn red into green by cheating

- A failing test means the code, the test, or the requirement is wrong. Find out which before touching anything.
- Do not weaken an assertion, widen a tolerance, add a retry, add a sleep, mock away the thing under test, delete the test, or mark it skipped just to get green. If the test is truly wrong, change it deliberately and say why in your report.
- A changed expectation needs a reason from the requirement, not from the new output. "The code now returns X" is not a reason.
- A skipped or quarantined test carries a message naming the open question and the person or issue that owns it (T4). An ignored test is a question about an ambiguity, so ask it.
- A flaky test is a bug in the test or the code (shared state, time, ordering, a race). Find the cause. Do not rerun until green.
- Report any test you could not run, and any failure you saw but did not cause.

## Ambiguous requirement: make it an example

Requirements are hard to communicate; people on both sides think they agree and leave with different pictures. The book's cure is the automated acceptance test: a concrete, executable statement, agreed by stakeholders and programmers, of when a requirement is done.

1. Restate the requirement as one or two concrete examples: given this situation, when this happens, then this exact result. Use real values and the project's domain terms.
2. Hunt for the hidden assumption. Ask what is stored, for how long, under what name, when it is created, what happens the second time, what happens when it already exists. The book's example: "back up the log" meant the whole history to the customer and only last night's file to the developer. An ambiguity usually marks a disagreement or an unstated assumption.
3. Include at least one boundary and one failure example. These are where readings diverge.
4. Show the examples to the user and get a yes before building. Ask only the question the examples leave open.
5. Once confirmed, the examples become the tests, at the acceptance or component level where the project has one, otherwise unit. "Done" has one meaning: code written, all tests pass, requirement accepted. When the agreed examples pass, you are done.
6. Do not invent a rule to fill a gap. If the user is unreachable, pick the narrowest reading, mark the assumption, and say so.
7. If an agreed example turns out awkward, over-complicated, or wrong once you implement it, negotiate: raise it with the user and propose a better one. Do not shrug and build exactly what a flawed test says, and do not quietly rewrite it. (The book's case: "always under two seconds" restated as a statistical bound the user accepted.)
8. Premature precision: do not demand exact detail early. Business people want a fixed picture before authorizing work, developers want one before estimating, and the picture changes once they see it run. Pin details late, just before you build, and expect the first running version to change the requirement. Estimates built on loose requirements are estimates, with error bars.

Who writes them and when: ideally stakeholders and QA, reviewed by developers. Business-side people tend to write the happy path (the value); QA tends to write unhappy paths, boundaries, and corner cases. If a developer must write them, a different developer than the one implementing the feature should. Write them late (days before the work), before implementation starts. The developer's job is to connect them to the system, watch them fail, then make them pass.

Acceptance tests and unit tests are not redundant. Unit tests are programmers' design documents for the lowest level; acceptance tests are the business's requirements, running through a coarser path. Both are documents first and tests second. Automate acceptance tests; running a manual script repeatedly costs far more than writing the executable one.

## Which layer does this check belong to

Pick the lowest layer that can fail for the reason you care about. The book's pyramid, bottom up:

- Unit: written by programmers, test-first, as the lowest-level spec. Aim for coverage in the 90s, and real coverage: tests that run code without asserting behavior do not count. Run in CI.
- Component: acceptance tests for the business rules of one component, with other components replaced by fakes or doubles. Readable by the business. Roughly half the system's coverage. They cover the happy path and obvious corner cases; most unhappy-path detail belongs to unit tests and is noise here.
- Integration: choreography and plumbing, not business rules: do the components connect and talk correctly. Few. Often slow, so run on a schedule (nightly) rather than every commit. Performance and throughput checks fit here.
- System: the whole assembled system. Roughly 10 percent. They check construction (wiring), not behavior, since behavior was settled lower. Run less often, as often as practical.
- Exploratory: humans poke the running system, unscripted, to find surprises; the goal is not coverage. In agent terms: run the app and try odd input. Each real finding becomes an automated test at the right lower layer.

Heuristics:
- A bug found at a high layer is pinned at the lowest layer that shows it.
- If a test needs a running server or a wait to check pure logic, extract the logic and test it directly.
- An inverted pyramid (many slow end-to-end checks) is a design smell: the code is hard to test below the UI.
- GUIs change for aesthetic reasons. Test business rules through an API just below the GUI, not through clicks. Where a UI test is unavoidable, select by stable id or name, not position, and keep UI tests few, with the business rules stubbed. Many fragile UI tests end up deleted.
- The goal is that QA and users find nothing. Treat each late defect as a missing test and a process gap, not just a fix.
- Keep CI green. A red build stops other work until fixed. Never take failing tests out of the build to get a green run.

## Keep tests clean

- Test code gets production-code care: names, no duplication, no dead helpers (G5). Dirty tests cost more to change than they save, and a team that stops maintaining them ends up deleting them. Without trusted tests, nobody dares refactor, and the design rots. Tests are what keep code flexible.
- Readability above all. A reader sees the scenario in seconds without decoding setup.
- Shape each body as build, operate, check (or given, when, then). Blank lines between the three parts.
- When setup or assertion noise hides the scenario, extract a domain test language: `anActiveMember()`, `submitOrder()`, `assertRejected(reason)`. It evolves by refactoring tests that got noisy, not by design up front.
- Helpers hide mechanics, not decisions. Keep the interesting input and the expected value visible in the test body. A helper has no hidden branches, loops, or its own assertions that surprise the reader.
- Dual standard: test code must be simple and clear, but it need not be as memory- or time-efficient as production code. Spending a few extra allocations for readability is fine. Compact encodings (a single state string, a table of cases) are fine when the legend is obvious and the failure message is readable.
- Table-driven or parameterized tests suit one rule across many inputs. Give each case a name that shows in the failure output.
- Prefer the project's existing fixture, builder, and helper style over a new one.

## One concept per test

- The book's "one assert per test" is a proxy. The rule is one concept per test: a failure points at one cause. Several asserts that describe one outcome (every field of the returned object) are fine. Unrelated checks in one test are not; split them.
- Name the test for the behavior: `rejects_expired_coupon`, not `test_coupon_3`. The name plus the failure message should tell a reader what broke.
- One test fails for one reason. If you cannot name the reason in one phrase, it has two.
- Avoid asserting incidental detail (exact full strings, ordering of unordered data, log text) unless that detail is the requirement.

## F.I.R.S.T.

- Fast: unit tests finish in milliseconds. Slow tests stop being run (T9). Keep the loop short enough that you run the suite after every small change.
- Independent: no test relies on another test's side effects, on run order, or on leftover files, rows, env vars, or globals. Each builds what it needs and cleans up. Run one test alone, and run them shuffled, to check.
- Repeatable: same result on your machine, in CI, offline, at any hour. Inject the clock, random source, and ids. Fake the network and filesystem at the boundary. No sleeps to "wait long enough"; step a fake clock or wait on a condition with a timeout.
- Self-validating: pass or fail from the code alone. No reading logs or eyeballing output.
- Timely: written with the change, not after the feature is "done" and the context is gone.

## Coverage and gaps

- Use the coverage tool to find untested branches, such as an unexercised catch or if body (T2). It shows gaps, not quality. An uncovered line is a question; a covered line is not an answer. Never chase a percentage with assertion-free tests.
- Do not skip trivial tests: they cost little and document a behavior (T3). Skip tests of the framework or language itself.
- A test suite should cover everything that could break. "Seems like enough" is not a measure (T1). Missing coverage on a changed branch means the work is not done.
- A coverage report on a failing test often shows which code the passing tests never reach, a clue to the cause (T8).
- Look for what coverage cannot show: missing branches that were never written, absent error paths, absent boundaries (T1, T8).
- Test boundaries on purpose: empty, one, many, first, last, just inside, just outside, null/absent, max, negative, duplicate, unicode (T5).
- Test the failure path with the same care as the success path: the error type, the message context, and that no partial state remains.
- Tests that touch a third-party library at your boundary are learning tests: they pin the behavior you rely on and flag an upgrade that changes it.

## Concurrency, time, and network

- Control time: pass a clock. Never depend on `now`, timezone, or locale in an assertion.
- Control randomness and ids: seed or inject them.
- Network and disk in unit tests are a smell. Use a fake at your own port, and cover the real adapter with a small integration test.
- Async code: await completion or poll a condition with a deadline. A fixed sleep is a flaky test waiting to happen.

## Checks

- Did the behavior I changed get a test, or an existing test I confirmed covers it?
- Did a bug fix start with a test that failed for the reported reason?
- Did I confirm each new test can fail (saw it red, or broke the code once)?
- Did I leave every assertion, tolerance, and test at its original strength, with no skip, retry, or sleep added to reach green?
- Was a vague requirement turned into concrete examples and confirmed by the user (or my assumption stated)?
- Is each new check at the lowest layer that can fail for its reason?
- Does each test have one concept, a behavior name, and a visible build, operate, check shape?
- Does any test depend on order, shared state, wall-clock time, or the real network?
- Did I cover empty, one, boundary, and failure cases that the change can get wrong?
- Are the tests I touched as clean as the production code beside them?

Source: adapted from Robert C. Martin, *Clean Code* ch. 9 and ch. 17 (T1 to T9), and *The Clean Coder* ch. 5, 7, and 8.
