---
slug: demo-requests
summary: "Inbound demo / sales-request capture with admin pipeline, assignment, follow-up workflow, and conversion tracking."
category: "Customer Lifecycle"
tags: [demo, sales, lead-capture, pipeline, qualification]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Demo Requests

## Identity

- **Slug:** `demo-requests`
- **Category:** Customer Lifecycle
- **Tags:** demo, sales, lead-capture, pipeline, qualification
- **One-line purpose:** Inbound demo / sales-request capture with admin pipeline, assignment, follow-up workflow, and conversion tracking.

---

## What this module provides

- Public request form
  - Configurable fields: name, work email, phone, company, role/title, company size, use case, current solution, preferred demo time
  - Custom fields per project (e.g., industry, urgency, budget range)
  - Spam protection (captcha, honeypot, rate-limit, email-domain validation against disposable providers)
  - Submit confirmation with expected response time
  - Auto-acknowledgement email
- Admin pipeline (Kanban + list view)
  - Default stages: `new → contacted → qualified → demo-scheduled → demo-completed → won → lost`
  - Configurable stages per project
  - Drag-and-drop between stages
  - List view alternative for high-volume teams
- Request detail view
  - All submitted fields
  - Company enrichment (auto-fetched if enrichment provider configured)
  - Submitter activity (page views before submit, source / UTM, referrer)
  - Communication history (emails, calls logged)
  - Internal notes
  - Assigned sales rep
  - Next-action + due date
  - Status timeline
- Assignment
  - Manual assignment to sales rep
  - Round-robin auto-assignment (configurable)
  - Territory-based routing (by geography, company size, industry)
  - Reassignment with handoff note
- Communication
  - Send email from within detail view (logged to history)
  - Log call (manual entry: duration, notes, outcome)
  - Calendar integration (optional): schedule demo with shared calendar link (a scheduling-link service or a native scheduler)
  - Email template library for common follow-ups
- Lifecycle workflow
  - SLA targets per stage (e.g., respond within 1 business hour for `new`)
  - Overdue indicators
  - Auto-stale to `lost` after N days of no activity (configurable)
  - Reopen workflow for revived leads
- Conversion tracking
  - Link to created `subscriber` / `tenant` when the lead converts
  - Time-to-close per stage
  - Win rate by source, by industry, by company size
  - Loss-reason taxonomy (selectable on `lost`)
- Reports
  - Pipeline value (if deal-size estimates tracked)
  - Stage conversion rates (funnel)
  - Source effectiveness (which channels produce the highest win rate)
  - Rep performance
- Bulk actions: assign, change stage, export, archive

---

## Public surface

- Demo request form (configurable placements: landing page, footer, pricing page, in-app CTA)
- Confirmation page after submit
- Optional: public testimonial / case study section (delegates to `content-management`)
- Auto-acknowledgement email

---

## Admin surface

- Pipeline (Kanban) + list view toggle
- Detail drawer per request
- Composer for outbound email
- Settings panel (stages, SLA, routing rules, custom fields)

---

## Settings

- Configurable: form fields (required / optional / hidden)
- Configurable: pipeline stages
- Configurable: SLA per stage (response time targets)
- Configurable: auto-assignment rules (none / round-robin / territory / load-balanced)
- Toggle: company enrichment (default: off; opt-in for cost / privacy)
- Configurable: enrichment provider (a third-party company-data enrichment service)
- Configurable: stale threshold (default: 14 days)
- Configurable: loss-reason taxonomy
- Toggle: calendar integration enabled
- Configurable: calendar provider
- Configurable: email templates per stage transition

---

## Roles & permissions

- **Sales rep:** view + edit assigned requests; cannot reassign or delete
- **Sales manager:** all of the above + reassign + view team pipeline + reports
- **Admin:** all of the above + settings
- **Marketing (read-only):** view requests + source attribution reports
- **Public:** submit form

---

## Platform interactions

