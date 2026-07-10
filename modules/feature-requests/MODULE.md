---
slug: feature-requests
summary: "Structured intake for user-submitted product ideas with voting, status workflow, optional public roadmap, and admin triage."
category: "Engagement"
tags: [feature-requests, roadmap, voting, ideas, product-feedback]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Feature Requests

## Identity

- **Slug:** `feature-requests`
- **Category:** Engagement
- **Tags:** feature-requests, roadmap, voting, ideas, product-feedback
- **One-line purpose:** Structured intake for user-submitted product ideas with voting, status workflow, optional public roadmap, and admin triage.
- **Related modules:** `feedback` (overlaps ~45%). **Boundary:** `feedback` handles short-form free-text input across categories with no public visibility; this module handles structured ideas with voting, formal status lifecycle, optional public visibility, and conversion tracking ("you suggested X, it shipped"). Promoted-from-feedback items land here.

---

## What this module provides

- Public submission
  - Submit a feature request: title, description, category, optional attached screenshot
  - Pre-submission duplicate detection (typeahead surfaces existing similar requests)
  - Voting on existing requests (upvote primarily; optional downvote for refinement)
  - Commenting on existing requests
  - "Notify me when status changes" subscribe button
- Public roadmap view (optional, toggleable)
  - Columns: Planned → In Progress → Shipped
  - Each card shows title, vote count, status, brief description
  - Filterable by category
  - "Shipped" column links to release notes / `content-management` if installed
- Public detail view
  - Full description, votes, comments, status badge, submitted-by (or anonymous), submitted date, status history
- Admin triage queue
  - Sort by: votes, submission date, status, last activity, comments count
  - Filter by: status, category, voter-count band, has-screenshot, time window
  - Search by: title, description, submitter
  - Saved views (e.g., "high-vote unreviewed", "in-progress > 90 days")
- Admin actions on a request
  - Change status (full workflow: `new → reviewing → planned → in-progress → shipped → declined → duplicate`)
  - Edit title / description (with edit history shown publicly to maintain trust)
  - Assign internal owner
  - Add internal note (private)
  - Add public response (becomes the canonical admin reply, shown above comments)
  - Merge duplicates (votes and subscribers transfer to surviving request)
  - Split (rare; if one request contains multiple ideas)
  - Promote to project tracker (handoff to an external project tracker if configured)
  - Tag / untag
  - Pin to top of category
  - Hide from public (still visible to admins)
- Status workflow
  - `new`, admin hasn't looked yet
  - `reviewing`, admin is considering / discussing
  - `planned`, committed to build, no timeline yet
  - `in-progress`, actively being built
  - `shipped`, released; auto-notifies subscribers
  - `declined`, won't build; public explanation required
  - `duplicate`, merged into another request
- Subscriber notifications
  - Email + in-app notification on status change for users who subscribed
  - "Your feature shipped" celebration email when a subscribed request moves to `shipped`
- Bulk admin actions: status change, tag, export, archive, merge
- Analytics
  - Top requests by votes, by recent velocity, by category
  - Conversion: % of `new` that become `shipped` over time
  - Engagement: vote rate, comment rate per active user

---

## Public surface

- Submit form (page or embedded)
- Browse page (sortable list with vote buttons)
- Detail page (description, comments, vote, subscribe)
- Optional roadmap page (Kanban-style or list)
- Submitter notifications via email

---

## Admin surface

- Triage queue with filters
- Detail view with status workflow stepper
- Merge / split tools
- Roadmap configuration (which statuses are public, which categories visible)
- Public response composer with markdown preview

---

## Settings

- Toggle: public roadmap enabled (default: on)
- Configurable: which statuses appear on the public roadmap (default: planned, in-progress, shipped)
- Toggle: anonymous submission allowed (default: on, require email for notifications)
- Toggle: comments enabled (default: on)
- Toggle: downvotes enabled (default: off, downvotes generate noise more than signal in most cases)
- Configurable: categories list
- Configurable: voting weight (one-person-one-vote / weighted by plan tier / weighted by tenure)
- Configurable: auto-decline policy (e.g., requests with zero votes after 180 days)
- Toggle: send "your request shipped" celebration email (default: on)

