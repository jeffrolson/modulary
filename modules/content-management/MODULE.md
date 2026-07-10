---
slug: content-management
summary: "CMS-style content authoring for pages, posts, and structured blocks with versioning, draft/published states, scheduling, and approval workflow."
category: "Content & Branding"
tags: [cms, content, pages, posts, blocks, publishing, versioning]
version: 0.1.0
author: Modulary examples
status: draft
---

# Module: Content Management

## Identity

- **Slug:** `content-management`
- **Category:** Content & Branding
- **Tags:** cms, content, pages, posts, blocks, publishing, versioning
- **One-line purpose:** CMS-style content authoring for pages, posts, and structured blocks with versioning, draft/published states, scheduling, and approval workflow.

---

## What this module provides

- Content types
  - Pages (long-form, hierarchical, with parent/child structure)
  - Posts (chronological, taggable, like blog articles)
  - Snippets (small reusable pieces injected into other content)
  - Structured blocks (custom content types defined per project, e.g., "case study", "release notes", "help article")
- Authoring
  - Rich-text editor with block-based composition (headings, paragraphs, lists, quotes, callouts, code blocks, images, embeds, tables, custom blocks)
  - Markdown source toggle
  - Auto-save with conflict detection
  - Co-authoring (optional v2, basic locking in v1)
  - Embedded media (images, videos, audio, PDFs)
  - Internal cross-links (link to other content by ID, not URL, survives URL changes)
- Versioning
  - Every save creates a version
  - Diff view between any two versions
  - Restore to prior version
  - Branch / fork for substantial edits (advanced)
- Lifecycle states: `draft → review → approved → scheduled → published → unpublished → archived`
  - Approval workflow toggleable per content type
  - Multi-reviewer requirement configurable
- Scheduling
  - Schedule publish at future timestamp
  - Schedule unpublish (auto-take-down)
  - Calendar view of scheduled content
- Metadata
  - Title, slug, excerpt, hero image
  - SEO: meta title, meta description, OG image, canonical URL, robots directives
  - Categories + tags
  - Author(s)
  - Custom fields per content type
- Localization
  - Translations per content piece (configurable: required / optional locales)
  - Translation status tracking
  - Side-by-side translation view
  - Auto-translation suggestion (optional, with human review required)
- Media library
  - Upload, tag, search images / video / files
  - Image variants (auto-generated thumbnails, responsive sizes)
  - Alt text required (accessibility enforcement)
- Templates
  - Predefined layouts per content type
  - Per-tenant template variants (using `brand-studio` tokens)
- Public rendering
  - Render content on public-facing routes
  - Configurable URL patterns per content type
  - Sitemap auto-generation
  - RSS / JSON feed auto-generation for post-type content
- Admin actions
  - Bulk publish / unpublish / archive
  - Bulk re-tag / re-categorize
  - Duplicate
  - Export (Markdown / HTML / JSON)
  - Import (Markdown / HTML / JSON, with mapping wizard)
- Search + filter (admin)
  - Sort by: title, author, status, modified date, published date, view count
  - Filter by: type, status, author, category, tag, locale, time window, published-this-period
  - Full-text search across title + body

---

## Public surface

- Rendered content pages on configurable routes
- Search across published content (optional)
- RSS / JSON feeds
- Sitemap
- Per-content social-share metadata (Open Graph and per-network card tags)

---

## Admin surface

- Content list (table view with filter sidebar)
- Editor (rich-text + sidebar metadata panel)
- Media library
- Schedule calendar
- Translation manager
- Approval queue (if workflow enabled)
- Template manager

---

## Settings

- Toggle: approval workflow (default: off; small teams skip it)
- Configurable: minimum reviewers per approval (default: 1)
- Toggle: scheduled publishing enabled (default: on)
- Configurable: locales supported
- Toggle: auto-translation suggestion (default: off)
- Configurable: URL patterns per content type
- Configurable: SEO defaults (title format, description fallbacks)
- Toggle: enforce alt text on images (default: on)
- Configurable: media upload size limit (per file, total per tenant)
- Toggle: enable RSS / JSON feed for post-type content

---

## Roles & permissions

- **Author:** create, edit own content, submit for review
- **Editor:** edit any content, schedule, publish
- **Reviewer:** approve / reject in workflow
- **Admin:** full access including settings
- **Read-only:** view all content but no mutations
- **Public:** read published content; depending on settings, may see drafts via preview links

