---
slug: engagement-analytics
summary: "Behavioral analytics dashboards, DAU/MAU, retention cohorts, feature adoption, funnels, and segment analysis derived from platform events."
category: "Engagement"
tags: [analytics, retention, cohorts, funnels, behavioral, dau, mau]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Engagement Analytics

## Identity

- **Slug:** `engagement-analytics`
- **Category:** Engagement
- **Tags:** analytics, retention, cohorts, funnels, behavioral, dau, mau
- **One-line purpose:** Behavioral analytics dashboards, DAU/MAU, retention cohorts, feature adoption, funnels, and segment analysis derived from platform events.

---

## What this module provides

- Core engagement metrics
  - DAU / WAU / MAU with trend lines
  - Stickiness ratio (DAU/MAU)
  - Session count, session duration, sessions per user
  - Last-active distributions (today / 7d / 30d / 90d / dormant)
- Retention analysis
  - Cohort retention table (rows = signup cohort, columns = N days/weeks/months post-signup)
  - N-day retention curves
  - Custom cohort definitions (by signup source, plan tier, geography, etc.)
- Funnel analysis
  - Define multi-step funnels (e.g., signup → first-action → second-action → conversion)
  - Conversion rate per step + drop-off visualization
  - Time-to-convert distribution
  - Segment funnels by user attribute or behavior
- Feature adoption
  - For any tracked event, see % of users who triggered it, frequency distribution, adoption curve over time
  - "Power user" identification (top N% by engagement score)
  - Feature-to-feature correlations
- User segmentation
  - Define segments by behavior (e.g., "users who created > 5 items last week") and/or attribute (plan, tenure, geography)
  - Save segments for reuse across all reports
  - Compare two segments side-by-side
- Event explorer
  - Browse all tracked event types with volume + distinct-user counts
  - Drill into individual events to see payloads, time series, top users firing them
- Drill-down to user level
  - Click any chart point to see the underlying users (linked to `user-management`)
  - User activity timeline view (all events for a single user, chronologically)
- Custom dashboards
  - Drag-and-drop chart composition
  - Save dashboards per admin or shared
  - Schedule dashboard PDF / email delivery
- Date range controls
  - Quick ranges (7d, 30d, 90d, YTD, custom)
  - Compare-to-previous-period toggle
  - Compare-to-same-period-last-year toggle
- Export
  - Raw event data (CSV / NDJSON, with row limit)
  - Computed metrics (CSV)
  - Dashboard PDF

---

## Public surface

None, this module is admin / product-team only. Optional: end-user-facing "your activity stats" (e.g., reading streaks, items created) is a sub-feature that can be toggled.

---

## Admin surface

- Dashboard home (configurable widget grid)
- Cohort analysis screen
- Funnel builder + analysis screen
- Event explorer
- Segment builder
- User drill-down
- Settings panel (event tracking config, sample-rate, retention)

---

## Settings

- Configurable: event sample rate (default 100%, sample down only at scale)
- Configurable: PII fields excluded from event payloads
- Configurable: event retention window (default 24 months)
- Configurable: default time zone for cohort buckets
- Toggle: end-user-facing personal stats (default: off)
- Configurable: which events are "core" (always tracked) vs. "extended" (optional)

---

## Roles & permissions

- **Admin / product manager:** full access
- **Analyst (read-only):** view all dashboards but cannot edit shared dashboards or change settings
- **Owner of dashboard:** can edit / share / delete their dashboards
- **End user:** no access; optionally sees their own personal stats if enabled

---

## Platform interactions

### Events consumed (this module is primarily a consumer)
Listens to events from every module that emits them. The convention is that every module's emitted events are mirrored into the analytics store. The integrating project wires the bus. Examples:
- `user.created`, `user.login`, `user.deactivated` (from `user-management`)
- `subscriber.created`, `subscription.activated`, `subscription.cancelled` (from `subscribers`)
- `feedback.submitted` (from `feedback`)
- `feature_request.voted`, `feature_request.shipped` (from `feature-requests`)
- Any custom event the integrating project defines

