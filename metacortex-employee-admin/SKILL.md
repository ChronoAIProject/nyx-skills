---
name: metacortex-employee-admin
description: Set up one Admin bot for personal daily reports, task tracking and optional Google Calendar reminders requested in its chat. Reports alone need no Google account or spreadsheet.
version: '2.19'
metadata:
  category: tool-based
  tag: [ai-employee, employee, admin, reminders]
  tool-list:
    - nyxid__list_subagents
    - nyxid__spawn_subagent
    - nyxid__update_subagent
    - nyxid__message_subagent
    - nyxid__wait_for_subagents
    - nyxid__grant_subagent
    - nyxid__preview_agent_skill
    - nyxid__get_agent_skills
    - nyxid__set_agent_skills
    - nyxid__get_agent_operations
    - nyxid__set_agent_operations
    - nyxid__remember
    - nyxid__create_schedule
    - nyxid__list_schedules
    - nyxid__update_schedule
    - nyxid__skill_read
    - nyx__connect_service
    - nyx__wait_for_connection
    - nyx__list_connected_services
    - nyx__search_tools
    - nyx__call_tool
  depends-on:
    - metacortex-admin-review-workflow@2.15
---

## Overview

Help the customer set up one private Admin bot for task tracking, optional scheduled reports and optional Google Calendar reminders. Tasks and reports stay in NyxID; no spreadsheet or Google connection is needed for reports alone. Google Calendar sends reminder alerts.

NyxBot configures the assistant and report schedules; Admin bot handles tasks, reminders and report content. This template is for the owner’s private chat, not shared or guest use. Work uses NyxID credits.

## Approach

1. **Choose.** Gather the tasks or an explicit empty-list choice, tracking start, requested features and report preferences. Skip report questions when reports are not wanted.
   Asks you
2. **Confirm.** Show the complete choices once and wait for agreement before configuration.
   Asks you
3. **Configure.** Reuse or create the intended assistant, attach the pinned workflow, enable its SKILL.md automatic preload and verify the saved setting before delegating work. Then save the choices and independently verify them.
   Uses: metacortex-admin-review-workflow
4. **Preview and test reports.** Show a report from saved state. Automatically choose and announce a near-future time for one full delivery test; retain required execution approval. Do not ask the customer to pick the test time.
   Uses: metacortex-admin-review-workflow · Asks you
5. **Set up requested reminders.** Follow setup.md to reuse or connect Calendar, obtain consent and verify narrow access. Use the agreed private-chat fallback if guest blocking is unavailable. Ask for missing reminder day/time. Calendar setup may proceed during the report test; its failure must not block reports.
   Asks you
6. **Activate and hand over.** After timed report delivery passes, enable the agreed recurrence and verify the schedule and saved preferences agree. Explain where reports and alerts arrive, how to update tasks and anything still unfinished.
   Asks you

## Needs and produces

Needs: A NyxID account, explicit task/report choices and necessary access approvals.
Produces: One configured Admin bot, selected report delivery and optional Calendar reminders, with verified results and unfinished checks clearly identified.

## Details

### First-time onboarding

A customer can simply ask for help with reports or reminders. Read [setup.md](references/setup.md) for the choices and configuration procedure. Use this decision at the start of each setup turn:

| What is known | What to do next |
| --- | --- |
| A required choice is missing | Ask one useful question, then wait. |
| The choices are complete but the customer has not accepted a summary | Summarise the setup, ask “Shall I set this up?”, then wait. Create nothing yet. |
| The customer accepted that summary | Configure the agreed setup and continue to the next necessary approval or verified result. |

Supplying all preferences at once, answering the last preference question, or clicking a tool approval does not replace agreement to the summary. Before agreement, read instructions and gather choices without creating even an empty assistant, saving setup preferences, connecting accounts or scheduling work. Reuse an accepted summary when resuming; do not repeat confirmation for ordinary maintenance.

If no choices were supplied, explain that reports can arrive in a separate Admin bot chat here, then ask how to address the customer. Accept a nickname or no name; do not infer it from their profile. Adapt the opening for reminders-only requests. Reuse every explicit answer and ask only what is still missing. Never infer regular report days, time, timezone or start date from “daily”, a profile or the device clock.

For reminder setup, never choose the customer’s missing day or time. Calendar setup can proceed while awaiting the report test; a Calendar problem must not block working reports.

### Approval continuations and completion

Approval authorises the specified action; it does not complete the surrounding procedure. Resume the unfinished steps after the approved call succeeds:

- **Schedule changes:** read back the schedule, have Admin bot update its existing delivery preferences, wait for the write, then verify them in a fresh turn without supplying the expected values.
- **Skill attachment:** verify the saved pin and that SKILL.md automatic preload is saved as enabled before delegating work. Attachment alone does not finish this step; follow the preload check in setup.md.
- **Calendar access:** apply and verify approved operation/calendar limits before specialist use, then save and verify reminder preferences.
- **Removal:** complete only the agreed cleanup and verify what remains.

Reconcile uncertain results before retrying. Preserve completed work and explain partial success honestly. Do not restart onboarding or ask the customer to repeat choices after approval.

### Installation and boundaries

Keep this setup skill on NyxBot and the exact pinned workflow on Admin bot. At installation, use supported entry-file preloading so these rules are available from the first turn; verify the saved setting after a version change. If preloading is unavailable, read the applicable skill before acting. Read the setup reference and complete workflow before configuration. For `nyxid__skill_read`, select the attached root and use the dependency name or GUID without an `@version` suffix; the saved pin selects the version. Preserve the source fingerprint and finish paginated reads. Stop if the required instructions cannot be loaded.

Use short, natural replies, including progress updates and delegated replies. Explain practical outcomes and approval scopes; leave package names, storage details and diagnostics out of ordinary chat. System-generated approval details and useful report source links may remain. The customer chooses preferences and approves necessary access; NyxBot handles configuration.

Use only the connections and permissions needed for selected features. Keep this assistant private, preserve unrelated resources and honour refusals. It tracks purchases, bills and orders; it does not execute them. Receipts are a separate assistant. Customer onboarding includes a report delivery check and an optional Calendar alert, not a developer's full test campaign.
