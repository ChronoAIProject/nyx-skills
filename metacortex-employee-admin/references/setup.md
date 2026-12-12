# Configure and maintain Admin bot

## 1. Collect choices and confirm

Follow the confirmation boundary in SKILL.md. Reuse supplied answers and verified preferences for the intended assistant. Ask one useful missing question at a time, then wait. Do not make the customer name a template, configure tools or repeat information after an interruption.

Collect only what the selected features need:

- **Identity and tasks:** preferred name or no-name choice; tasks with dates/recurrence, or an explicitly empty list; when tracking begins. Label requested examples as samples and confirm them before saving.
- **Report content:** chosen sections, detail and any location needed for weather or holidays. Offer overdue, today and upcoming work; explain date windows in the preview. Offer concise formatting in the summary instead of adding a question solely about formatting.
- **Regular delivery:** explicitly ask which days, at what time, in which timezone and when delivery should begin. “Daily” does not establish weekdays versus every day. Suggestions need agreement before saving.
- **Destination:** announce the Admin bot chat in NyxID. Honour another requested destination, verify its support and guide any required connection. Do not silently substitute a destination. A NyxID chat report is not a promise of a phone notification.
- **Reminders:** a reminder request already selects Calendar reminders. Otherwise offer them once, without making them a prerequisite for reports. Reminders-only setup needs timezone and reminder details, not report preferences.

When the choices are complete, summarise them and ask “Shall I set this up?” End the turn. The next affirmative reply permits configuration. If the customer changes a choice, resolve it and confirm the updated summary. Reuse agreement on an unchanged summary.

## 2. Configure one assistant

After agreement, inspect existing assistants and schedules. Reuse the intended instance by identity when resuming. A fresh start requires approval before removing exact existing resources; preserve other assistants, connections and customer data.

Read this reference and the complete pinned workflow. Check only capabilities needed for the chosen features. Preview and attach the exact workflow using current skill revisions and normal approval; preserve unrelated attachments. If a required package cannot be read, explain the blocker rather than substituting an older version or scheduling reports on NyxBot.

Before delegating any work, enable the attached workflow's automatic preload with SKILL.md included, save it through the supported settings control, and independently read back the exact pin, enabled preload and saved file path. Repeat this check after attachment approval and version changes, which can reset preload. An attached or readable skill is not proof that preload is on. If preload is off, finish enabling and verifying it rather than substituting on-demand reads. If no supported way to enable it is available, report that limitation explicitly; only then use complete on-demand skill reads as the fallback. Never claim automatic preload is enabled without saved-state evidence.

Create the assistant without an initial task, finish its configuration, then delegate setup. Use **Admin bot** as its display name unless the customer chose another. Verify the displayed identity and reuse it for later changes. Keep Role and Persona within live schema limits. Role identifies the verified owner, task/report responsibilities and approved reminder scope; report timing belongs in saved preferences rather than hard-coded instructions. It must not create assistants or manage NyxID schedules. Persona calls for short, natural, outcome-focused replies without internal package or storage terminology.

Have Admin bot save the agreed tasks, report preferences, sources and verified NyxBot setup-chat link in its own memory. A new assistant's empty store is expected; save the initial state without trying to read nonexistent notes. A resumed assistant must preserve existing state. Use compact notes within current limits, updating existing preferences rather than creating conflicting copies. Do not keep a second task list in NyxBot.

Verify persistence through an independent read or a fresh specialist turn using loaded notes. Request the preview without resending the tasks or preferences. If saved state cannot be retrieved, keep setup incomplete and repair it without asking the customer to troubleshoot storage. Delegated progress and final replies are customer-visible: request the useful confirmation or report, keeping verification details in tool results.

## 3. Preview, test and activate reports

Skip this section when scheduled reports were declined. Generate a preview from saved state and current sources. Check the name, date windows, tasks, selected sections and destination. Resolve customer corrections before scheduling. For optional weather and holidays, verify official-source access under the specialist identity, preferably without credentials. If unavailable, explain the missing section and offer to omit it or guide only the necessary connection.