---

## Roles & permissions

- **End user / public:** submit, vote, comment, subscribe
- **Admin:** all triage actions
- **Product manager (custom role):** triage + status changes, cannot delete
- **Read-only roadmap viewer:** view public roadmap without account

---

## Platform interactions

### Events emitted
- `feature_request.submitted`, payload includes ID, category, submitter.
- `feature_request.voted`, fired on upvote (or downvote if enabled).
- `feature_request.commented`
- `feature_request.status_changed`, payload includes old, new, reason if provided.
- `feature_request.shipped`, fires on transition to `shipped`; triggers subscriber notifications.
- `feature_request.merged`, payload includes surviving ID, absorbed ID.
- `feature_request.declined`
- `feature_request.pinned`

### Events consumed
- `feedback.promoted_to_feature_request` (from `feedback`), creates a new request pre-populated from the feedback content.
- `user.deleted` (from `user-management`), anonymize submitter / commenter references per retention policy.

### Hard dependencies
- None. Module functions standalone.

### Soft dependencies
- `user-management`, for richer submitter profiles and voter identity.
- `feedback`, for promote-to-feature-request flow.
- `audit-log`, for forensic trail of admin status changes.
- `marketing-campaigns` / mailer, for subscriber notifications and "shipped" celebrations.
- `brand-studio`, for branded public roadmap + emails.
- `content-management`, to link `shipped` requests to release notes.
- External project tracker, for handoff to engineering.

### Shared entities
- Owns `feature_request`, `feature_request_vote`, `feature_request_comment`.

---

## Considerations & edge cases

### Other considerations

- **Vote gaming:** if not authenticated, voting can be sock-puppeted from multiple browsers / IPs. Require authentication for voting in most cases; if anonymous votes are allowed, weight them heavily lower than authenticated.
- **Stale roadmap problem:** items sit in `planned` for years and erode trust. Default policy: if `planned` for > 365 days without status update, surface to admins as stale.
- **Declined transparency:** declining a request without a public reason damages trust more than not having the module at all. Require a reason on decline.
- **Duplicate detection at submission:** the typeahead must work, if it doesn't surface obvious duplicates, the queue fills with noise. Invest in this.
- **Merge integrity:** merging combines votes; subscribers must be deduped (a user could be subscribed to both the surviving and absorbed request); comments order must remain chronologically sensible.
- **"Shipped" credibility:** the celebration email is high-trust if it lands when the feature actually works, low-trust if it lands before the feature is usable. Tie the transition to actual release, not roadmap update.
- **GDPR for submitters:** if a user is deleted, their requests should remain (with anonymous attribution), votes and comments contain value that survives the individual.
- **Roadmap as competitive signal:** a public roadmap leaks strategy to competitors. Some platforms keep the roadmap internal or surface only `shipped`.
- **Categorization drift:** add new categories sparingly; sprawling category lists fragment voting.
- **Mobile voting UX:** tap targets must be generous; vote-undo must be reachable without sign-in if voting is allowed without sign-in.
- **Notification fatigue:** subscribers shouldn't get an email for every status change. Default to: planned, in-progress, shipped, declined, not every minor edit.

---

## Configuration variables

- **Mailer provider**, for notifications
- **Project tracker integration**, an external project tracker or none
- **Brand assets**, pulled from `brand-studio`
- **Voting weight model**, one-user-one-vote / plan-weighted / custom
- **Categories list and status list (extensions to the default workflow)**

---

## Out of scope

- Short-form free-text feedback across categories, `feedback`.
- Bug tracking with reproduction steps and developer workflows, separate from product ideation.
- Beta program management, separate concern.
- Survey distribution, separate concern.
- Detailed product analytics (which users used which feature), `engagement-analytics`.
- The release-notes content itself, `content-management`.
- Roadmap as a marketing site, that's a separate landing-page concern.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Should the public roadmap be enabled in this project, or admin-only?
2. What's the voting model, one-user-one-vote, plan-tier-weighted, or tenure-weighted?
3. Will this module integrate with an external project tracker, or stay self-contained at v1?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