### Events emitted
- `analytics.report_exported`, payload includes report type, date range, filters, requester.
- `analytics.dashboard_shared`
- `analytics.alert_triggered`, when a configured metric crosses a threshold.

### Hard dependencies
- An event source, events must exist for this module to do anything useful.
- A query engine capable of aggregations at scale (the project picks: same DB, a dedicated columnar store, or a data warehouse).

### Soft dependencies
- `user-management`, for user identity in drill-down and segmentation.
- `tenant-management`, for tenant-scoped analytics in multi-tenant projects.
- `audit-log`, different concern (forensic vs. behavioral) but the same event source can feed both.

### Shared entities
- Owns `event`, `metric`, `cohort`, `funnel`, `segment`, `dashboard`.
- References `user`, `tenant` by ID.

---

## Considerations & edge cases

### Other considerations

- **Event consistency:** the module is only as good as the events it receives. Define an event-naming convention (`<module>.<verb-past-tense>`) and a required-payload-shape policy up front.
- **PII in events:** events naturally leak PII (emails, names, content). Define a redaction policy and enforce it at write time.
- **GDPR right-to-deletion:** deleting a user typically requires either deleting all their events (loses cohort accuracy) or anonymizing the user ID in events (preserves aggregates). Default to anonymization with the original user ID hashed to a stable but unlinkable identifier.
- **Sample-rate decisions:** sampling preserves aggregates at scale but breaks per-user drill-downs. Sample at the event-volume level, not the user level.
- **Time-zone semantics in cohorts:** "Day 7 retention" depends on the boundary day definition, UTC, user-local, or platform-local. Pick one and document.
- **Funnel sequencing tolerance:** strict vs. loose ordering (must steps happen in order? within how long?). Default to loose with an "any-order" toggle.
- **"Active user" definition drift:** what counts as "active" varies (login? action? meaningful action?). Make this configurable but use a sensible default and document it visibly so the metric stays interpretable.
- **Sampling bias in segments:** if a segment's defining event is rare, the segment is small and unstable. Surface confidence intervals on segment metrics.
- **Survivorship bias in cohorts:** users who churned aren't in the cohort by definition past their churn date, make sure the math handles this correctly.
- **Real-time vs. batch:** real-time dashboards are expensive; many product teams are fine with hourly or daily refresh. Default to daily; offer real-time only for select metrics.
- **Forecasting and ML:** churn prediction, LTV forecasting, anomaly detection, out of v1 scope; sub-features for v2+.

---

## Configuration variables

- **Event store backend**, same DB, a dedicated DB, a columnar store, a data warehouse, or an external analytics platform
- **Tenant resolution strategy**
- **Time zone for cohort bucketing**
- **PII redaction rules**
- **Refresh cadence**, real-time / hourly / daily
- **Sample rate**, 100% / 10% / custom
- **"Active user" definition**

---

## Out of scope

- Forensic audit (who-did-what-when for compliance), `audit-log`.
- A/B testing infrastructure, separate concern, separate module.
- Email or in-app marketing automation triggered by behavior, `marketing-campaigns` does that, this module surfaces the signal.
- Push notifications based on user behavior, separate concern.
- Predictive ML (churn prediction, LTV forecast), out of v1.
- Financial analytics (MRR, ARR, revenue), `subscribers` owns those.
- Marketing-attribution analytics (where users came from, channel ROI), a marketing-specific dashboard concern; could live here or be its own module.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. What's the event store, same DB as the application, a dedicated columnar store, or a hosted data warehouse?
2. Real-time, hourly, or daily refresh cadence?
3. What sample rate (100% / 10% / custom) for high-volume events?
4. What's the 'active user' definition (login? any action? a meaningful action?), affects every metric downstream.

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