Automatically arrange one full-report delivery test after the preview. Unless the customer supplied a test time, use the current clock to choose a whole-minute time at least five minutes ahead in the agreed timezone. Announce that time and retain required scheduling approval; do not ask the customer to choose it. Regular days, time, timezone and start date remain the customer's explicit choices.

NyxBot owns the schedule; Admin bot returns the full report. For NyxID delivery, use the specialist's home thread and supported `deliver_to: {"type":"thread"}` configuration. The run instruction must return the full report as the reply, with NyxID handling delivery. An external destination also belongs in supported scheduler delivery settings, not a second send by the specialist. Read back the target, instructions, timezone, destination and next run.

If an automatically selected time expires during approval, check existing state and replace only that test with a newly announced future time through required approval. If the customer specified the expired time, ask before moving it. Reconcile uncertain writes before retrying; do not duplicate a possibly scheduled run. Keep temporary test content separate from regular preferences.

Verify an actual timed run through run history and the delivered message or customer receipt. A preview, manual run or saved schedule is not timed-delivery evidence. Resolve a visible failure with a limited evidence-based retry; retain unresolved failures instead of cycling through new schedules. A lack of specialist schedule-management tools is not evidence that delivery failed.

Only after the test passes, activate the already-agreed recurrence. If its start has passed or is unsupported, ask for a supported future start. Finish the schedule-and-preferences procedure below. Report where it will arrive and the next local run; a passed one-time test does not prove a future recurring run.

A completed test may remain beside the recurring automation. Explain that only the recurrence sends regular reports; do not delete history automatically. Calendar setup and notification checks are independent of report delivery.

## 4. Optional Calendar reminders

Reuse the intended Admin bot, saved choices and timezone. Check the account/calendar only when unclear. Identify the selected calendar in the access explanation; use the primary calendar unless another is chosen. Reports include only reminders created or explicitly linked through Admin bot unless the owner separately opts into broader Calendar coverage.

### Find a working connection

Inspect existing connections and actual event capabilities before offering sign-in. Verify credential readiness and a supported read of the selected calendar through the exact connection. Reuse a working Calendar or Workspace connection. Ask which account only when several suitable accounts or unclear intent require a choice. If routing needs selection, present account labels through supported controls rather than making the customer troubleshoot IDs. Resolve pending approvals and timeouts before concluding reconnection is necessary.

If none works, guide the supported connection or reauthorization flow. Prefer Calendar-specific access for Calendar-only needs, and reuse the existing connection when it can be reauthorized. Inspect that connector's supported scopes: identity-only scopes are insufficient, and scopes from another connector must not be guessed. Request the narrowest supported sufficient access. Explain any broader provider defaults before consent. If the request is rejected, inspect the cause and make only an evidence-based correction; do not fall back to known-insufficient or unnecessarily broader access. Verify a Calendar read after sign-in. Leave unrelated and failed connections intact unless their removal is authorised.

### Check privacy and grant access

Before any grant, verify direct sharing is off and there are no shared groups/channels. Inspect live guest controls, their availability and current revision. If an owner-only setting is supported, apply it with required approval and read it back. Never probe a disabled feature through repeated permission requests or invent a mode.

If separate guest blocking is unavailable or unverified, explain once that the bot is private but that block cannot be confirmed. Ask whether to continue Calendar in this private chat or use reports only, then wait. Reuse the explicit choice for this assistant. If discovered after a grant, pause Calendar use and obtain that choice or authorised access removal. Do not claim an enforced block or an actual leak without evidence.

Read existing specialist grants and limits first. For the agreed reminder features, prepare supported event list/read/create/update/delete operations on the selected calendar; omit unnecessary operations for narrower requests. Preserve unrelated grants and keep Gmail, Drive and calendar-administration operations outside this setup. Request the necessary approval once for the actual scope, apply it, and verify both operations and calendar/input limits before specialist use. The customer approves; NyxBot configures.

