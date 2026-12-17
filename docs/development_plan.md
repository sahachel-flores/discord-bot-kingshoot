# Kingshot Alliance Assistant — Development Plan

This document refines the milestones in `project_description.md` into smaller,
sequentially deliverable phases. Each phase ends with something runnable and
tested. Phases are ordered by dependency; do not skip ahead without approval
(per Section 14 of the project description).

## Prototype-first principle

The priority is a **working prototype first**: simple, runnable, and easy to
extend later — not a feature-complete product.

- Build **vertical slices**: one command working end-to-end (command → service
  → DB → Discord) before polishing it.
- Keep the seams (services, repositories, a single permission helper,
  DB-backed scheduler) so features can be added later, but do **not** build
  abstractions or UI for features we don't have yet (no rotating events, no
  custom-interval UI, no role manager yet).
- **Prototype = Phases 1–5b with owner-only access.** Phases 6a/6b are
  post-prototype hardening (role permissions, Docker, deployment prep).
- Tests focus on core business logic (recurrence, rendering, delivery
  idempotency), not Discord UI glue.
- SQLite single file, in-process scheduler, no extra infrastructure.

---

## 1. Assessment of the Project Description

### Strengths

- **Clear scope.** The three core concepts (Event / Template / Announcement) and
  the explicit "out of scope" list keep the build focused.
- **Right data-model idea.** Separating `Event`, `EventOccurrence`,
  `AnnouncementSchedule`, and `AnnouncementDelivery` matches how the domain
  actually works (event timing vs. announcement timing vs. individual sends).
- **Correct reliability posture.** "Database as source of truth, not in-memory
  jobs" plus restart recovery and idempotency is exactly right for a scheduler.
- **Honest tracking model.** Not pretending manual Kingshot posting is
  verifiable avoids a false feature.
- **Sensible stack.** SQLite + SQLAlchemy + Alembic + APScheduler + discord.py
  is proportionate for a small alliance bot and easy to deploy later.
- **Incremental milestones** already discourage a big-bang implementation.

### Risks and gaps to watch

1. **Recurring event expansion is the hardest hidden problem.** The doc says
   events support fixed recurring / rotating / manual / one-time. Real
   Kingshot usage narrows this (see the facts below): Bear Hunt is the only
   predictable event (every other day, two occurrences per Bear day), while
   every other event is created manually within the 4-day calendar window. We
   still need:
   - a concrete representation: a small JSON `recurrence` column on `Event`
     plus an `EventOccurrence` table,
   - a **materialization horizon** (keep the next ~4–5 days of occurrences
     generated, matching the in-game calendar visibility) so occurrences exist
     in time for 24h-before reminders without predicting too far ahead.
2. **Every-other-day anchoring (resolved).** Bear Hunt's every-2-days cycle
   uses an `anchor_date` — a date known to be a Bear Hunt day — supplied by the
   officer when the event is created. Days are generated as `anchor + 2n`. We
   should validate that the anchor is a sane current/future date.
3. **"Rotating schedules" is not needed for the current use case.** Only Bear
   Hunt is predictable and it is a fixed every-other-day rule; other events
   come from the 4-day calendar and are one-time entries. Defer or drop
   `rotating` unless a concrete Kingshot rotation appears later.

### Kingshot scheduling facts (confirmed with owner)

- Kingshot uses **UTC only** — all stored and displayed times are UTC. No
  display-timezone conversion is needed.
- Event calendar days roll over at **00:00 UTC**. Events default to starting
  at 00:00 UTC on the event date, but an event may require a specific time —
  every event can differ, so keep start time explicit per occurrence.
- **Bear Hunt** is the only predictable event: it occurs **every other day**
  with **two trap occurrences per Bear day at 01:00 UTC and 14:00 UTC**.
- The in-game calendar only reveals events **4 days ahead**, so officers
  create the other events manually within that 4-day window.
- Event durations are typically the same; a one-time event only needs its
  start date/time to generate the standard reminder offsets.
