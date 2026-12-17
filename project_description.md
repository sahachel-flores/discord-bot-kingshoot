# Project Scope: Kingshot Alliance Assistant

## 1. Project Overview

### Project Name
Kingshot Alliance Assistant

### Purpose
Build a Python-based Discord bot that helps Kingshot alliance officers manage event announcements and automated reminders.

The bot will allow officers to configure events, create reusable announcement templates, select multiple announcement schedules, and automatically publish messages to designated Discord channels.

The primary goal is to reduce manual work, improve communication, and make alliance event coordination more consistent.

### Important Context
The bot will operate through Discord only. It will not integrate directly with the Kingshot game.

Officers will use the bot to generate and manage announcements in Discord. They will manually copy messages from Discord and post them in the Kingshot alliance chat when necessary.

## 2. Project Goals

The initial version should:

1. Manage alliance events and their schedules.
2. Provide reusable announcement templates.
3. Allow one announcement configuration to have multiple delivery schedule options.
4. Automatically send announcements and reminders to designated Discord channels.
5. Allow officers to manage events and announcements through Discord slash commands.
6. Track announcement delivery status.
7. Recover scheduled announcements after a bot restart.
8. Provide a modular, maintainable architecture that can be expanded later.

## 3. Core Concepts

The application should be built around three primary concepts:

### Event
Represents an actual Kingshot event.

Examples:
- Bear Hunt
- Castle Battle
- Foundry
- Canyon Clash

An event defines when the activity takes place.

Events must support different scheduling patterns:
- Fixed recurring schedules
- Rotating schedules
- Manually scheduled events
- One-time events

An event should be separate from its announcement configuration.

### Template
Represents the reusable content used to generate an announcement.

Templates should support dynamic variables, such as:
- `{event_name}`
- `{event_date}`
- `{event_time}`
- `{time_until_event}`
- `{assigned_officer}` (only if assignment functionality is introduced later)

Templates should be reusable across multiple announcements.

### Announcement
Represents the central configuration connecting an event, a template, a Discord channel, and one or more delivery schedules.

For example:

**Announcement:** Bear Hunt Reminders

- Event: Bear Hunt
- Template: Bear Hunt Reminder
- Channel: #event-reminders
- Schedule options:
  - 24 hours before
  - 1 hour before
  - 15 minutes before

One announcement must support multiple schedule options. Users should not need to create separate announcements for each reminder interval.

## 4. Functional Requirements

### 4.1 Event Management

Officers should be able to:

- Create an event.
- Edit an event.
- List existing events.
- Cancel or deactivate an event.
- Configure event scheduling patterns.
- Update the date and time of an event occurrence.

Event scheduling and announcement scheduling must remain separate concepts.

For example:
- Event scheduling determines when Bear Hunt takes place.
- Announcement scheduling determines when its reminders are delivered.

When an event occurrence changes, all associated pending announcement deliveries must be recalculated.

### 4.2 Template Management

Officers should be able to:

- Create templates.
- Edit templates.
- List available templates.
- Associate templates with announcements.

Templates should support dynamic variable substitution.

The system should validate templates and identify unsupported variables before activation.

### 4.3 Announcement Management

Officers should be able to:

- Create announcements.
- Edit announcements.
- List announcements.
- Generate announcement content for manual copying.
- View announcement status.
- Delete or deactivate announcements.

Creating an announcement should allow the officer to select:

1. Announcement name.
2. Event.
3. Template.
4. Discord destination channel.
5. One or more delivery schedule options.

The announcement should be the central configuration object.

### 4.4 Schedule Management

The schedule functionality should manage delivery timing associated with announcements.

Users should be able to:
- View configured schedules.
- Edit schedule options.
- Select multiple delivery intervals for an announcement.

Initial schedule options should include:
- At event start.
- 15 minutes before.
- 30 minutes before.
- 1 hour before.
- 6 hours before.
- 12 hours before.
- 24 hours before.

The system should allow future expansion to custom intervals.

Adding a schedule option should create the corresponding pending deliveries.

Removing a schedule option should cancel its associated pending deliveries, without deleting delivery history.

