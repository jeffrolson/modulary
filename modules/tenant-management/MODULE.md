---
slug: tenant-management
summary: "The unit of multi-tenancy, manages organizations, workspaces, or communities that own users, content, billing, and configuration."
category: "Tenancy & Partners"
tags: [multi-tenant, organizations, workspaces, isolation, b2b]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Tenant Management

## Identity

- **Slug:** `tenant-management`
- **Category:** Tenancy & Partners
- **Tags:** multi-tenant, organizations, workspaces, isolation, b2b
- **One-line purpose:** The unit of multi-tenancy, manages organizations, workspaces, or communities that own users, content, billing, and configuration.

---

## What this module provides

- Tenant list (admin)
  - Sort by: name, creation date, plan, status, MAU, MRR (if `subscribers` paying mode), last activity
  - Filter by: status (trial / active / suspended / archived / deleted), plan, region, signup source, size band
  - Search by: tenant name, domain, primary contact email, internal ID
  - Saved views (e.g., "trials expiring this week", "suspended for non-payment")
- Tenant detail view
  - Profile (display name, legal name, primary contact, support contact, locale, timezone, currency)
  - Roster (admin users belonging to this tenant, linked to `user-management`)
  - Subscription state (linked to `subscribers` when in paying mode)
  - Usage metrics (active users, storage, API calls, feature-specific usage)
  - Configuration (per-tenant settings inherited from defaults, with overrides surfaced)
  - Custom branding (linked to `brand-studio` if installed)
  - Domain/subdomain assignments
  - Activity timeline (linked to `audit-log`)
  - Internal notes
- Tenant lifecycle states: `trial → active → suspended → archived → deleted`
  - `active ↔ suspended` is reversible (suspension for non-payment, ToS violation, manual hold)
  - `archived` is read-only retention for compliance windows
  - `deleted` is final and cascades per configured policy
- Actions on a tenant
  - Suspend / unsuspend (with reason, optional auto-notification)
  - Convert trial → active (manual override, or automatic on first payment)
  - Change plan / tier
  - Extend trial
  - Reassign primary contact / owner
  - Add or remove user from tenant roster
  - Force domain change
  - Export tenant data (full archive, GDPR-compliant)
  - Archive (move to cold state)
  - Delete (with explicit multi-step confirmation, cascade preview, mandatory reason)
  - Transfer ownership (between two existing admins)
- Bulk actions: export, bulk plan migration (with confirmation), bulk message handoff
- Cross-tenant operations (super-admin only)
  - Merge tenants (rare; full audit trail; data reconciliation preview)
  - Split tenant (rare; admin defines the split criteria)
  - Move user between tenants
- Tenant creation flows
  - Admin-created (super-admin manually provisions)
  - Self-serve signup (public form → tenant + owner user in one transaction)
  - Invite-created (a tenant owner invites collaborators who then form their own tenant, rare pattern)
- Per-tenant settings inheritance
  - Platform defaults → tenant overrides → user preferences (where applicable)
  - Inheritance chain visible in admin UI for any setting

---

## Public surface

- Self-serve tenant signup page (configurable: enabled / invite-only / disabled)
- Tenant switcher in the application header (when a user belongs to multiple tenants)
- Tenant settings page (owner / admin role only)
- Tenant member management page (owner / admin role only)

---

## Admin surface

- Primary screen: paginated tenant table with column sort + filter sidebar
- Detail drawer or full-page view per tenant
- Inline quick actions: suspend, view-as (links to `impersonate`), export
- Empty state: "No tenants yet. Provision your first tenant" with CTA to creation flow
- Loading + error states (standard patterns)
- Cascade-preview modal for delete: shows count of users, content, subscriptions, audit events that will be affected, with explicit confirmation required

---

## Settings

- Toggle: allow self-serve tenant signup (default: off, invite-only is safer in B2B)
- Toggle: require domain verification before tenant becomes `active`
- Toggle: allow users to belong to multiple tenants (default: depends on platform shape)
- Configurable: trial length (days), with reminder schedule
- Configurable: grace period from `suspended` to `archived` (default: 30 days)
- Configurable: archive retention before final deletion (default: 90 days, range 30–2555 for compliance)
- Configurable: default tenant-level settings (passed to new tenants)
- Configurable: subdomain pattern (e.g., `{slug}.example.com`)
- Configurable: data residency region per tenant (when platform supports multi-region storage)

---

## Roles & permissions