4. **Milestone 5 is too big for one step.** Delivery-record lifecycle
   (sync/recalculate) and actual scheduler runtime (send/recover/retry) are
   distinct problems; split into 5a and 5b so each can be tested in isolation.
5. **Pending vs. rendered content.** Decide whether delivery content is rendered
   at **send time** (template edits affect pending deliveries) or snapshotted at
   schedule time. Recommend: render at send time for automatic sends; explicit
   snapshot only if you later need audit trails.
6. **Command UX for multi-select schedules.** Discord slash options are limited;
   editing a set of intervals needs a deliberate UI (e.g., string option with
   comma-separated choices, or buttons/select menus in a follow-up message).
   Decide in Phase 4 before writing `/schedule edit`.
7. **Message limits.** Rendered announcements must be validated against the
   2000-character Discord limit, and the separate Kingshot copy message against
   the 300-character Kingshot alliance chat limit — not just variable names.
8. **No git repo yet.** The directory is not initialized as git. Phase 1 should
   include `git init`, `.gitignore`, and an initial commit.

### Recommended refinements to the plan

- Split Milestone 5 into **Phase 5a** (delivery model + reconciliation logic)
  and **Phase 5b** (APScheduler runtime + sending + recovery + retry).
- Split Milestone 6 into **Phase 6a** (permissions + error handling + status
  output) and **Phase 6b** (Docker, docs, deployment prep).
- Replace the three unvalidated recurring patterns with the two that actually
  occur in Kingshot: **recurring (Bear Hunt, every 2 days, two times per day)**
  and **one-time (everything else, scheduled from the 4-day calendar)**. Drop
  `rotating` for now.
- Add a tiny **Phase 0 decisions list** (Section 2) to resolve before coding
  the affected phases. None of them block Phase 1 foundation work.

---

## 2. Decisions to Confirm (with Recommendations)