### 4.5 Automated Announcement Delivery

The bot should:

- Automatically deliver announcements at their configured times.
- Support multiple deliveries for one announcement.
- Track delivery status.
- Prevent duplicate deliveries.
- Handle event rescheduling and cancellation.
- Recover pending deliveries after a restart.
- Log delivery failures and support retries where appropriate.

The database must be the source of truth. In-memory scheduler jobs must not be the only record of scheduled work.

### 4.6 Announcement Tracking

Each delivery should have a status, such as:

- Pending
- Sent
- Failed
- Cancelled

The system should distinguish between:

- A message generated for manual copying.
- A message successfully sent to Discord.
- A message manually posted by an officer in Kingshot.

The bot cannot verify whether an officer actually posted a message in Kingshot. Do not represent manual posting as automatically verified.

## 5. Discord Command Structure

Keep the command structure straightforward and avoid redundant commands.

### Event Commands

`/event`
- `add`
- `edit`
- `list`

### Template Commands

`/template`
- `create`
- `edit`
- `list`

### Announcement Commands

`/announcement`
- `create`
- `edit`
- `list`
- `generate`
- `status`
- `delete`

### Schedule Commands

`/schedule`
- `list`
- `edit`

Schedule configuration should primarily belong to an announcement. The schedule command group should provide a convenient way to inspect and modify those settings, not introduce an unrelated reminder system.

### Commands Removed from the Original Proposal

Do not implement:
- `/event schedule`
- `/event assign`
- `/template show`
- `/template generate`
- Standalone `/reminder` commands

Avoid introducing commands that duplicate existing functionality.

## 6. Data Model and Architecture

Use a modular monolithic architecture.

The initial database entities should include:

### Event
Stores event definitions and scheduling configuration.

### EventOccurrence
Represents an individual occurrence of an event, including its actual date, time, and status.

### Template
Stores reusable announcement templates.

### Announcement
Connects an event, template, Discord channel, and announcement configuration.

### AnnouncementSchedule
Stores multiple delivery timing options belonging to one announcement.

Relationship:
- One Announcement can have multiple AnnouncementSchedule records.

### AnnouncementDelivery
Tracks individual delivery instances.

Stores information such as:
- Associated announcement.
- Associated event occurrence.
- Associated schedule option.
- Scheduled delivery time.
- Actual delivery time.
- Delivery status.
- Attempt count.
- Error information when applicable.

Relationship:
- One Announcement can have multiple deliveries.
- Each delivery belongs to an announcement and its applicable event occurrence.

Use appropriate database constraints and idempotency mechanisms to prevent duplicate deliveries.

Do not create unnecessary entities or abstractions without a clear requirement.

## 7. Technology Stack

Recommended initial stack:

| Component | Technology |
|---|---|
| Language | Python |
| Discord API | discord.py |
| Database | SQLite |
| ORM | SQLAlchemy |
| Database migrations | Alembic |
| Async database support | aiosqlite |
| Scheduling | APScheduler |
| Configuration | Pydantic Settings |
| Testing | pytest |
| Containerization | Docker |

Keep the database configuration abstracted so SQLite can eventually be replaced with PostgreSQL without redesigning the application.

## 8. Project Structure

Use a modular structure that separates responsibilities.

Suggested organization:

```text
kingshot-assistant/
├── app/
│   ├── bot/
│   │   ├── commands/
│   │   └── events/
│   ├── core/
│   │   └── config.py
│   ├── database/
│   │   ├── models/
│   │   ├── repositories/
│   │   └── migrations/
│   ├── services/
│   │   ├── event_service.py
│   │   ├── template_service.py
│   │   ├── announcement_service.py
│   │   └── schedule_service.py
│   ├── scheduler/
│   └── main.py
├── tests/
├── .env.example
├── .gitignore
├── Dockerfile
├── docker-compose.yml
├── requirements.txt
└── README.md
```

This is a starting point, not a requirement to create every file immediately. Introduce modules as the functionality requires them.

## 9. Permissions and Roles

The bot should distinguish between alliance officers and regular members.

Initial permission model:

