---
slug: user-management
summary: "Centralized list, search, and lifecycle management of platform users from a single admin surface."
category: "Identity & Access"
tags: [users, accounts, identity, admin, lifecycle]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: User Management

## Identity

- **Slug:** `user-management`
- **Category:** Identity & Access
- **Tags:** users, accounts, identity, admin, lifecycle
- **One-line purpose:** Centralized list, search, and lifecycle management of platform users from a single admin surface.

---

## What this module provides

- Paginated, sortable, filterable list of all users in the platform
  - Sort by: name, email, signup date, last login, role, status
  - Filter by: status (active / pending / deactivated / locked / deleted), role, signup source, last-login window (today / 7d / 30d / 90d+ / never), email-verified state, MFA-enabled state
  - Full-text search across: name, email, phone, internal ID
  - Saved views per admin (e.g., "stale accounts", "unverified > 7 days")
- Per-user detail view
  - Profile (name, email, phone, avatar, timezone, locale, preferred contact channel)
  - Roles and explicit permission overrides
  - Login history (timestamp, IP, user agent, location, success/failure)
  - Recent activity feed (sourced from `audit-log`)
  - Linked entities (tenants, subscriptions, content authored, feedback submitted)
- Actions on a single user
  - Deactivate / reactivate
  - Lock account (temporary, with auto-unlock after configurable window)
  - Force password reset (sends reset link)
  - Force logout (revoke all active sessions)
  - Change role / permissions
  - Edit profile fields (admin override)
  - Resend verification email
  - Trigger MFA reset (admin-confirmed, audit-logged)
  - View as user → links to `impersonate` module if installed
  - Delete (with explicit confirmation, GDPR cascade)
  - Merge accounts (when two records represent the same person)
- Bulk actions
  - Export selection or full filtered set to CSV / JSON
  - Bulk deactivate
  - Bulk role change (with confirmation)
  - Bulk message (handed off to `marketing-campaigns` or `notifications` if installed)
- Lifecycle workflow: `pending → active → deactivated → deleted`
  - `active ↔ locked` is a transient sub-state, not a terminal state
- Last-login tracking
  - Timestamp, source IP, device fingerprint, geographic hint
  - Configurable retention window
- Self-service hooks
  - End users can request their own data export (GDPR)
  - End users can request account deletion (triggers admin-review queue or auto-cascade per setting)

---

## Public surface

None, this module is admin-only. End-user profile editing lives in a separate `user-profile` module (not yet in this library). End-user account-deletion requests surface here as an admin-review queue.

---

## Admin surface

- Primary screen: paginated user table, default sort `last_login DESC`, all filters collapsible into a sidebar
- Selection checkboxes for bulk actions; bulk-action bar appears when any row is selected
- Inline quick actions per row (deactivate, impersonate, edit), guarded by role
- Detail view: opens as a drawer for quick scans, expandable to full-page view for deep work
- Empty state: only fires on truly empty platforms (e.g., immediately post-deployment), shows a "Invite your first user" CTA linking to `invitations`
- Loading state: skeleton rows
- Error states:
  - "Action failed" inline toast for single-action failures, with reason
  - For bulk failures, a partial-success report (X of Y succeeded, with downloadable failure log)

---

## Settings

- Toggle: allow end-user-initiated account deletion (default: off, admin review required)
- Toggle: require email verification before `active` status (default: on)
- Toggle: lock account after N failed login attempts (default: on, N=5)
- Configurable: session timeout (default: 30 days, range: 1 hour – 1 year)
- Configurable: max concurrent sessions per user (default: 5)
- Configurable: required signup fields (subset of: name, phone, organization, locale)
- Configurable: login-history retention window (default: 180 days)

---

## Roles & permissions

- **End user:** can view and edit their own profile (via separate `user-profile` module), request data export, request deletion
- **Admin:** full read/write on all users within their tenant scope
- **Super-admin / platform owner:** cross-tenant visibility
- **Read-only auditor role** (optional, introduced by this module): can view all users and login history but cannot mutate
- **Last-admin protection:** the only remaining admin in a tenant cannot be deactivated, demoted, or deleted, system blocks the action with a clear error

---

## Platform interactions

