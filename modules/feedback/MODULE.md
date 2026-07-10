---
slug: feedback
summary: "Lightweight feedback widget plus admin triage queue for any kind of user-submitted commentary, bugs, suggestions, questions, praise."
category: "Engagement"
tags: [feedback, comments, bug-reports, suggestions, triage]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Feedback

## Identity

- **Slug:** `feedback`
- **Category:** Engagement
- **Tags:** feedback, comments, bug-reports, suggestions, triage
- **One-line purpose:** Lightweight feedback widget plus admin triage queue for any kind of user-submitted commentary, bugs, suggestions, questions, praise.
- **Related modules:** `feature-requests` (overlaps ~45% on user-submitted commentary). **Boundary:** use `feedback` for short-form, free-text input across categories with admin triage; use `feature-requests` for structured ideas with voting, status workflow, and optional public roadmap. If a feedback item turns into a roadmap candidate, an admin promotes it from this module into `feature-requests`.

---

## What this module provides

- Public feedback widget
  - Trigger placements: floating button (configurable corner), inline button, footer link, in-context buttons (e.g., "feedback on this page")
  - Form fields: category (configurable dropdown: bug / suggestion / question / praise / other), free-text comment, optional rating (1–5 stars or emoji), optional screenshot attachment, optional contact email if submitted anonymously
  - Auto-captured context: page URL, browser/OS, viewport size, user ID if logged in, app version
  - Submit confirmation with optional ticket-style reference number
- Admin triage queue
  - Sort by: submission date, category, severity (admin-assigned), status, submitter
  - Filter by: status (new / triaged / responded / resolved / wont-fix / spam / duplicate), category, rating range, has-screenshot, has-contact, page URL, time window
  - Search by: comment text, submitter email, internal ID, URL
  - Saved views (e.g., "unresponded bugs > 7 days", "low-rating last 30 days")
- Feedback detail view
  - Full comment + context
  - Submitter profile snapshot (linked to `user-management` if applicable)
  - Screenshot inline
  - Browser/OS/viewport details collapsible
  - Recent activity from same submitter
  - Internal admin notes (not visible to submitter)
  - Public response field (sent to submitter via email if they provided contact)
  - Tags
- Actions on a feedback item
  - Assign to admin
  - Change status
  - Add internal note
  - Respond (composes an email to submitter; tracked)
  - Tag / untag
  - Mark as spam (trains anti-spam if enabled)
  - Mark as duplicate (link to original)
  - **Promote to feature-request** (links to `feature-requests` if installed, pre-fills the form)
  - Delete (with confirmation; soft-delete recommended for spam pattern training)
- Bulk actions: tag, change status, export, mark as spam, archive
- Sentiment summary
  - Optional auto-categorization: positive / neutral / negative based on text + rating
  - Trend chart: feedback volume + sentiment over time
- Anti-abuse
  - Captcha (configurable: always / suspicious-only / off)
  - Rate-limit per IP, per user
  - Profanity / spam filter (configurable severity)
  - Honeypot field
  - Auto-spam scoring + threshold for auto-archive

---

## Public surface

- Configurable feedback button / link in one or more locations
- Submission modal or dedicated page
- Optional "thank you" confirmation with ticket reference
- Email response from admin (if submitter provided contact), branded via `brand-studio`
- Optional public showcase of "great feedback we've acted on", usually disabled by default

---

## Admin surface

- Triage queue (paginated table, filter sidebar, saved views)
- Detail drawer with response composer inline
- Bulk action bar
- Empty state: "No feedback yet, share the widget URL with users" + copy snippet
- Sentiment dashboard (small, integrated near top of queue)

---

## Settings

- Configurable: categories list (with reordering)
- Configurable: button placements (multi-select)
- Toggle: require login to submit (default: off)
- Toggle: allow anonymous submission with optional contact (default: on)
- Toggle: screenshot attachment (default: on)
- Toggle: rating field (default: on)
- Configurable: rating scale (1–5 stars / emoji / NPS / off)
- Toggle: send auto-acknowledgement email (default: on if submitter provided contact)
- Toggle: auto-sentiment categorization (default: off, opt-in to avoid surprising users)
- Configurable: anti-spam aggressiveness
- Configurable: SLA targets per category (used to flag overdue items)