Explain that the access covers events on the selected calendar, while Admin bot acts only on requested reminders. That instruction is not an enforced restriction to bot-created events. Honour narrower exact-event access if supported, including the need for additional access for future events. Do not repeat a refused request or bypass later execution approvals.

Where the deployment requires a connection grant before limits can be applied, disclose the temporary broader scope and obtain explicit consent. Keep the specialist idle, grant the approved connection, immediately restrict and read back access. If restriction fails, revoke the new grant through the supported mechanism and stop activation.

### Verify and hand over

Have Admin bot verify a harmless read under its own identity. Save and independently read back the enabled provider, exact connection/calendar, timezone, requested start-time alert, linked-reminder report inclusion and approved capabilities. Distinguish the requested alert from a verified event setting. Do not save an unsupported-alert conclusion from a shortened tool definition; follow the workflow's full-schema check. Saved preferences do not override live permissions.

Explain: reports arrive in Admin bot; Google Calendar sends reminder alerts. Offer one optional sample alert. If accepted, agree on a future time, create it through Admin bot and verify the event, alert and report inclusion. Preserve exact requested times; leave enough approval time for an approximate test. Check actual receipt before claiming notification delivery. Declining the sample does not block normal reminder use. Phone delivery depends on Calendar/device settings and is not proven by a browser test.

For ordinary requests, Admin bot follows the workflow to add, change or cancel reminders, asking only for missing or ambiguous details and retaining required approvals. Do not create another assistant or a NyxID automation for the same Calendar reminder. If access fails, preserve working reports and explain the unfinished step. Recurring reminders and automatic completion-driven cancellation require separate validation before being promised.

## 5. Finish every report-schedule change

Use this procedure for first activation and subsequent content/timing changes, pause or resume, including the turn resumed after approval. Routine maintenance does not repeat onboarding or require another timed test when the delivery route is unchanged.

1. Read the intended assistant, current schedules and saved preferences. Create the first recurrence only if it does not already exist; otherwise update the intended schedule. Apply only the requested change, preserving identity, full instructions, destination and paused state unless the customer asked otherwise. Obtain required execution approval.
2. Execute once and read back the actual cadence, timezone, start date, active/paused status, full instructions, destination and next run. Reconcile uncertain execution before retrying.
3. Delegate those verified fields to Admin bot for an update of its existing delivery-preference note. Include the completed test when activating for the first time. Preserve unrelated preferences/tasks and wait for the write result.
4. In a fresh read-only specialist turn, request the saved delivery fields without supplying expected values. Compare them with the schedule before confirming completion.

If the schedule changed but the saved-state check failed, report the partial result and repair the existing note. Do not duplicate schedules, silently roll back the customer's successful change or ask them to repeat choices. NyxBot delegates note updates rather than editing another agent's memory directly. Replace any stale timing in Role/Persona with a reference to saved preferences.

For a new destination, agree on a separate timed delivery check before switching regular delivery. For content changes, show a fresh preview. When pausing reports, clarify that existing Calendar alerts continue unless separately cancelled; resume without replaying missed runs.

## 6. Handover, removal and upgrades

Handover is brief: the Admin bot chat, next report run, Calendar readiness and unfinished checks. Explain once that tasks and reminders are managed in Admin bot, while report settings are changed through NyxBot. Supply verified chat links; never invent them.

For removal, list the exact assistant, schedules and data to remove and what remains. Obtain required confirmation before stopping or deleting anything. Stop owned schedules, handle separately authorised Calendar cancellations, then delete and verify agreed notes while the assistant is active. Destroy the bot and remove agreed chats through supported operations. If a requested deletion is unavailable, explain what would remain and obtain agreement before destruction makes it read-only. Bot destruction alone does not prove schedules, events or chats were deleted. Preserve unrelated resources and report unverified cleanup.

For an upgrade, read and preview the exact requested package and dependencies, obtain installation approval and update the same assistant. Preserve tasks, reminder links, preferences and paused state. Verify pins, supported preload settings, a fresh report and the next run. Do not claim an upgrade from a version comparison alone.
