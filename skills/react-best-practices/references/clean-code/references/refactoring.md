# Refactoring

Load when a change makes you want to restructure code, when a design stops absorbing new cases, when you inherit untested or someone else's code, or when you must decide how much cleanup a feature change should include.

## Why a mess costs more than cleaning

- A mess slows every later change, including yours today. Each edit needs the tangle understood first, and each edit adds to it.
- "Clean it up later" rarely happens. If the cleanup is small and in code you are touching, do it now.
- Speed pressure is not a reason to leave a mess. The mess slows the current task before it ships.
- A full rewrite is a trap. The old system keeps changing while the new one catches up, the new one must match every quirk, and it ends up messy too. Prefer many small, tested improvements to the live code.
- Do not blame the schedule or the requirements for code you wrote. State the tradeoff to the user instead of silently shipping the mess.

## What clean means in practice

Use these as properties to check, not slogans:
- It does one thing and does it plainly. Intent is visible; a bug has nowhere to hide.
- Someone other than the author can read and change it.
- It has tests. Code without tests is not clean however tidy it looks.
- Names mean what they say. There is one way to do one thing.
- No duplication. Each design idea is expressed once. Few entities.
- Dependencies are few and explicit. The public surface is small.
- Error handling is complete and follows one strategy.
- Each routine is roughly what you expected from its name.
- Nothing obvious is left to improve. It looks cared for.

## Method: make it work, then make it right

- Write the first version to get it working. Working code with unclear structure is a draft, not the end.
- Never leave a draft as the final state. Understanding why it works is part of done: refactor until the logic is plain.
- Refactor in many tiny steps. Do not mix a refactor with a behavior change in the same step.
- The tests pass after every step. If a step turns tests red and the cause is not obvious, undo that step and take a smaller one.
- Prefer incremental change over a big-bang rewrite. Keep the system running throughout.
- Expect to rename several times. Names settle as you learn what the thing is.
- When you split along one line of abstraction, new lines usually appear. Keep going until the levels are clean.

## When to stop and refactor

- Adding one new type, option, or case needed edits in many places: the design has stopped scaling. Stop adding branches.
- Pause the feature. Refactor so the new case needs one change, then add the case.
- Signs: a growing if or switch on the same code in several files, a class that gains a field and a branch per feature, a function whose name no longer covers what it does, a parameter list that grew by another option.
- Ask what concept is missing. A new class, a data table, or a small type often makes later additions local.
- Do the structural step on its own, with tests green, before the behavior step.
- Decide with a budget: if the refactor is larger than the feature, tell the user and propose it as a separate change.

## Loop for refactoring under tests

1. State the goal in one line (for example: "new payment type needs a single new class").
2. Run the full relevant tests. Record the baseline. If they fail before you start, stop and say so.
3. If coverage of the area is missing, write characterization tests first (see below).
4. Pick one small move: rename, extract function, move to the owning type, inline, delete dead code, replace a magic value, split a parameter.
5. Make exactly that move. No behavior change.
6. Run the tests. Green: continue. Red: revert the step, or fix it if the cause is clear and tiny.
7. Re-read the result. If it exposes the next obvious move, go to step 4.
8. Delete what the move orphaned: unused helpers, parameters, imports, comments that describe the old shape.
9. Run the whole suite, the type check, and the linter. Review the diff as if someone else wrote it.
10. Stop when the goal holds. Do not chase unrelated improvements.

Order of moves that works well: delete dead code and stale comments, rename for meaning, extract to one level of abstraction, move code to its owner, remove duplication, then reshape structure.

## Legacy or untested code

- Get coverage before you change structure. Run the tests with a coverage tool and read the gaps in the area you will touch.
- Write tests that pin current behavior, bugs included, for the paths you will change. Name a surprising case as such, and keep a suspected bug as a skipped or flagged test until the user decides.
- Cover the trivial cases too. They are cheap and document the contract.
- Probe boundaries: empty, single, off-by-one, extremes, odd inputs. Bugs sit there.
- A failing test that shows a real bug is a finding. Fix it as its own step, or report it, before refactoring around it.
- Check callers before deleting or changing signatures. Search for usages; tools and tests can miss dynamic ones.
- Commented-out tests mean someone doubted the behavior. Decide: make it pass, delete it, or leave a skipped test with the question stated.

## Reviewing and improving someone else's code

- Critique the code, not the author. State what you changed and why, in a line each.
- Assume the author had reasons. Check history and tests before calling a decision wrong.
- Get tests passing first, then improve. A reviewer's rewrite that changes behavior is a new risk.
- Leave the code better than you found it, and also leave it readable by the author.
- If a large change is warranted, propose it first. Do not slip a redesign into an unrelated diff.

## Move things to where they belong

- Dead code and needless comments: delete them. History is in version control.
- Constants, enums, and helpers used by many types: move them out of the one that happens to host them.
- A type nested in another that nobody else needs: leave it. A public type used widely: give it its own module.
- An abstract rule belongs on the general type, a detail on the specific one. Inheritance direction should match dependency direction.
- Duplicate logic across siblings: lift it to the owner, with a template or strategy when the algorithms differ in a few steps.
- One name for one idea across the module. Rename, do not wrap.
- Replace integer or string codes for categories with enums or types that carry behavior.
- Keep moves behavior-preserving, then reorder the file so abstract and high-level parts come first.

## Scope inside a feature change

- Default: clean only code you touch or must read to make the change. The size of the cleanup follows the size of the change.
- Small fixes always fit: rename a misleading name, remove a duplicated line, extract one function, delete a dead branch you saw.
- Unrelated debt: note it in your report; do not fix it unless asked.
- Keep refactor edits separable from behavior edits (separate commit or clearly separate hunks) when the project allows, so a reviewer can verify each.
- If the user asked for a cleanup or refactor, the scope is what they named, widened only to what the tests and the callers force.
- Match the project's conventions and domain words. A local style beats a rule from this guide.
- Do not widen public API, move files, or reformat whole files unless requested. Large diffs hide real changes.

## Checks

- Were tests green before I started, and after every step?
- Did I add characterization tests before changing untested code?
- Did I keep behavior changes and refactor steps apart?
- Did the new case need one change, or did I add one more branch to a growing switch?
- Did I delete what my change orphaned (helpers, params, imports, comments)?
- Is the cleanup limited to code I touched or the user named?
- Did I note unrelated debt instead of fixing it?
- Did I search for callers before changing a signature or deleting code?
- Does the diff read as one improvement, not several mixed ones?

Source: adapted from Robert C. Martin, *Clean Code* ch. 1 and ch. 14 to 16.