### Events emitted
- `demo_request.submitted`, payload includes ID, source / UTM, submitter contact.
- `demo_request.acknowledged`, auto-ack email sent.
- `demo_request.assigned`
- `demo_request.stage_changed`
- `demo_request.demo_scheduled`
- `demo_request.demo_completed`
- `demo_request.won`, payload includes deal value if tracked; consumed by `subscribers` / `tenant-management` for handoff.
- `demo_request.lost`, payload includes loss reason.
- `demo_request.reopened`

### Events consumed
- `subscriber.created` (from `subscribers`), if a new subscriber matches a `demo_request` email, auto-link.
- `tenant.created` (from `tenant-management`), same; link if email matches.
- `user.deleted`, anonymize submitter reference per retention policy.

### Hard dependencies
- A mailer for acknowledgement and follow-up emails.

### Soft dependencies
- `user-management`, when sales reps are admins of the platform.
- `tenant-management`, for conversion handoff to a created tenant.
- `subscribers`, for conversion handoff.
- `engagement-analytics`, for source attribution and pre-submission behavior.
- `audit-log`, for forensic trail.
- `brand-studio`, for branded form and emails.
- `content-management`, for shared email templates.

### Shared entities
- Owns `demo_request`, `demo_request_communication`.

---

## Considerations & edge cases

### Other considerations

- **Spam volume:** public sales-request forms are heavily spammed (SEO link spam, AI-generated nonsense, competitor reconnaissance). Captcha + honeypot + disposable-email detection are mandatory.
- **Lead duplication:** the same person may submit multiple times. Default: merge into the existing request; surface to the assigned rep.
- **Source attribution accuracy:** UTM tags get stripped, first-touch vs. last-touch debates are endless. Capture both and document the choice clearly.
- **Auto-ack tone:** generic "we got it" emails get ignored. Best practice: include the expected response time and a calendar link, and write in the assigned rep's voice (when assigned).
- **Privacy of enrichment:** automatically enriching company data from third-party providers may have GDPR implications. Opt-in per region.
- **GDPR for submitter data:** submitter consented to demo request, not marketing emails. Keep separate; don't add to marketing audiences without explicit secondary opt-in.
- **Rep handoff with context:** when reassigning, the new rep needs the conversation history, not just the field data. UI must surface this prominently.
- **Calendar integration latency:** two-way sync is hard; one-way ("here's my scheduling link" via a scheduling-link service) is often sufficient and more reliable.
- **Loss-reason categorization:** without a taxonomy, loss reasons are useless free-text. Define 5–10 categories; let reps add free-text under each.
- **Reopen handling:** a `lost` lead that comes back later, same record (with history) or new record? Default: same record reopened, with a banner showing prior history.
- **High-volume rate limits:** the form should rate-limit per IP and per email globally; otherwise a single bad actor can DoS the queue.
- **Reporting accuracy:** time-to-respond on `new → contacted` is the most-watched metric. Make sure the timer pauses appropriately (weekends, business hours configurable).

---

## Configuration variables

- **Mailer provider**
- **Enrichment provider**, optional
- **Calendar provider**, optional
- **Form embed locations and styling**, pulls from `brand-studio`
- **Pipeline stage definitions**
- **Routing rules**
- **SLA business hours definition**
- **Loss-reason taxonomy**

---

## Out of scope

- Full CRM (contact management beyond demo lifecycle, account hierarchies, deal forecasting at scale), different category; integrate with a CRM.
- Outbound sales prospecting / cold outreach, not the same as inbound demo capture.
- Customer support tickets, different lifecycle, different module.
- Detailed sales-rep performance reviews / commissions, out of scope; export to a dedicated tool.
- Marketing automation triggered by demo events, `marketing-campaigns` consumes the events.
- The actual demo (video conferencing, screen share), out of scope; integrate with the project's preferred video conferencing platform via shared links.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. What pipeline stages does this project want (default `new → contacted → qualified → demo-scheduled → demo-completed → won/lost`, or custom)?
2. Is data enrichment enabled at v1, and if so which company-data enrichment service?
3. Is calendar integration in scope (a scheduling-link service or a native scheduler), or external link only?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