- **Tenant owner:** full control over the tenant, billing, members, settings, deletion
- **Tenant admin:** all tenant operations except billing changes and deletion
- **Tenant member:** standard end-user access scoped to the tenant
- **Platform owner / super-admin:** cross-tenant visibility and cross-tenant operations
- **Read-only auditor:** can view tenants but not mutate

---

## Platform interactions

### Events emitted
- `tenant.created`, payload includes tenant ID, owner user ID, plan, signup source.
- `tenant.activated`, fired when a trial converts or domain is verified.
- `tenant.suspended` / `tenant.unsuspended`, payload includes reason, actor.
- `tenant.plan_changed`
- `tenant.owner_transferred`
- `tenant.user_added` / `tenant.user_removed`, consumed by `user-management`.
- `tenant.archived`
- `tenant.deleted`, fires after cascade.
- `tenant.settings_changed`, payload includes diff.

### Events consumed
- `subscription.cancelled` (from `subscribers`), may auto-suspend the tenant after grace period.
- `subscription.activated`, may auto-convert trial → active.
- `user.deleted` (from `user-management`), if the deleted user was the sole owner of any tenant, surface an admin alert (last-owner protection prevents the deletion outright if configured).

### Hard dependencies
- None, `tenant-management` is foundational. It's often the first module installed alongside `user-management` and `audit-log`.

### Soft dependencies
- `user-management`, strongly recommended; without it, the roster view is empty.
- `subscribers`, without it, no plan/billing context per tenant.
- `audit-log`, without it, the tenant activity timeline is sparse.
- `brand-studio`, without it, per-tenant branding is unavailable.
- `engagement-analytics`, without it, the usage metrics tab is missing.

### Shared entities
- Owns the `tenant` entity. Every multi-tenant module references tenants by ID.

---

## Considerations & edge cases

### Other considerations

- **The retrofit trap:** adding multi-tenancy to a single-tenant codebase is famously expensive (~3–10x compared to building it in from day one). If there's any chance the platform serves multiple organizations, install this module first.
- **Query-layer isolation:** tenant boundary must be enforced at the data layer, not just the UI. Every query joins or filters by tenant_id. Tested via deliberate cross-tenant access attempts.
- **Last-owner protection:** the only remaining owner of a tenant cannot remove themselves; transfer-then-leave is the supported pattern.
- **Subdomain/domain collisions:** namespace collisions during self-signup; reserved-name list; vanity-domain DNS verification.
- **Trial expiry policy:** convert to read-only? Suspend? Delete? Each integrating project picks; module supports all three with configurable grace.
- **GDPR data export:** full archive must include all tenant-owned data across all modules, coordinated by this module via event broadcast.
- **Tenant deletion cascade order:** subscribers → content → users → audit-log references → final tenant record. Order matters to preserve referential integrity in audit-log entries.
- **Cross-tenant data leakage in shared resources:** shared caches, full-text search indexes, ML embeddings, all need tenant-tagged keys.
- **Plan-tier feature gating:** the tenant's plan determines which features are accessible; this module exposes the plan but does not enforce gates (each feature module checks).
- **Backup & restore granularity:** restoring a single tenant from a backup without restoring the whole platform, non-trivial; consider before claiming the capability.
- **Locale and currency per tenant:** for global B2B platforms, each tenant likely has its own locale and currency; defaults inherited from platform but override at tenant level.

---

## Configuration variables

- **Identity provider**, where this module gets user identity from (auth provider)
- **Subdomain pattern**, `{slug}.example.com` or path-based `/t/{slug}/` or custom-domain mode
- **Mailer provider**, for tenant lifecycle emails (welcome, suspension notice, trial-ending)
- **Plan catalog source**, `subscribers` module or static config
- **Data residency model**, single region / per-tenant region / per-tenant data classification

---

## Out of scope

- Authentication / login flow, owned by the auth provider.
- The actual subscription / billing logic, owned by `subscribers`.
- Per-tenant feature flags, separate concern; this module exposes the plan, the gating happens in each feature module.
- Tenant-level analytics dashboards, surfaced by `engagement-analytics`.
- The marketing site / public landing page, separate concern.
- White-label custom domain DNS automation, usually delegated to a custom-domain provisioning service or a dedicated module.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. What's the tenant identification strategy, subdomain (`{slug}.example.com`), path prefix (`/t/{slug}/`), custom domain mode, or header-based?
2. Single region or multi-region data residency at v1?
3. Should users be allowed to belong to multiple tenants?
4. What lifecycle policy applies to expired trials, convert to read-only, suspend, or delete after grace period?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
