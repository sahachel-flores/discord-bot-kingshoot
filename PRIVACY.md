# Privacy Policy

**Last updated:** December 2026

This Privacy Policy explains how the Kingshot Alliance Assistant Discord bot (the "Bot") processes information when it is used in a Discord server.

## Information the Bot Processes

The Bot may process and store the following categories of information:

- **Discord identifiers:** server (guild) IDs, channel IDs, user IDs (for example, officer allowlist entries and command invocations), and related delivery metadata.
- **Configuration and content:** template names and message text (including the Kingshot copy message), event names and times, announcement schedules, destination channel IDs, and active/inactive settings.
- **Delivery records:** delivery status, scheduled and sent timestamps, retry/attempt information, and error details for failed deliveries.
- **Command input:** slash command names and options you submit to the Bot, and the responses it generates.
- **Technical logs:** application logs may include bot, user, server, and channel identifiers, timestamps, and error details. These logs are kept on the hosting system for troubleshooting and security.

The Bot does not request the Discord Message Content privileged intent and does not read or collect general server message history. It processes slash command input and sends announcements to channels configured by server officers.

## How Information Is Used

Information is used only to operate and maintain the Bot, including to:

- Store templates, events, announcements, and schedules configured by authorized officers.
- Render and deliver configured announcements and reminders to the selected Discord channels.
- Enforce officer permissions and prevent abuse.
- Diagnose errors, retry failed deliveries, and maintain service reliability.

The Bot does not sell, rent, or use this information for advertising.

## Storage and Retention

Configuration and delivery data is stored in a database configured by the operator (SQLite by default) and retained until it is deleted or the operator removes it. Logs are stored on the hosting system and retained according to the operator's logging configuration. Removing the Bot from a server stops future processing for that server, but existing database records and logs may remain until deleted by the operator.

## Sharing

Information is shared with Discord as necessary to deliver commands and messages. The operator may also share information with hosting or infrastructure providers used to run the Bot, or when required by law. The operator does not otherwise disclose stored information to third parties.

Discord's own collection and use of data is governed by Discord's Privacy Policy.

## Security

The operator takes reasonable measures to protect stored information, such as keeping the bot token and configuration outside source control. No method of storage or transmission is completely secure, so absolute security cannot be guaranteed.

## Data Deletion and Requests

Server administrators and officers can remove configured templates, announcements, and other records through the Bot's management commands or by asking the operator to delete them. You may request deletion of your Discord user ID or other stored information by contacting the operator through the repository's issue tracker at <https://github.com/sahachel-flores/discord-bot-kingshoot/issues>. Some logs may remain until they are rotated or deleted.

## Children

The Bot is not directed to children or anyone below the minimum age required to use Discord in their jurisdiction.

## Changes to This Policy

This Privacy Policy may be updated from time to time. Updated versions will be posted in this repository with a revised "Last updated" date.

## Contact

For privacy questions or requests, use the repository's issue tracker at <https://github.com/sahachel-flores/discord-bot-kingshoot/issues>.
