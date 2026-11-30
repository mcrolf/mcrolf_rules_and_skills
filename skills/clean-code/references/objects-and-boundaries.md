# Objects, Data, and Boundaries

Load when you are designing or changing a type that holds data, adding a call chain through several objects, wrapping or calling a third-party library or external service, or integrating with code that is not written yet.

## Data abstraction

- Private fields exist so nobody depends on them and you can change the representation freely. Adding a getter and setter for every field throws that freedom away. Hiding is about abstraction, not about putting functions between callers and variables.
- Expose the essence of the data in abstract terms. `percentFuelRemaining()` beats a tank capacity plus a gallons reading: the caller cannot tell how it is stored.
- Methods can carry an access policy that fields cannot. A point that reads x and y separately but sets them together in one atomic call enforces a rule.
- Think about the best representation of what the object holds before writing accessors. The worst option is to add them reflexively.
- A small immutable value with no invariant (a point, a range) may expose its fields. Where a framework demands accessors on plain data (bean style), they add no encapsulation; do not mistake them for it.

## Data structures vs objects

Opposites, and each makes a different change cheap.

- Data structures expose data and have no meaningful behavior. Objects hide data behind abstractions and expose behavior.
- Procedural code (functions over plain data) makes new functions easy: no existing type changes. It makes new data types hard: every function must change.
- Object code makes new types easy: no existing function changes. It makes new functions hard: every type must change.
- Pick by the change you expect in that part of the system. Many new kinds, few operations: objects and polymorphism. Few kinds, many new operations: data plus functions. Everything-is-an-object is a myth.
- Modern form of the procedural side: a tagged union or enum with functions that match on it (syntax trees, protocol messages, event types). Use exhaustive matching so a new variant breaks the build. This is contested ground, so weigh it per module.
- Warning sign (my judgment, not the book's): the same tag switched on in many functions while the set of kinds keeps growing. Move toward polymorphism, or centralize the switch in one factory.

## Law of Demeter and train wrecks

- A method may call methods on: its own type, objects it creates, objects passed in, and objects held in its fields. It should not call methods on what those calls return. Talk to friends, not strangers.
- A chain like `ctx.options().scratchDir().absolutePath()` is a train wreck (G36). The caller learns the navigation map of the system, so inserting a layer later breaks every chain. Ask the immediate collaborator for what you need.
- Splitting the chain into local variables does not fix it; the caller still knows the same structure.
- Whether it violates Demeter depends on what the pieces are. If they are objects, the chain exposes hidden structure. If they are plain data structures, they expose structure by design and Demeter does not apply (`ctx.options.scratchDir.path` on records is fine). Accessor-laden data classes blur the line, which is why mixing styles confuses.
- Fluent builders and iterator pipelines return the same or a new value of the same kind, so they are not the target.

## Hiding structure

- If the pieces are objects, do not navigate through them. Tell the object to act instead of asking for internals.
- Ask what the caller wants the inner value for. It wanted a scratch file, so give the owner `createScratchFileStream(name)`.
- Two bad fixes: a getter chain moved into one long-named method (it breeds one method per path) and a method returning a data structure to navigate. Neither is better than answering the real question.
- Mixed levels of detail (path strings, slashes, extensions, file objects) in business code (G34, G6) usually signal that the work belongs inside the owner.

## Hybrids

- A hybrid does real work and also exposes its fields or all its accessors. It is hard to add functions and hard to add types: the worst of both. It means the author was unsure whether protection is needed from new functions or from new types.
- Decide: an object (private state, behavior, invariants) or a data structure (fields, no logic). Split when needed.

## DTOs and active records

- A DTO is a data structure with no behavior: rows, request bodies, parsed messages. It is often the first stage that converts raw data into the application's objects.
- A bean (private fields, getter and setter each) gives pseudo-encapsulation and little else. Prefer a plain record or struct where the language has one.
- An active record is a DTO with navigation (`save`, `find`), usually mapped from a table. Do not put business rules in it; that makes a hybrid. Treat it as data, and put rules in separate objects that hide it.
- Where the framework or project fixes a rich-model pattern, follow it and say so if that drives the design.

## Third-party code

- Providers want broad use; callers want a narrow interface for their need. A `Map` offers `clear` to every recipient and does not constrain element types, and callers cast on every read.
- Do not pass a boundary type around. Keep it inside the class or small family that uses it, and do not accept or return it in public APIs.
- Wrap it in a type of your own with tailored operations (`Sensors.byId`). The wrapper hides casts and generics, can enforce rules, and means a change to the vendor type touches one place.
- Not every use of a standard type needs wrapping. The advice is about not spreading boundary interfaces, not about boxing everything.
- Translate vendor types, errors, and units into project types at the edge. Do not return a raw vendor response upward.

## Learning tests

- Testing third-party code is not your job, but pinning what you use is in your interest.
- Learning and integrating at once is doubly hard. Learn the API with small tests that call it the way you will, as controlled experiments on your understanding. Do this before wiring it into production code.
- The tests cost nothing extra (you had to learn it anyway) and pay later: run them on each new release to see what changed in behavior.
- Keep them as outbound boundary tests that exercise the API as production does, so migration is not feared and you do not stay on an old version out of dread.
- When the tests show a surprise (an unconfigured default, a needed setup call), encode that knowledge in your wrapper.

## Code that does not exist yet

- When the other side is undefined or owned by someone else, do not block and do not guess its API. Work up to the boundary.
- Write the interface you wish you had, in your own terms and under your control (`transmit(frequency, stream)`). Client code stays readable and focused.
- When the real API appears, write an adapter between your interface and it. One place changes when the API evolves.
- The interface is also a seam for tests: use a fake. Add boundary tests once the real API exists.

## Clean boundaries

- Change happens at boundaries. Code there needs clear separation and tests that state expectations.
- Few places refer to third-party particulars. Depend on what you control, not on what could control you.
- Use a wrapper or an adapter. Either way your code reads in its own terms and has fewer maintenance points.

## Checks

- Does each new type hide its representation, or do callers see every field via accessors?
- Is each type an object or a data structure, not a hybrid?
- Did I pick object or procedural style by the change I expect (new kinds vs new operations)?
- Any chain into another object's internals (G36)? Can the owner answer the real question?
- Do I tell objects to act, instead of fetching data to act on it?
- Do business rules live outside DTOs and active records?
- Do vendor types, errors, and raw payloads stop at one wrapper or adapter?
- Does a boundary type escape through a public signature?
- Is there a test pinning the vendor behavior I rely on?
- For a missing dependency, did I define the interface I want and fake it?

Source: adapted from Robert C. Martin, *Clean Code* ch. 6 and 8 (G34, G36).
