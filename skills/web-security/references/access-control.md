# Access control and business logic

Read when adding or changing any endpoint, query, resolver, page, background job, or admin feature that reads or changes data that belongs to someone; when adding roles, tenants, sharing, or invitations; and when building multi-step flows involving money, inventory, quotas, or approvals. Broken access control is the top web risk (OWASP Top 10:2025 A01, which now also includes SSRF; OWASP API Top 10 2023 API1, API3, API5, API6). Standards: ASVS 5.0 V8 (Authorization) and V2 (Validation and Business Logic); CWE-284, CWE-639, CWE-862, CWE-863, CWE-915.

## Principles

- **Deny by default.** Every route, handler, resolver, and message consumer requires an explicit authorization decision. Unannotated endpoints fail closed. Public endpoints are marked public on purpose.
- **Enforce on the server, at the resource.** Hidden buttons, disabled fields, client-side route guards, and unlisted URLs are not controls. Attackers call your API directly.
- **Check on every request, for the specific object.** Authenticating the user is not authorizing the action on this record.
- **Centralize the policy.** One authorization layer or library (policy objects, Pundit/CanCanCan, Django permissions, Spring Security method security, CASL, Oso, Cerbos, OpenFGA, Cedar) invoked consistently, so rules are reviewable and testable. Scattered `if user.role == "admin"` checks drift.
- **Least privilege** for users, service accounts, database roles, cloud IAM, and API keys. The app's database user cannot drop tables or read other apps' schemas.
- **Do not rely on edge middleware alone.** Framework middleware and gateways can be bypassed (the 2025 Next.js `x-middleware-subrequest` bypass, CVE-2025-29927, skipped middleware-only auth). Use middleware (renamed `proxy` in Next.js 16) only for coarse checks, and enforce authorization in the data access layer or handler.

## Object-level authorization (IDOR / BOLA)

The most common critical API bug: `GET /api/invoices/1043` returns invoice 1043 to any logged-in user.

- Scope every query by the caller: `Invoice.where(id: params[:id], account_id: current_account.id)` rather than `Invoice.find(params[:id])` followed by nothing. For multi-tenant apps, apply the tenant filter in one place (repository layer, ORM default scope, or Postgres row-level security) so a forgotten filter is impossible rather than unlikely.
- Return 404 for objects the caller may not see, so existence does not leak; return 403 when the caller can know the object exists.
- Random identifiers (UUIDs) slow enumeration but are not authorization. IDs leak through URLs, logs, and shared links.
- Check related objects too: when a request references `project_id` and `file_id`, verify the file belongs to the project and the caller can act on both.
- Apply the same checks in GraphQL resolvers (field level and node lookups by global ID), batch endpoints, exports, search results, websocket subscriptions, file downloads, and signed URL generation.

## Function-level authorization (BFLA)

- Admin and internal functions require role checks on the server, not just a separate URL prefix. Test every admin endpoint with a normal user's session and with no session.
- HTTP method matters: authorization on `GET /users/1` does not imply authorization on `DELETE /users/1` or `PATCH`. Check per method.
- Internal admin consoles, support tools, feature flag panels, and debug endpoints (`/actuator`, `/debug`, `/__admin`, GraphiQL, Swagger UI with live credentials) stay off the public internet or behind SSO with MFA, and are inventoried.

## Property-level authorization and mass assignment

- Bind request bodies to explicit allowlisted input types or DTOs, never directly to ORM models. Otherwise a user sends `"role": "admin"`, `"is_verified": true`, `"account_id": 7`, or `"price": 0`.
- Use framework allowlists (Rails strong parameters, Django forms/serializers with explicit `fields`, Pydantic models, Zod schemas with `.strict()`, `[Bind]` or separate input models in .NET, Jackson DTOs) and reject unknown fields.
- Filter output per caller as well: serialize through a response schema, never `return user` (which leaks password hashes, MFA secrets, internal flags, and other users' personal data).

## Multi-tenancy

- Derive the tenant from the authenticated identity, never from a request parameter or subdomain alone.
- Isolate data stores per tenant when the risk justifies it; otherwise enforce tenant filters centrally (row-level security, ORM scoping) and test cross-tenant access explicitly.
- Background jobs, caches, search indexes, and object storage keys include the tenant; cache keys missing the tenant serve one tenant's data to another.

## Business logic

Logic flaws pass every scanner because each request is individually valid.

- Write down the invariants of the flow (a coupon applies once, a balance never goes negative, a step cannot be skipped, an order total is computed server-side) and enforce them on the server at the point of commit.
- Never trust client-computed prices, totals, discounts, quantities, or state transitions. Recompute.
- Enforce step order in multi-step flows (checkout, onboarding, MFA) with server-side state; requesting step 3 directly must fail.
- Validate ranges and signs: negative quantities, zero amounts, huge values, currency mismatches, rounding.
- **Race conditions:** limit-once actions (redeem gift card, withdraw, vote, invite acceptance) fail under concurrent requests unless protected. Attackers send many requests within the same instant (single-packet attacks over HTTP/2). Use database constraints (unique indexes), atomic conditional updates (`UPDATE ... SET balance = balance - :amt WHERE id = :id AND balance >= :amt`), row locks (`SELECT ... FOR UPDATE`), or idempotency keys. Test with concurrent requests.
- Protect sensitive business flows from automation (API6:2023): purchase of limited stock, sign-up, referral credits, and review posting need per-user limits, bot detection, and anomaly monitoring.
- Workflow and approval systems: the person who creates a change cannot approve it (separation of duties) when that matters.

## Sharing, invitations, and links

- Share links and invitation tokens are bearer credentials: CSPRNG, scoped to one resource and role, expiring, revocable, and logged.
- Pre-signed object storage URLs: short expiry, single object, correct `Content-Disposition`.
- Invitations bind to the invited email after verification; accepting an invitation does not grant more than the inviter could grant.

## Review checks

- For each new or changed endpoint, state who may call it and on which objects, and show where that check lives.
- Write authorization tests as a matrix: each role (anonymous, user A, user B in the same tenant, user in another tenant, admin) against each endpoint and method, asserting allowed and denied outcomes. Denied cases are the important ones.
- Grep for direct lookups by ID without scoping (`findById`, `get_object_or_404(Model, pk=`, `.find(params[:id])`) and for model binding of request bodies.
