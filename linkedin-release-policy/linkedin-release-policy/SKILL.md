---
name: linkedin-release-policy
description: Apply draft-only or live company publishing policy to an already reviewed
  version.
version: '1.0'
license: MIT
metadata:
  category: plain
  tag:
  - linkedin
  - company-content
---

## Overview

Apply draft-only or live company publishing policy to an already reviewed version.

It controls confirmation, one publish attempt, readback and results. It never changes a writer or reviewer decision.

## Approach

1. **Read mode and hash.** Verify configuration and exact passing review; draft-only returns a report.
2. **Apply configured confirmation.** In live mode use per-post or reviewed-auto policy without silently migrating old pending items.
3. **Release and verify.** Use real capabilities once, reconcile unknown results and record metrics handoff.

## Needs and produces

Needs: Authorized provider operations when used, versioned deployment input, source evidence and current role state.
Produces: A role-scoped result with version evidence, or the precise missing capability.

## Details

# Release policy v1.0

Read execution_mode first. draft_only always exits after a queue result report;
never call create, upload, production Feishu or mark anything published. In this
mode reviewed is the final successful state. Do not wait on or message colleagues.

Live requires explicitly enabled production configuration and functioning company
APIs. Week one approval_mode=per_post: show exact English text, media/alt, issue N,
author and slot to the configured owner using '发 N / 不发 N / 改 N：意见'. Bind
response identity/message/time to content hash. Pending at window end is skipped,
not implied approval. The configured owner changes one switch to reviewed_auto
for week two; record version/effective time. Do not silently approve old pending
items on mode switch. No perpetual risk-tier extra approvals.

Before create, re-read reviewed hash, mode, author, slot and previous attempts.
Use exact approved content. One attempt id; an uncertain write -> publish-unknown,
read/find by author/time and reconcile before any retry. Never blindly retry or
pretend LinkedIn supports idempotency keys. Successful create is incomplete until
GET verifies author, content, media and lifecycle state. Record returned share or
ugcPost URN and actual canonical URL, readback and timestamps in publication and
daily report. Missing API -> blocked, no guessed receipts or fallback personal post.

True platform approvals still apply. A requiresApproval flag does not prove every
background request blocks: effective access/service approval/owner policy matters.
If exact background operation really requires owner action with no supported grant,
record an automation capability gap for the platform; never bypass the gate.

Weekly read-only snapshots go to the independent analyst's configured report repo:
impressions, all reaction types, comments, reshares, clicks, denominator-specific
rates, follower/page context when available. Snapshot at 24h/72h/7d actual age;
null with error is not zero. Compare pillar/format/slot and source freshness, no
causal or statistical claims from tiny samples. Analyst suggests next week's topic
weights/hooks/media, owner approves versioned config, responsible maintainer applies,
then next week checks outcomes. Analyst cannot edit other employees/skills/schedules.