| # | Decision | Status / Recommendation | Needed by |
|---|---|---|---|
| D1 | Timezone scope | **Resolved: UTC only.** Store and display everything in UTC (Kingshot's timezone); no conversion needed | Phase 3 |
| D2 | Recurrence representation | **Resolved for prototype.** Bear Hunt: `{"every_days": 2, "times_utc": ["01:00", "14:00"], "anchor_date": "YYYY-MM-DD"}` (anchor supplied by officer at creation). Other events: one-time, default start **00:00 UTC** on the event date, but an explicit start time can be set — every event can differ. `recurrence` JSON and per-occurrence `starts_at` stay extensible for future patterns | Phase 3 |
| D3 | Occurrence horizon | **Resolved:** default `OCCURRENCE_HORIZON_DAYS=5` (4-day calendar window + 1-day buffer), refreshed by a periodic job | Phase 3 |
| D4 | Rotating schedules | **Resolved: not needed.** Bear Hunt is the only predictable event; other events are manual/one-time. Drop or defer | Phase 3 |
| D5 | Render timing for pending deliveries | **Recommended: render at send time** from the referenced template (explained below) | Phase 5b |
| D6 | `/schedule edit` UX | **Resolved:** comma-separated choice list in one string option for the prototype (validated); upgrade to a select menu later if needed | Phase 4 |
| D7 | Template edit policy | Edits affect future sends; already-sent deliveries are immutable history | Phase 4 |
| D8 | Permissions | **Resolved:** prototype is owner-only via user-ID allowlist in `Settings` (`OFFICER_USER_IDS`), starting with the owner only. Keep one `is_officer()` helper so role-based expansion later is a config change, not a rewrite | Phase 2 / 6a |
| D9 | Retry policy | **Resolved:** up to 3 attempts with short backoff on transient Discord errors; then `failed` | Phase 5b |
| D10 | Repo name/location | Keep `discord-bot-kingshoot/` as repo root; app package `app/` per description | Phase 1 |

### D5 explained: when is the announcement text composed?

An announcement has a template, an event occurrence, and a delivery time. There
are two ways to handle the text:

1. **Snapshot at schedule time** — when the pending delivery record is created
   (e.g., a 24h-before reminder), render the template immediately and store
   the final message text on the delivery. The scheduler sends that stored
   text later.
2. **Render at send time** (recommended) — the delivery record stores only
   references (announcement, template, occurrence, schedule option). When the
   send time arrives, the bot renders the message using the template's content
   at that moment.

Why send-time rendering is recommended for the prototype:
- Simpler model: pending deliveries only need references + a timestamp; no
  duplicated message text to keep in sync.
- Fixing a template typo or rescheduling an occurrence automatically affects
  all pending reminders.
- `{time_until_event}` is computed from the actual moment of sending, so the
  message ("in 1 hour") is always accurate.

Trade-off: editing a template after scheduling changes what pending reminders
will say. If an audit trail of exact message text is ever needed, snapshotting
the rendered text on *sent* deliveries can be added later — not needed for the
prototype.
| D10 | Repo name/location | Keep `discord-bot-kingshoot/` as repo root; app package `app/` per description | Phase 1 |

---

## 3. Roadmap Overview

| Phase | Milestone | Goal | Key Deliverable |
|---|---|---|---|
| 1 | M1 | Bot foundation | Runnable bot with `/hello`, config, logging, tests |
| 2 | M2 | Database + templates | Alembic + Template CRUD via slash commands |
| 3 | M3 | Events + occurrences | Event CRUD + recurrence materialization |
| 4 | M4 | Announcements | Announcement CRUD + multiple schedules + rendering |
| 5a | M5 part 1 | Delivery lifecycle | AnnouncementDelivery model + sync/recalculate logic |
| 5b | M5 part 2 | Automated sending | APScheduler runtime + send + recovery + retry |
| 6a | M6 part 1 | Permissions + polish | Role checks, error handling, status views |
| 6b | M6 part 2 | Production readiness | Docker, README, deployment prep |

Each phase's "Acceptance" must be demonstrable in the dev Discord server.

**Phases 1–5b (with owner-only access) constitute the working prototype.**
Phases 6a–6b are post-prototype hardening.

---

## 4. Phase Details

### Phase 1 — Foundation (Milestone 1)

**Goal:** A bot that connects, serves `/hello`, reads config safely, logs
properly, shuts down gracefully, and has a working test harness.

**Tasks**
- `git init`, `.gitignore`, initial commit.
- Dependency setup (`requirements.txt` or `pyproject.toml`):
  - `discord.py`, `sqlalchemy[asyncio]`, `aiosqlite`, `alembic`,
    `apscheduler`, `pydantic-settings`
  - dev: `pytest`, `pytest-asyncio`
- `app/core/config.py` — `Settings(BaseSettings)` reading `.env`:
  `DISCORD_TOKEN`, `DISCORD_GUILD_ID`, `DATABASE_URL`, `OFFICER_USER_IDS`
  (owner-only allowlist for the prototype; role support comes in Phase 6a),
  `OCCURRENCE_HORIZON_DAYS` (default 5), `LOG_LEVEL`. All times are UTC, so
  no timezone setting is needed. Validate ID list types.
- `.env.example` (no real secrets).
- `app/core/logging.py` — standard logging setup, configurable level.
- `app/main.py` — process entry point: loads settings, configures logging,
  starts the bot, graceful shutdown on SIGINT/SIGTERM.
- `app/bot/client.py` — `KingshotBot`: bot construction, `setup_hook` loading
  command cogs and syncing commands to the dev guild.
- `app/bot/extensions.py` — auto-discovery and loading of command cogs under
  `app/bot/commands/`.
- `app/bot/commands/` + `/hello` cog.
- `tests/conftest.py`, `tests/test_config.py`; pytest config
  (`asyncio_mode = auto` with pytest-asyncio).
- Minimal `README.md` run instructions.

**Tests**
- Settings parsing/validation (malformed user IDs, horizon range).
- Smoke test that config loads from a temporary `.env`.

**Acceptance**
- `python -m app.main` connects to dev server; `/hello` replies.
- Ctrl+C triggers clean shutdown with a "shutdown complete" log.
- `pytest` passes; secrets are only in `.env`.

**Explicitly not in this phase:** database, any business commands.

---

### Phase 2 — Database and Templates (Milestone 2)

**Goal:** Persistent storage wired up with migrations; templates can be
created, edited, and listed through Discord commands.

**Tasks**
- `app/database/session.py` — async engine/sessionmaker from `DATABASE_URL`,
  session helper for services.
- `app/database/base.py` — declarative `Base`, timestamp mixin.
- `Template` model: `id`, `name` (unique), `content` (normal Discord message,
  ≤2000 chars), `kingshot_content` (copy message for Kingshot alliance chat,
  ≤300 chars), `is_active`, `created_at`, `updated_at`.
- Alembic init with async `env.py`; initial migration for `templates` and a
  follow-up migration adding `kingshot_content`.
- `app/database/repositories/template_repository.py` — CRUD, list, get by name.
- `app/services/template_service.py` — create/edit/list with validation:
  name uniqueness, template variable validation, and length limits for both
  `content` and `kingshot_content`.
- `app/services/template_variables.py` — registry of supported variables
  (`event_name`, `event_date`, `event_time`, `time_until_event`,
  `assigned_officer`), regex detection, unknown-variable error reporting.
- `app/core/permissions.py` — `is_officer(user)` checking the
  `OFFICER_USER_IDS` allowlist (owner-only for the prototype). Every
  management command starts with this check; role-ID support slots in later
  (Phase 6a) without changing callers.
- Slash commands `/template create`, `/template edit`, `/template list`
  (thin handlers delegating to the service), including `kingshot_content`.
- Service tests against in-memory SQLite.

**Tests**
- CRUD round-trip and uniqueness violation.
- Unknown variable rejection; multiple unknown variables reported.
- Editing content that introduces an unknown variable is rejected.
- `content` over 2000 chars and `kingshot_content` empty/over 300 chars rejected.
- Command handler smoke tests where practical (mock interaction).

**Acceptance**
- Creating a template persists across restart.
- Invalid template content returns a clear ephemeral error.
- Each template stores both the normal Discord message and the Kingshot copy
  message.


---

### Phase 3 — Events and Occurrences (Milestone 3)

**Goal:** Events and their concrete occurrences are modeled and managed:
predictable Bear Hunt is generated from an every-other-day rule (two traps per
Bear day), while all other events are created manually as one-time entries
from the 4-day in-game calendar. All times are UTC.

**Tasks**
- `Event` model: `id`, `name` (unique), `description`, `pattern_type`
  (`recurring` | `one_time`), `recurrence` (JSON, recurring only), `is_active`,
  timestamps. No timezone column — everything is UTC (D1).
- `EventOccurrence` model: `id`, `event_id`, `starts_at` (UTC), `ends_at`
  (optional UTC), `status` (`scheduled` | `cancelled` | `completed`),
  `source` (`generated` | `manual`); unique constraint on
  `(event_id, starts_at)` for generated occurrences.
- Recurrence engine (`app/services/recurrence.py`):
  - `recurring` (Bear Hunt): `{"every_days": 2, "times_utc": ["01:00", "14:00"],
    "anchor_date": "YYYY-MM-DD"}` → for each Bear day within the horizon, emits
    **two occurrences**, one at 01:00 UTC and one at 14:00 UTC. Occurrence days
    are `anchor_date + 2n` days (UTC calendar days).
  - `one_time` (all other events): one occurrence at the given date/time;
    default time is **00:00 UTC** on the event date, but an explicit time can
    be set. Events vary — future patterns get new `recurrence` shapes without
    changing the `EventOccurrence.starts_at`-based delivery model.
  - `rotating` / other patterns: out of scope for now (D4).
- Materialization: `sync_occurrences(event, horizon_days)` generates/upserts
  occurrences up to the horizon (default 5 days: 4-day calendar window + 1-day
  buffer). A periodic job re-runs it so the window rolls forward. Skips
  duplicates by unique key; never rewrites past occurrences.
- `EventService`: add/edit/list/deactivate; changing an event's timing, anchor,
  or an occurrence's time calls the `recalculate_for_event(...)` hook
  (implemented in Phase 5a).
- Slash commands `/event add`, `/event edit`, `/event list` (list shows the
  next upcoming occurrence; for Bear Hunt show both trap times).
- Verify `/event add` defaults + validation: one-time dates must be within the
  next 4 days for non-Bear events (warn or reject if the calendar cannot know
  them yet — confirm desired behavior).

**Tests**
- Bear Hunt rule generates two occurrences per Bear day at 01:00 and 14:00 UTC
  on alternating days from the anchor date (check multiple days across the
  horizon).
- One-time event creates exactly one occurrence at 00:00 UTC by default, and at
  an explicit time when provided.
- Sync is idempotent: re-running produces no duplicates.
- Cancelling/deactivating an event updates occurrence status.
- Changing the anchor date regenerates the correct alternating days.

**Acceptance**
- `/event add` for Bear Hunt creates occurrences for the next 5 days, two per
  Bear day, at 01:00 and 14:00 UTC.
- `/event add` for a one-time event on the calendar creates the 00:00 UTC
  occurrence; `/event list` shows it.
- Rescheduling an occurrence updates it rather than duplicating it.

---

### Phase 4 — Announcements and Generation (Milestone 4)

**Goal:** Announcements connect event + template + channel + multiple schedule
options, and can produce correctly rendered message content.

**Tasks**
- `Announcement` model: `id`, `name` (unique), `event_id`, `template_id`,
  `channel_id`, `is_active`, timestamps.
- `AnnouncementSchedule` model: `id`, `announcement_id`, `minutes_before`
  (0 = at event start), unique `(announcement_id, minutes_before)`.
- Schedule option catalog (constants): 0, 15, 30, 60, 360, 720, 1440 minutes;
  extensible to custom values later.
- `AnnouncementService`: create/edit/list/delete/deactivate; validate referenced
  event/template; store schedule options; validate the channel is sendable.
- Rendering service (`app/services/renderer.py`):
  - substitute supported variables using the relevant occurrence, all times
    rendered in UTC, for both `content` and `kingshot_content`,
  - format `time_until_event` deterministically (define human-readable format),
  - reject unknown variables,
  - enforce the 2000-character Discord limit on `content` and the
    300-character Kingshot alliance chat limit on `kingshot_content`
    (checked on the rendered result).
- Slash commands:
  - `/announcement create | edit | list | generate | status | delete`
  - `/schedule list | edit` (inspect/edit an announcement's options)
- `/announcement generate`: ephemeral rendered preview of both the normal
  message and the shorter Kingshot copy message for manual copy. No channel
  message is sent for generation.

**Tests**
- Rendering with all variables, including empty/optional cases.
- Unknown variable and over-length rejection for both message bodies.
- Adding/removing schedule options updates the set; duplicates rejected.
- Rendered output correct at different `minutes_before` contexts.

**Acceptance**
- Create an announcement with 3 intervals via commands; `/schedule list`
  shows them; `/announcement generate` produces the expected text for both the
  normal message and the Kingshot copy.

**Note:** `AnnouncementDelivery` records and actual sending are intentionally
deferred to Phase 5; adding schedule options in Phase 4 only stores
configuration. One announcement applies to all occurrences of its event (both
Bear traps share the same template/channel, offsets counted from each trap's
start time). If two traps ever need different wording or channels, create two
announcements on the same event — no schema change needed.


---

### Phase 5a — Delivery Lifecycle (Milestone 5 part 1)

**Goal:** The database accurately reflects which deliveries should occur, and
reconciliation keeps it correct across edits/cancellations.

**Tasks**
- `AnnouncementDelivery` model: `id`, `announcement_id`, `occurrence_id`,
  `schedule_id`, `scheduled_for` (UTC), `sent_at`, `status`
  (`pending` | `sent` | `failed` | `cancelled`), `attempt_count`,
  `last_error`, timestamps.
  - Unique constraint `(occurrence_id, schedule_id)` as the idempotency key.
- `DeliveryService` / `ScheduleService`:
  - `sync_for_announcement(announcement)` — compute delivery times
    (`occurrence.starts_at - minutes_before`) for future occurrences; create
    pending deliveries; never duplicate.
  - Removing a schedule option marks its pending deliveries `cancelled`
    (history retained).
  - `recalculate_for_occurrence(occurrence)` — move pending deliveries when
    occurrence time changes; if the new time is in the past beyond a grace
    window, mark `cancelled`/`failed` rather than sending late.
  - Cancelled occurrence/announcement cancels pending deliveries.
- Wire Event/Announcement service mutations to these sync functions.

**Tests**
- Schedule add creates one pending delivery per future occurrence.
- Schedule removal cancels pending, keeps sent history.
- Occurrence reschedule moves pending times in place.
- Unique constraint blocks duplicates under repeated sync.
- Deactivating announcement/event cancels pending.

**Acceptance**
- After any edit, DB shows a clean, duplicate-free set of pending deliveries
  with correct UTC times.

---

### Phase 5b — Automated Sending and Recovery (Milestone 5 part 2)

**Goal:** Pending deliveries are sent to Discord exactly once per delivery
slot, surviving restarts, rate limits, and transient errors.

**Tasks**
- Scheduler runtime (`app/scheduler/`):
  - `AsyncIOScheduler` started in `setup_hook`, shut down on shutdown event.
  - On startup: load pending deliveries with `scheduled_for <= now + lookahead`
    and register one-shot jobs; apply a bounded grace window for slightly
    overdue deliveries.
  - Periodic reconciliation job (~60s) registers any pending delivery missing
    a job — the safety net for restarts and clock drift.
- Delivery runner (`app/services/delivery_runner.py`):
  - Atomic claim before rendering/sending (e.g.
    `UPDATE ... WHERE status='pending'` transition guard / single-writer lock).
  - Render both message bodies at send time (D5), send the normal Discord
    message first, then the Kingshot copy message immediately after, to the
    stored channel.
  - Success: `status='sent'`, `sent_at=now`.
  - Transient errors (rate limit, 5xx, timeout): retry up to 3 attempts with
    short backoff, then `failed` with `last_error`.
  - Permanent errors (channel deleted, missing permissions): `failed` with the
    error recorded and logged clearly.
- Duplicate prevention: status transition guard + unique key; never touch
  `sent` rows.
- Graceful shutdown waits briefly for in-flight sends, then exits.

**Tests**
- Runner sends once and marks sent (mocked channel).
- Claim guard prevents double-send when two workers see the same row.
- Retry/backoff advances attempts and reaches `failed`.
- Recovery loader re-registers pending deliveries after a simulated restart.
- Cancelled deliveries are never picked up.

**Acceptance**
- A test announcement scheduled ~1 minute ahead sends exactly once in the dev
  channel.
- Kill and restart the bot between scheduling and send time; delivery still
  occurs exactly once.
- Rescheduling moves the actual send; cancellation prevents it.


---

### Phase 6a — Role Permissions and Error Handling (Milestone 6 part 1) — post-prototype

**Goal:** Expand the prototype's owner-only allowlist into configurable
officer-vs-member permissions; errors are user-friendly; delivery status is
visible to officers.

**Tasks**
- Extend `app/core/permissions.py` to also accept configured officer role IDs
  (`OFFICER_ROLE_IDS`) while keeping the user-ID allowlist working (no
  hardcoded role names).
- Revisit member access (e.g., `/announcement list` and
  `/announcement generate` where permitted).
- Global error handler: validation errors surfaced as ephemeral messages;
  unexpected exceptions logged with context.
- `/announcement status` shows delivery records with statuses, attempts, and
  last error.
- Tests for role checks and error handler behaviour (mocked interactions).

**Acceptance**
- Member attempting an officer command receives a clear denial.
- Officer can see recent delivery history and failures.

---

### Phase 6b — Production Readiness (Milestone 6 part 2)

**Goal:** Project is reproducible, documented, and container-ready for a later
AWS move.

**Tasks**
- `Dockerfile` and `docker-compose.yml` (bot service + volume for SQLite data,
  `.env` injection via env file).
- `README.md` updated: setup, commands reference, permissions, running tests,
  deployment notes.
- `.env.example` finalized and verified against `Settings`.
- Alembic migration run path documented (run on deploy/startup).
- Test suite green.
- Pre-deployment checklist (separate dev/prod Discord app config, token
  rotation, DB backup, UTC date/time formatting).
- Deploy to AWS Lightsail/EC2 is **a future task**, not part of this phase.

**Acceptance**
- `docker compose up` runs the bot with a mounted volume and provided env.
- Clean clone + README instructions reproduce a working dev setup.

---

## 5. Technical Conventions

1. **Layering:** Discord command cogs are thin; validation/workflow lives in
   `app/services/*`; SQL lives in `app/database/repositories/*`. No ORM
   queries in cogs.
2. **Async database access:** one async session per operation; no long-lived
   sessions shared across requests or scheduler callbacks.
3. **Time:** UTC everywhere — Kingshot uses UTC for event days (00:00 UTC
   rollover) and Bear Hunt trap times (01:00 / 14:00 UTC). Store
   `DateTime(timezone=True)` in UTC and render UTC in messages.
4. **Idempotency:** unique keys on occurrences and deliveries; state
   transitions enforced in code and, where possible, in SQL.
5. **Scheduler:** APScheduler is a trigger mechanism only; DB rows are the
   source of truth. Startup load + periodic reconciliation guarantee eventual
   execution.
6. **Testing:** services tested with in-memory SQLite and injected `now` where
   time matters; Discord interaction tests mock the interaction object.
7. **Config:** all environment-dependent values via `Settings`; never read
   `os.environ` directly in our code.
8. **No speculative abstractions:** create modules/entities only when the
   current phase needs them (as the project description instructs).
9. **Cogs:** one module per command group under `app/bot/commands/`, each
   exporting an async `setup(bot)` function; `app/bot/extensions.py`
   discovers and loads them automatically.

---

## 6. Risks and Mitigations

| Risk | Mitigation |
|---|---|
| Wrong Bear Hunt anchor/alternating days | Store explicit `anchor_date`; unit tests over multiple days across the 5-day horizon |
| Duplicate sends on restart or overlap | Unique keys + atomic status claim + immutable sent rows |
| Missed sends while process was down | Startup recovery + periodic reconciliation |
| Race between scheduler and reconciliation job | Repository-level state transition guard (`pending` -> `sending` -> `sent`) |
| Discord rate limits / errors | `discord.HTTPException` handling, bounded retries, logged `last_error` |
| Template edits changing past history | Deliveries immutable after send; only future sends affected |
| Scope creep / over-engineering | Phases gate each feature; out-of-scope list in description |
| Event created outside the 4-day calendar window | Validate/warn on one-time event dates beyond the horizon; Bear Hunt is the only recurring event |

---

## 7. Definition of Done (per phase)

A phase is done when:
- [ ] Implementation matches the task list.
- [ ] Tests for the phase pass (`pytest`).
- [ ] New behavior is manually verifiable in the dev Discord server.
- [ ] Any new migration is committed and works from a clean DB.
- [ ] Documentation/README is updated if commands or config changed.
- [ ] No secrets, tokens, or `.env` files are tracked by git.