### Events emitted
- `user.created`, fired on successful signup or admin creation. Payload includes user ID, email, signup source.
- `user.activated`, fired when a `pending` user becomes `active` (typically after email verification).
- `user.deactivated`, fired on admin-initiated or self-initiated deactivation.
- `user.reactivated`, fired when a `deactivated` user is restored.
- `user.locked`, fired when account is auto-locked (failed login threshold) or admin-locked.
- `user.unlocked`, fired on auto-unlock or admin unlock.
- `user.role_changed`, payload includes old role(s), new role(s), actor.
- `user.deleted`, fired on hard delete (immediately after GDPR cascade).
- `user.login`, fired on every successful login. Payload includes timestamp, IP, device.
- `user.login_failed`, fired on failed login attempt.
- `user.password_reset_requested` / `user.password_reset_completed`
- `user.merged`, payload includes surviving user ID, absorbed user ID.

### Events consumed
- `invitation.accepted` (from `invitations`), auto-creates the user record from the accepted invitation, copies pre-assigned role.
- `subscription.created` / `subscription.cancelled` (from `subscribers`), updates the user's effective plan / tier indicator.
- `tenant.user_added` / `tenant.user_removed` (from `tenant-management`), updates the user's tenant memberships.

### Hard dependencies
- An authentication mechanism must exist in the project (this module does not implement auth itself, it manages the records that auth operates on).

### Soft dependencies
- `audit-log`, without it, the "Recent activity" tab is sparse and admin actions are not forensically queryable.
- `impersonate`, without it, the "View as user" action is absent.
- `invitations`, without it, all users must be created directly (no invite flow).
- `tenant-management`, without it, the platform is implicitly single-tenant.
- `marketing-campaigns` / `notifications`, without them, bulk-message and lifecycle emails are absent.

### Shared entities
- Owns the `user` entity. Every other module references users by ID; only this module mutates the canonical record.

---

## Considerations & edge cases

### Other considerations

- **GDPR right-to-deletion:** define cascade behavior per integrating project, hard-delete vs. anonymize-in-place vs. soft-delete-with-retention-window. The MODULE describes all three; the project picks at integration.
- **Audit immutability:** entries in `audit-log` referencing a deleted user must survive the deletion (typically by storing a snapshot of identifying fields at event time, then nulling the foreign-key reference).
- **Last-admin protection** as called out above.
- **Email collision on re-signup:** when a deleted user's email is used in a new signup, decide whether to block, prompt, or allow as a new record.
- **Account merge semantics:** which fields win, which lose, what happens to events emitted by both pre-merge identities, how `audit-log` references resolve.
- **Stale account purge:** policy for `pending` users who never verify (default: 30-day auto-delete with reminder at day 7).
- **Search enumeration attacks:** rate-limit the search endpoint; never expose email-existence checks via timing.
- **Privacy of login history:** IP and device fingerprint are PII in some jurisdictions; respect the configured retention window.
- **Impersonation safety:** every impersonation session is audit-logged and time-boxed (see `impersonate`).
- **Bulk action throttling:** bulk operations on > 1000 users should queue and run asynchronously, with progress UI.
- **Multi-tenant isolation:** admin in tenant A must not see users from tenant B; verified at the query layer, not just the UI.

---

## Configuration variables

- **Auth provider**, which system the project uses for password / OAuth / SSO. This module is auth-agnostic.
- **Mailer provider**, for verification, password reset, deactivation notice, etc.
- **Tenant resolution strategy**, how the module decides which tenant a request belongs to (subdomain, path prefix, header, claim).
- **PII handling policy**, which jurisdiction's rules apply (GDPR, CCPA, PIPEDA, etc.).
- **Default role assigned to self-signups** (when invitations are not used).
- **Login-history backing store**, same DB or separate (volume can be large).

---

## Out of scope

- Authentication itself (login flow, password hashing, OAuth dance, SSO), separate concern, separate module.
- Authorization / role definitions, this module references roles but does not define what each role can do.
- End-user-facing profile editing UI, separate `user-profile` module.
- Billing, plans, subscriptions, see `subscribers`.
- Impersonation mechanics, see `impersonate`.
- Email delivery, this module emits events; `marketing-campaigns` or a transactional mailer handles delivery.
- Two-factor authentication setup flow, handled by the auth provider; this module only surfaces and resets MFA state.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Which auth provider does the project use (a hosted identity provider, a managed backend platform's auth service, or custom)? This determines how this module integrates for password resets, session revocation, and MFA reset.
2. Is the project single-tenant or multi-tenant? If multi-tenant, what's the tenant resolution strategy (subdomain, path prefix, header, JWT claim)?
3. What's the GDPR/CCPA posture for user deletion, hard delete, anonymize-in-place, or soft delete with retention window?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
