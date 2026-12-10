---
name: linkedin-statistics-read
description: Collect dated organic organization-post metrics for an independent weekly
  analyst.
version: '1.0'
license: MIT
metadata:
  category: tool-based
  tag:
  - linkedin
  - company-content
  tool-list:
  - nyxid-proxy
---

## Overview

Collect dated organic organization-post metrics for an independent weekly analyst.

It reads supported statistics and preserves missing data. It does not change content rules or publish recommendations.

## Approach

1. **Check metrics access.** Require actual statistics endpoints and granted organization admin/feed scopes.
2. **Collect snapshots.** Read post statistics and social metadata with actual collection times and post ages.
3. **Return evidence.** Produce normalized counts, denominators, errors and source versions.

## Needs and produces

Needs: Authorized provider operations when used, versioned deployment input, source evidence and current role state.
Produces: A role-scoped result with version evidence, or the precise missing capability.

## Details

GET /rest/organizationalEntityShareStatistics needs rw_organization_admin and authorized ADMINISTRATOR role. GET /rest/socialMetadata/{encodedURN} needs r_organization_social_feed; total reactions sum all reactionTypes, not likeCount alone. Optional organizationalEntityFollowerStatistics and organizationPageStatistics use their documented organization-admin scope/role. Include impressionCount, clickCount, commentCount, shareCount and social reaction totals separately, organic vs sponsored separated. Per-post stats are lifetime, not time-bound: store 24h/72h/7d cumulative snapshots and actual age. Return null/reason for missing permissions/data, never zero. Real Development limits: 500 requests/app/24h, 100/member/app/24h, no BATCH_GET/social webhooks; do not invent 80% thresholds. Reports go to configured analyst repo; rule/config changes need owner approval. No writes to LinkedIn.