---

## Roles & permissions

- **End user / public:** submit feedback
- **Admin:** full triage, respond, tag, export
- **Support agent (custom role):** read + respond, cannot delete or mark spam
- **Read-only:** view queue but cannot mutate

---

## Platform interactions

### Events emitted
- `feedback.submitted`, payload includes ID, category, rating, page URL, submitter ID or anonymous flag.
- `feedback.responded`, payload includes responder ID, response excerpt.
- `feedback.status_changed`
- `feedback.promoted_to_feature_request`, payload includes both IDs (consumed by `feature-requests`).
- `feedback.spam_flagged`
- `feedback.duplicate_marked`

### Events consumed
- `user.deleted` (from `user-management`), anonymize submitter reference per retention policy.

### Hard dependencies
- None. Can run standalone with a single feedback button and admin queue.

### Soft dependencies
- `user-management`, for richer submitter profiles when logged in.
- `audit-log`, for forensic trail of admin actions (responses, status changes).
- `mailer` / `marketing-campaigns`, for sending responses to submitters.
- `brand-studio`, for branded widget and response emails.
- `feature-requests`, for promotion workflow.

### Shared entities
- Owns the `feedback` entity.

---

## Considerations & edge cases

### Other considerations

- **Anonymous vs. identified:** make the choice clear in the widget. Anonymous feedback boosts honesty; identified feedback is actionable. Best to support both with a clear opt-in to add contact.
- **PII in screenshots:** users frequently submit screenshots containing other users' PII or sensitive system state. Consider auto-blur of obvious patterns (email-shaped strings, credit-card patterns) or admin-only access controls.
- **Spam volume:** a public feedback widget without anti-spam will get pummeled. Default to captcha + honeypot + rate-limit; tune over time.
- **GDPR for anonymous submitters:** if no submitter ID, retention can be more aggressive, typically purged after a window once resolved.
- **Promotion to feature-request safety:** when promoting, copy the comment but mark the original feedback as "promoted to FR-#" so the triage queue shows the lineage.
- **Response quality:** auto-acknowledgement emails should be honest about response timeline. Generic "we got it" emails train users to ignore them.
- **Sentiment auto-tagging accuracy:** off by default because false negatives ("this is terrible" tagged positive) erode trust faster than the feature adds value.
- **Triage SLA fatigue:** if SLA flagging is too aggressive, the queue is always red and the signal is lost. Default to generous SLAs and let admins tune.
- **Internationalization:** the widget should detect locale and show categories + labels in the user's language. The free-text comment can be auto-translated for admin reading (optional).
- **Mobile UX:** the floating-button placement must not collide with chat widgets or browser controls. Configurable per-breakpoint.
- **Accessibility:** widget trigger must be keyboard-reachable, modal must trap focus, screenshot upload must have keyboard alternative.

---

## Configuration variables

- **Mailer provider**, for response and acknowledgement emails
- **Storage backend**, for screenshot uploads (managed object storage or local disk)
- **Anti-spam provider**, built-in scoring or an external spam-filtering / human-verification (CAPTCHA) service
- **Brand assets**, pulled from `brand-studio` if installed
- **Categories list and rating scale**

---

## Out of scope

- Long-form, structured feature ideas with voting, `feature-requests`.
- Bug tracking with developer workflows (assignment to engineers, PR linking, release notes), separate concern; this module hands off promoted bugs to the project's issue tracker.
- Live chat / synchronous support, different category.
- Net Promoter Score surveys as a standalone product, sub-feature here as a rating mode, but a dedicated NPS module could exist later.
- Public review pages (consumer review-site style), separate concern.
- Automated triage routing by ML, out of scope for v1; the manual queue is the v1 expectation.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Where should the feedback widget appear at v1 (floating button corner, footer link, in-context buttons, dedicated page)?
2. What's the object storage backend for screenshot uploads (managed object storage or local disk)?
3. Should auto-acknowledgement emails go out? With or without a ticket reference number?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