---

## Platform interactions

### Events emitted
- `content.created`, payload includes ID, type, author.
- `content.updated`
- `content.published`, payload includes URL, scheduled vs. immediate.
- `content.unpublished`
- `content.archived`
- `content.submitted_for_review`
- `content.approved` / `content.rejected`
- `content.translated`
- `content.deleted`

### Events consumed
- `user.deleted` (from `user-management`), reassigns authored content per policy (anonymize, transfer to system user, delete).
- `tenant.deleted`, cascades content per policy.
- `feature_request.shipped` (from `feature-requests`), optional: auto-suggest creating release notes content.

### Hard dependencies
- Storage backend for media.
- Database for content and versions.

### Soft dependencies
- `user-management`, for authoring and roles.
- `tenant-management`, for per-tenant content scoping.
- `brand-studio`, for templates and rendering tokens.
- `audit-log`, for forensic trail of publish / unpublish actions.
- `marketing-campaigns`, to send post-publish emails to subscribers.
- `engagement-analytics`, for view-count and engagement tracking on content.

### Shared entities
- Owns `content`, `content_version`, `media_asset`, `content_translation`.

---

## Considerations & edge cases

### Other considerations

- **Rich-text editor choice:** candidate editor libraries differ in trade-offs. Editor choice locks in the data model (HTML vs. structured JSON). Decide deliberately.
- **URL stability:** changing slugs breaks SEO. Implement slug history with redirects from old to new (301).
- **Draft preview security:** preview links must be unguessable tokens; never expose draft content via predictable IDs.
- **Race condition on co-editing:** in v1, simple lock-with-warning is fine ("X is editing this, last save 12 minutes ago"). Real-time co-editing is a v2+ ambition.
- **Localization completeness:** publishing in language A while language B is stale is common; surface staleness clearly per locale.
- **Media SEO:** alt text enforcement is a soft win for accessibility AND search ranking; default to required.
- **GDPR for authors:** when a user is deleted, their authored content typically survives (it has value beyond the individual); attribution becomes anonymous or transfers to a system user.
- **Backup of versions:** content versions can grow large; offer pruning of versions older than N months while preserving the latest M.
- **Cache invalidation on publish:** publishing must invalidate CDN caches; integrate with the CDN's invalidation API.
- **Scheduled-publish reliability:** the scheduler must be reliable, content scheduled for 9am on a launch day must publish at 9am. Run as a high-priority cron with alerting on misses.
- **Search index sync:** if the platform has full-text search, content changes must update the index, async with retry, never blocking the publish action.

---

## Configuration variables

- **Storage backend**, media uploads
- **CDN**, for content delivery and image optimization
- **Rich-text editor library**, the consuming project picks; the choice locks in the content data model
- **Locales supported**
- **URL pattern per content type**
- **Search backend**, if full-text search is desired (relational-store full-text, a self-hosted search index, or a hosted search service)
- **Translation provider**, optional; for auto-suggest

---

## Out of scope

- E-commerce / product catalog, different concern.
- Forum / threaded discussion content, different concern.
- User-generated content moderation at scale, could be a sub-feature; for serious UGC needs, a dedicated moderation module.
- Marketing automation triggered by content events, `marketing-campaigns`.
- Authentication for paywalled content, handled by auth + `subscribers`.
- Comments on content, could be a sub-feature, but typically a separate `comments` module.
- A static-site export, out of v1; possible v2 if there's demand.


---

## Implementation Readiness

**Sufficient for an AI coding tool at project kickoff?** Yes. The feature list, admin/public surfaces, platform interactions, settings, and edge cases above, paired with the project's chosen stack, are enough for an AI coding tool to produce a v1 build of this module.

**Clarifying questions the AI coding tool should ask before starting:**
1. Which rich-text editor library, and does the project prefer HTML or structured-JSON content?
2. Which locales are supported at v1?
3. Is the approval workflow required at v1, or single-author publish?
4. What's the search backend for content (relational-store full-text, a self-hosted search index, or a hosted search service)?

**What this MODULE.md intentionally leaves to the AI coding tool (because they're stack-dependent):** database schema specifics, API endpoint paths and shapes, file/directory placement within the project, UI library / component choices, exact wireframes. The Configuration Variables section above lists the named decisions the AI coding tool must surface; the answers above clarify the more open questions.
