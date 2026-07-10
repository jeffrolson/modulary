---
slug: marketing-campaigns
summary: "Outbound email campaigns and lifecycle automation, broadcast, segmented, and triggered flows, with engagement tracking and compliance baked in."
category: "Customer Lifecycle"
tags: [email, campaigns, segmentation, drip, broadcast, automation]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Marketing Campaigns

## Identity

- **Slug:** `marketing-campaigns`
- **Category:** Customer Lifecycle
- **Tags:** email, campaigns, segmentation, drip, broadcast, automation
- **One-line purpose:** Outbound email campaigns and lifecycle automation, broadcast, segmented, and triggered flows, with engagement tracking and compliance baked in.

---

## What this module provides

- Campaign types
  - **Broadcast**, single send to a defined audience
  - **Drip / sequence**, pre-scheduled series (e.g., onboarding day 1, day 3, day 7)
  - **Triggered automation**, fired on platform events (e.g., `subscription.created`, `user.deactivated`)
  - **Behavior-based**, fired when a user matches a segment criterion
- Campaign composer
  - Subject line + preheader (with A/B variants)
  - Email body editor (rich-text + Markdown + raw HTML modes)
  - Personalization tokens (`{{first_name}}`, `{{plan_name}}`, custom fields)
  - Template-language conditional blocks for personalized variants
  - Preview as recipient (pick any subscriber to preview)
  - Send test to internal address
  - Plain-text alt auto-generated (with manual override)
- Audience selection
  - All subscribers
  - Saved segments (pulled from `subscribers` and/or `engagement-analytics`)
  - Ad-hoc filter builder (any combination of attributes + behaviors)
  - Exclude lists (e.g., "exclude recent buyers")
  - Suppression lists (bounced, complained, unsubscribed, auto-enforced)
  - Audience size preview + cost estimate before send
- A/B testing
  - Vary subject, send time, content, sender name
  - Split percentage configurable
  - Winner-takes-rest after configurable wait period
  - Statistical significance indicator
- Scheduling
  - Send now / schedule for specific time
  - Send in recipient's local timezone (time-of-day matching)
  - Throttled sending (rate-limit for sender reputation)
- Drip / sequence builder
  - Visual flow editor (drag-and-drop nodes: email, wait, branch, end)
  - Branches by recipient action (opened? clicked? converted?)
  - Exit conditions (e.g., exit on `subscription.cancelled`)
  - Re-entry rules (can a subscriber go through the same sequence twice?)
- Engagement tracking
  - Opens, clicks (per link), forwards, replies (if reply-to is monitored)
  - Bounces (hard / soft), complaints, unsubscribes
  - Conversion tracking (configurable goal events, e.g., `subscription.created` post-send)
  - Heatmap of clicked links
  - Per-recipient engagement timeline
- Reports
  - Per-campaign performance (delivery rate, open rate, click rate, conversion rate, revenue if applicable)
  - Cross-campaign comparison
  - Sender reputation score over time
  - Cohort engagement (which signup cohorts engage most)
- Templates
  - Reusable template library (delegates to `content-management` if installed)
  - Branded headers/footers (consumed from `brand-studio`)
- Compliance
  - One-click unsubscribe link in every email (auto-injected)
  - Physical address in footer (legally required in many jurisdictions)
  - Suppression list enforcement (cannot accidentally send to bounced/complained)
  - GDPR opt-in tracking per subscriber per audience
  - Consent-source recording (where did this person consent to receive emails?)

---

## Public surface

- Outbound emails received by subscribers
- One-click unsubscribe landing page
- Email preference center (manage which campaign types they receive)
- Optional: public archive of past broadcasts (newsletter-style)

---

## Admin surface

- Campaign list (drafts, scheduled, sending, sent, paused)
- Composer
- Audience builder
- Sequence flow editor (visual)
- Reports dashboard
- Template library
- Settings (sender domains, suppression lists, compliance)

---

## Settings

- Configurable: sender domains (verified for SPF/DKIM/DMARC)
- Configurable: from-name and reply-to per campaign type
- Configurable: physical address in footer (compliance requirement)
- Configurable: throttle rate (emails per minute / per hour)
- Toggle: require approval before send (default: off for small teams, on for regulated industries)
- Configurable: A/B test minimum sample size before declaring winner
- Configurable: suppression rules (after how many bounces before auto-suppress)
- Toggle: track opens via pixel (default: on; some recipients block, accept lossy data)
- Toggle: track clicks via redirect (default: on)
- Configurable: preference categories (transactional / product / marketing / newsletter)

---

## Roles & permissions

- **Marketer:** create, edit, schedule campaigns; cannot send without approval if approval enabled
- **Marketing admin:** all of the above + approve sends + settings
- **Designer:** create/edit templates only
- **Analyst (read-only):** view reports without ability to send
- **End user / subscriber:** manage their own preferences

---

## Platform interactions

