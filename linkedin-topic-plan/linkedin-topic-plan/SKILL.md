---
name: linkedin-topic-plan
description: Turn a source pool into supported company LinkedIn briefs and a weekly
  plan.
version: '1.1'
license: MIT
metadata:
  category: plain
  tag:
  - linkedin
  - company-content
---

## Overview

Turn a source pool into supported company LinkedIn briefs and a weekly plan.

It suits a planner with versioned facts and topic policy. It leaves pending mathematics in the candidate pool and does not write post text.

## Approach

1. **Select supported angle.** Read facts and policy, deduplicate a useful professional topic.
2. **Prepare brief.** Record reader, evidence, boundaries, pillar, media option and slot.
3. **Handoff brief.** Commit the planner-owned fields for the next independently scheduled worker.

## Needs and produces

Needs: Authorized provider operations when used, versioned deployment input, source evidence and current role state.
Produces: A role-scoped result with version evidence, or the precise missing capability.

## Details

# Topic planning v1.0

Consume supplied facts pack and topic configuration. Create/complete LinkedIn briefs
from source references, never claim private runtime data is public. Weekly target:
4 originals + 1 employee native reshare. Two-week mix L1 release 25%, L2 identity
and skill engineering 25%, L3 AI employees at work 25%, L4 research/robotics 12.5%,
L5 team/hiring 12.5%; L4/L5 alternate. Missing source -> candidate/missing_material,
not an invented post. Do not inherit another channel's weekday themes.

Use config cycle_anchor_week and timezone Asia/Singapore. Test 16:00–17:30 and
21:00–22:30 with crossed A/B assignment; preserve actual scheduled_at+08:00 and
window end. Avoid duplicate angles by source+angle+slot key. Reshares do not count
as originals. A native reshare needs exact public source URN/URL, author relation,
verifiable snapshot and reshare eligibility; do not guess a URN or copy as reshare.
Organization read scopes do not grant arbitrary member-post access.

Pending business decisions remain fields with status=pending_ada: math messaging,
research supplier, robotics supplier, internal runtime data visibility, quarterly
Ship Week. Mathematics may enter candidate_pool only, never正文/draft or native
reshare while pending. Research/robotics need available verified public material;
missing owner is a material gap for that topic only. Use other eligible briefs.
No internal operational numbers while permission is pending; no assumed Ship Week.

Brief fields: reader, problem, value, angle, why_now, primary_goal, pillar_id,
kind, sources with excerpt/version/time, capability_ids, limitations, must_include,
avoid, reshare_source, media options and supported fallback. Distinguish Auto-X
brief/fact/raw-asset reuse from channel voice, approval and upload receipts which
are not reused. Include newly needed facts explicitly for independent review.

