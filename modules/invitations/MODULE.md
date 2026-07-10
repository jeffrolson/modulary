---
slug: invitations
summary: "Invite-by-email flow with token expiry, pre-assigned role, optional personal message, and full acceptance tracking."
category: "Identity & Access"
tags: [invitations, onboarding, signup, tokens, roles]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Invitations

## Identity

- **Slug:** `invitations`
- **Category:** Identity & Access
- **Tags:** invitations, onboarding, signup, tokens, roles
- **One-line purpose:** Invite-by-email flow with token expiry, pre-assigned role, optional personal message, and full acceptance tracking.

---

## What this module provides

- Create an invitation
  - Required: email address
  - Optional: pre-assigned role(s), assigned tenant (multi-tenant projects), personal message from inviter, expiry override
  - Single, multiple-recipient (paste list), or CSV bulk
- Invitation list (admin)
  - Sort by: sent date, expiry, status, inviter, role
  - Filter by: status (pending / sent / opened / accepted / expired / revoked / bounced), inviter, role, tenant, time window
  - Search by: recipient email, inviter name
- Invitation detail
  - Recipient email, status timeline, sender, message, role(s) pre-assigned, tenant assignment, expiry timestamp, token (masked, with last-4 visible)
  - Resend history (each resend increments a counter; token is reused, not regenerated)
  - Accepted-by user link (when accepted)
- Actions on an invitation
  - Resend (re-fire the email; token unchanged unless explicitly regenerated)
  - Regenerate token (invalidates the old one; useful if leaked)
  - Extend expiry
  - Revoke (cannot be accepted after revoke)
  - Cancel (soft delete from list view)
- Acceptance flow (end user)
  - Email lands with a one-click acceptance link
  - Link opens a signup form pre-filled with email, role context shown
  - On submit: user record is created (via `user-management`), invitation marked accepted, user added to tenant
  - Single-use: once accepted or expired, token does not work again
- Bulk invitation
  - CSV upload (email, optional role, optional tenant, optional first/last name)
  - Preview before send (validation: format, duplicate, already-a-user)
  - Send with throttle (configurable rate to protect sender reputation)
  - Result report (per-row success / failure / skipped-duplicate)
- Auto-expiry sweeper
  - Background job marks expired tokens
  - Optional auto-resend N days before expiry
  - Optional auto-revoke after grace period beyond expiry

---

## Public surface

- Acceptance link in the invitation email
- Acceptance landing page (signup form pre-filled from token)
- Optional: branded acceptance page (delegates to `brand-studio`)

---

## Admin surface

- Primary screen: paginated table of invitations
- Composer: single-recipient form, multi-recipient form (paste list), bulk CSV
- Detail drawer per invitation
- Bulk action bar (revoke selection, resend selection, export)
- Empty state: "No invitations sent yet. Send your first invitation", links to composer
- Confirmation modal for bulk send with rate-limit preview

---

## Settings

- Configurable: default invitation expiry (default: 7 days, range 1–90)
- Configurable: max active invitations per inviter (anti-abuse, default: 100)
- Configurable: bulk send rate limit (per minute, per hour)
- Toggle: allow inviter to set custom expiry (default: on for admins, off for regular users)
- Toggle: send reminder N days before expiry (default: on, day 2 of expiry)
- Configurable: email template (delegates to `content-management` if installed, else inline)
- Toggle: require email verification on acceptance (default: on)

---

## Roles & permissions

- **Inviter (any role with invite permission):** create, view own invitations, resend, revoke own invitations
- **Admin:** all of the above, plus view and revoke any invitation in scope
- **Receiver (anonymous, via token):** accept invitation, sign up
- **Permission inheritance:** inviter cannot pre-assign roles higher than their own

---

## Platform interactions

### Events emitted
- `invitation.created`, payload includes ID, recipient email, inviter, expiry.
- `invitation.sent`, fired when email is dispatched (or re-sent).
- `invitation.opened`, fired when the recipient clicks the link (best-effort tracking via redirect).
- `invitation.accepted`, payload includes created user ID, consumed by `user-management`.
- `invitation.expired`
- `invitation.revoked`
- `invitation.bounced`, fired when mailer reports a hard bounce.

### Events consumed
- `user.created` (from `user-management`), if a user signs up with an email matching a pending invitation, surface a suggestion to merge / link.
- `tenant.user_added` (from `tenant-management`), when accepted into a tenant.

### Hard dependencies
- A mailer / transactional email mechanism.
- `user-management`, invitations create users on acceptance.

### Soft dependencies
- `tenant-management`, for tenant-scoped invitations in multi-tenant projects.
- `audit-log`, for forensic trail of invitation actions.
- `brand-studio`, for branded email + acceptance page.
- `content-management`, for editable invitation email templates.

### Shared entities
- Owns the `invitation` entity.
- References `user` (created on acceptance) and `tenant`.

---

## Considerations & edge cases

### Other considerations

- **Token security:** tokens must be cryptographically random, single-use, time-bounded. Never expose them in URLs that would be logged in plain access logs.
- **Email enumeration via timing attacks:** the public acceptance page must respond identically whether the token is valid-but-expired, invalid, or already-accepted (use generic error after delay).
- **Duplicate invitations:** if an active invitation already exists for the same email + tenant, default is to resend the existing one rather than create a new one (configurable).
- **Already-a-user:** if the recipient already has an account, switch the flow from signup to "add to tenant", never re-create their account.
- **Bounce handling:** hard bounces should auto-revoke the invitation and notify the inviter; soft bounces should retry per mailer policy.
- **Bulk send abuse:** rate-limit per inviter, total platform-wide cap per hour, captcha if signals are bad. Bulk uploads are a top vector for getting the platform's sending domain blacklisted.
- **GDPR for invitation recipients:** email addresses sit in this table before the recipient has any opt-in relationship, handle per the platform's privacy policy; common pattern is auto-purge after a retention window.
- **Multi-tenant token scoping:** a token must encode (or look up) the tenant context; cross-tenant token leakage = privilege escalation.
- **Inviter departures:** if the inviter is deactivated, their pending invitations should auto-revoke or transfer to another admin per setting.
- **Email-mismatch on acceptance:** if recipient tries to accept with a different email than the invitation targeted, block (or surface as merge-confirmation).
- **Compliance:** CAN-SPAM applies if the invitation is at all marketing-flavored; for genuine transactional invites, exempt, but err on the side of including the unsubscribe footer.

---

## Configuration variables

- **Mailer provider**
- **Token TTL default and max** (security policy)
- **Bulk-send rate limits** (per inviter / per hour platform-wide)
- **Sender domain** (for SPF/DKIM/DMARC alignment)
- **Acceptance landing URL pattern**
- **Default role assigned when not specified**

---

## Out of scope

- Authentication / login itself.
- The user record schema, owned by `user-management`.
- Open self-serve signup (the alternative path), separate concern.
- Marketing or drip campaigns, separate concern, see `marketing-campaigns`.
- SSO / SCIM provisioning, different mechanism with its own module if needed.
- Email deliverability infrastructure, relies on the configured mailer provider.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Which mailer / transactional email provider is in use?
2. What's the default invitation expiry (days) and the max allowed?
3. Are invitations tenant-scoped (multi-tenant projects) or platform-wide?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