### Events emitted
- `campaign.created` / `campaign.scheduled` / `campaign.sent` / `campaign.cancelled`
- `campaign.email_sent`, per-recipient send event.
- `campaign.email_delivered`, per recipient (when provider confirms).
- `campaign.email_opened` (best-effort)
- `campaign.email_clicked`
- `campaign.email_bounced` (hard / soft)
- `campaign.email_complained` (spam complaint)
- `campaign.unsubscribed`
- `campaign.goal_converted`, when a recipient triggers the configured goal event after send.
- `campaign.sequence_completed`

### Events consumed
- `subscriber.created` (from `subscribers`), triggers welcome sequence if configured.
- `subscriber.unsubscribed`, adds to suppression list.
- `subscription.cancelled`, triggers win-back sequence if configured.
- `subscription.trial_ending_soon`, triggers trial-conversion campaign.
- `feature_request.shipped`, optional broadcast announcing shipped features.
- `user.deleted`, purges from active lists per GDPR.

### Hard dependencies
- An email-sending provider; this module is provider-agnostic and describes the contract, not the integration.

### Soft dependencies
- `subscribers`, strongly recommended; without it, the audience is just `users`, which is less segmentable.
- `user-management`, for user attribute personalization.
- `content-management`, for reusable templates.
- `brand-studio`, for branded header/footer.
- `engagement-analytics`, for cross-system reporting.
- `audit-log`, for forensic trail of who sent what to whom (compliance).

### Shared entities
- Owns `campaign`, `campaign_email`, `sequence`, `suppression_list_entry`.
- References `user`, `subscriber`, `tenant`.

---

## Considerations & edge cases

### Other considerations

- **Deliverability is a discipline:** sender reputation, DKIM/SPF/DMARC, warm-up schedules, list hygiene, content scoring, there's an entire profession dedicated to this. Underestimating it is the #1 failure mode.
- **Compliance varies by jurisdiction:** CAN-SPAM (US), CASL (Canada), GDPR (EU), PECR (UK), LGPD (Brazil), each has different consent and unsubscribe requirements. Default to the strictest applicable.
- **Suppression list immutability:** once a user unsubscribes / complains / hard-bounces, NEVER send to them again from this domain. Suppression must be enforced at send time, not just at list-build time.
- **Opt-in vs. opt-out:** for GDPR-jurisdiction subscribers, only opt-in is legal. The audience builder must respect this per-subscriber.
- **Transactional vs. marketing distinction:** transactional emails (password reset, order confirmation) are exempt from marketing-email rules. Don't co-mingle. Different infrastructure recommended.
- **Open-tracking accuracy decline:** mail-client privacy features that pre-fetch images inflate open rates. Treat open rate as a directional signal, not ground truth.
- **Click tracking and spam filters:** aggressive click-tracking redirects can trip spam filters. Use the sending provider's recommended approach.
- **A/B test misuse:** declaring a winner at p=0.5 with N=20 recipients is meaningless. Enforce minimum sample sizes; expose statistical confidence.
- **Sequence exit safety:** when a user enters a sequence, what stops them mid-flow if their state changes? E.g., a "win-back" sequence to a churned user should auto-exit if they resubscribe. Document and test exit conditions exhaustively.
- **Personalization failure modes:** "Hi {{first_name}}" → "Hi " (empty token) is worse than just "Hi". Fallback values per token; preview against real data.
- **Sender reputation isolation:** if the platform serves multiple tenants and each can send their own campaigns, do they share a sending IP (cheaper, shared reputation risk) or get dedicated IPs (expensive, isolated reputation)? Per-plan answer.
- **Reply handling:** if "reply-to" is unmonitored, replies vanish, bad customer experience. Either monitor or set reply-to to a human inbox.
- **Time-of-day matching across timezones:** "9am send" in 30 timezones = 30 batches. Storage and scheduling complexity.

---

## Configuration variables

- **Email-sending provider**
- **Sender domains (verified)**
- **Default from-name and reply-to per campaign type**
- **Tracking domain (for click-redirect links)**
- **Suppression rules (bounce thresholds)**
- **Compliance jurisdiction defaults**
- **Throttle rate**
- **Sender IP strategy**, shared / dedicated / dedicated-per-tenant

---

## Out of scope

- The email-sending infrastructure itself, relies on the provider.
- SMS / push / in-app messaging, separate modules (would compose similarly).
- Lead-gen forms / landing pages, could be a sub-feature of `content-management`.
- Sales sequences (CRM-driven 1:1 outreach), different category entirely.
- Inbound email parsing (turning replies into tickets), separate concern.
- Transactional emails (password reset, order confirmation), different infrastructure recommended; this module focuses on marketing/lifecycle.
- Deliverability monitoring as a product, separate concern; integrate with the email provider's built-in monitoring rather than rebuilding it.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Which transactional email / sending provider does the project use or prefer?
2. What's the sender-IP strategy, shared, dedicated, or dedicated-per-tenant?
3. What compliance jurisdictions apply, CAN-SPAM only, GDPR, CASL, multiple?
4. Visual sequence editor at v1, or sequences scripted/configured in code?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