**R4/R5 officers**
- Create and edit events.
- Manage templates.
- Create and edit announcements.
- Manage announcement schedules.
- View delivery status.

**Regular members**
- View available announcements.
- Retrieve generated announcement content where permitted.

Use Discord role IDs or configurable role mappings rather than hardcoding role names throughout the application.

## 10. Reliability and Operational Requirements

The application must:

- Use UTC internally for stored timestamps.
- Support a configurable display timezone.
- Recover pending deliveries after restarts.
- Avoid duplicate announcements.
- Handle event cancellations and rescheduling.
- Log errors and delivery attempts.
- Validate user input.
- Handle Discord API errors and rate limits.
- Shut down gracefully.
- Keep secrets and tokens outside source control.

The bot should support separate development and production Discord configurations.

## 11. Development and Hosting Strategy

### Initial Development
Run the bot locally on the development machine.

Use a separate Discord development server to test commands and announcements without affecting the actual alliance.

The bot will only operate while the local computer and process are running.

### Future Deployment
Once the core functionality is stable, deploy to AWS.

A small VPS through AWS Lightsail or an appropriate EC2 instance should be sufficient for the initial workload.

Docker compatibility should be considered early, but production deployment is not part of the initial development milestone.

## 12. Development Milestones

Build incrementally. Do not implement the entire application in one step.

### Milestone 1: Foundation
- Set up Python project.
- Configure discord.py.
- Configure environment variables.
- Implement bot startup and graceful shutdown.
- Add a basic `/hello` command.
- Establish logging and testing.

### Milestone 2: Database and Templates
- Configure SQLAlchemy and SQLite.
- Set up Alembic.
- Implement Template model and repository.
- Implement template creation, editing, and listing.

### Milestone 3: Event Management
- Implement Event and EventOccurrence models.
- Implement event creation, editing, and listing.
- Support initial event scheduling patterns.

### Milestone 4: Announcement Management
- Implement Announcement model.
- Connect events, templates, and Discord channels.
- Support multiple schedule options per announcement.
- Implement announcement generation and variable substitution.

### Milestone 5: Automated Scheduling
- Implement AnnouncementSchedule and AnnouncementDelivery.
- Schedule and send Discord announcements.
- Handle cancellation and rescheduling.
- Prevent duplicate deliveries.
- Implement restart recovery.

### Milestone 6: Permissions and Production Readiness
- Implement officer permissions.
- Add status tracking and improved error handling.
- Expand tests.
- Finalize Docker configuration.
- Prepare for AWS deployment.

## 13. Explicitly Out of Scope for the Initial Version

Do not implement these unless the project scope is deliberately revised:

- Direct Kingshot game integration.
- AI-generated announcements.
- AI-powered event recommendations.
- Web dashboard.
- Recruitment management.
- Alliance statistics and analytics.
- Multiple alliance support.
- Monetization.
- Complex assignment and officer rotation systems.
- Microservices.
- Redis or Celery.
- Kubernetes.

## 14. Instructions for the AI Coding Assistant

Act as a software engineering partner, not just a code generator.

Follow these principles:

1. Understand the existing project before proposing structural changes.
2. Respect the architecture and requirements in this document.
3. Avoid unnecessary complexity and overengineering.
4. Prefer readable, maintainable Python code.
5. Separate Discord command handling from business logic.
6. Use services for application workflows and repositories for database access.
7. Use asynchronous operations appropriately.
8. Include tests for important business logic.
9. Explain architectural decisions and trade-offs.
10. Do not introduce new dependencies without explaining why they are needed.
11. Do not implement multiple milestones at once without approval.
12. When requirements are ambiguous, ask before making significant architectural assumptions.
13. Before modifying existing architecture or database schemas, explain the impact and proposed migration.
14. Keep documentation updated as functionality evolves.

### Working Agreement

Before writing code for a new milestone:

1. Review the current project structure and implementation.
2. Identify the requirements for the milestone.
3. Propose the implementation approach.
4. Identify the files and database models that will be affected.
5. Explain any important architectural decisions.
6. Wait for approval before making significant changes.

The goal is to build a reliable, maintainable application while keeping the implementation understandable and appropriately simple.