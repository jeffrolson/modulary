---
slug: impersonate
summary: "Admin 'view as user' capability for support and debugging, with time-boxed sessions, mandatory reason, full audit trail, and visible session banner."
category: "Identity & Access"
tags: [impersonation, view-as-user, support, debugging, audit]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Impersonate

## Identity

- **Slug:** `impersonate`
- **Category:** Identity & Access
- **Tags:** impersonation, view-as-user, support, debugging, audit
- **One-line purpose:** Admin "view as user" capability for support and debugging, with time-boxed sessions, mandatory reason, full audit trail, and visible session banner.

---

## What this module provides

- Start an impersonation session
  - Pick target user from search or `user-management` row action
  - Mandatory reason (free-text, ticket ID, or dropdown of preset categories)
  - Session duration (default and max from settings)
  - Mode selector: **read-only** (browse only) or **full** (can perform actions on behalf of user)
  - Confirmation modal before session starts
- Active session experience
  - Persistent banner at top of every page: "You are impersonating <user.email>, Reason: <reason>, Ends in: <countdown>, [End session]"
  - Banner color signals mode (yellow = read-only, red = full)
  - Session badge appears in user-visible artifacts the impersonator creates (so the impersonated user can later see "this was done by support, not by me")
  - Real-time clock counts down to auto-end
- End an impersonation session
  - Manual end button (always available in banner)
  - Auto-end when timer expires
  - Auto-end on logout
  - End-of-session summary (actions taken, pages visited, optional debrief note)
- Impersonation history (admin)
  - List of all past sessions, sortable / filterable by impersonator, target user, time range, reason category
  - Detail view: full action log, pages visited, files accessed, mutations made
- Action restrictions
  - Cannot impersonate a user with equal or higher permission level
  - Cannot impersonate other admins without explicit super-admin permission
  - Cannot chain impersonation (impersonator-of-impersonator blocked)
  - Configurable list of actions blocked even in full mode (e.g., delete own user record, change billing payment method)
- Notifications to the impersonated user
  - Configurable: notify-on-start, notify-on-end, notify-on-both, or silent
  - "You were impersonated by <admin>" email with reason and time window
  - Compliance-mode: notification cannot be disabled (regulatory requirement in some jurisdictions)

---

## Public surface

- The impersonated user may receive an email notification (per settings)
- The "your activity" view in `audit-log` (if installed) shows impersonation sessions in the user's own history

---

## Admin surface

- "Impersonate" action available on user rows / detail pages in `user-management` (the most common entry point)
- "Start impersonation session" form (when invoked outside `user-management`)
- Banner overlay during active session
- Past sessions list view
- Settings panel for impersonation policy

---

## Settings

- Configurable: default session duration (default: 30 minutes)
- Configurable: max session duration (default: 4 hours)
- Toggle: require ticket ID as reason (default: off)
- Toggle: allow full mode (default: on; some compliance regimes require read-only only)
- Toggle: notify impersonated user (start / end / both / silent / compliance-locked)
- Configurable: blocked actions list (always denied even in full mode)
- Configurable: which admin roles can impersonate
- Configurable: who can impersonate whom (matrix of impersonator role → impersonatable role)

---

## Roles & permissions

- **Admin (with impersonation permission):** can impersonate non-admin users
- **Super-admin:** can impersonate other admins (still subject to chaining block)
- **Auditor:** read-only access to impersonation history but cannot start a session
- **End user:** cannot impersonate; can view their own "I was impersonated" history

---

## Platform interactions

### Events emitted
- `impersonation.started`, payload includes impersonator ID, target user ID, mode, duration, reason.
- `impersonation.ended`, payload includes session duration actual, action count, manual-vs-auto end.
- `impersonation.action_performed`, fired for every mutating action during full-mode sessions; payload includes the wrapped event.
- `impersonation.blocked_action`, fired when a configured-blocked action is attempted.
- `impersonation.notification_sent`, when the impersonated user is notified.

### Events consumed
- `user.deleted` (from `user-management`), ends any active session targeting the deleted user.
- `user.deactivated`, same.

### Hard dependencies
- `user-management`, impersonation operates on user identities.

### Soft dependencies
- `audit-log`, strongly recommended; impersonation without audit is a compliance red flag. Every emitted event should be persisted here.
- `tenant-management`, for tenant-scoped impersonation in multi-tenant projects.
- A mailer / `marketing-campaigns`, for the impersonated-user notifications.

### Shared entities
- Owns the `impersonation_session` entity.
- References `user` (both impersonator and target).

---

## Considerations & edge cases

### Other considerations

- **Action attribution:** every action taken during a full-mode session must record BOTH the impersonator and the impersonated as actors. The originating user appears as "actor on behalf of" with the impersonator as the "real actor". This is the single most-important audit pattern.
- **Email and notification sends:** if the impersonator triggers an action that would email the user (password reset, etc.), the recipient and content should be exactly what the user would have received, but the audit record shows the impersonator caused it.
- **Compliance lockouts:** some regulated industries forbid impersonation entirely or require read-only only. Make these enforceable platform-wide via settings.
- **Privacy:** impersonation lets admins see content the user can see, including private content. Consider a "shoulder-tap" pattern in extra-sensitive contexts (require the user's real-time consent before starting).
- **Session bleed:** ensure the impersonator's normal session is preserved cleanly when the impersonation ends, common bug is logging them out instead of restoring.
- **Multi-tab safety:** if the impersonator has multiple tabs open, all tabs should reflect the impersonation state, and ending in one tab ends in all.
- **Visible markers in created content:** any post / comment / message created during impersonation should carry a visible "(via support)" marker so the user can see what was done on their behalf.
- **Auto-end on suspicious activity:** configurable, end the session if the impersonator visits a billing change page, attempts a flagged action, etc.
- **Cannot-impersonate-self:** trivial but worth enforcing, block the case.
- **Audit immutability:** impersonation records must outlive both the impersonator and the impersonated being deleted from the platform.
- **Concurrency:** if two admins try to impersonate the same user simultaneously, what happens? Default: allow both; surface to each that another session exists. Configurable to single-impersonator-per-user.

---

## Configuration variables

- **Session storage mechanism**, where impersonation state lives (server session, JWT claim, dedicated record)
- **Mailer provider**, for impersonated-user notifications
- **Default session TTL and max TTL**
- **Blocked actions list**
- **Impersonation matrix**, who can impersonate whom

---

## Out of scope

- Authentication itself, relies on the project's auth provider.
- The user record, owned by `user-management`.
- The audit log itself, `audit-log` is the consumer of impersonation events.
- Bug-reporting / ticket system, impersonation is a tool used in support workflows, not a ticketing system.
- Screen recording or session replay, different category entirely.
- Reading impersonated user's email or external integrations, only what the platform itself exposes.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Does the project's auth provider support clean session switching, or does the module need to wrap sessions itself?
2. Should full mode be available (impersonator can perform actions) or read-only only?
3. What's the notification policy when an impersonation session starts, always notify the impersonated user, never, or admin-configurable?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
