---
name: linkedin-company-post
description: Create one exact reviewed post as the configured LinkedIn organization
  through supported NyxID operations.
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

Create one exact reviewed post as the configured LinkedIn organization through supported NyxID operations.

It is available only after live integration. Draft-only returns skipped without any LinkedIn request.

## Approach

1. **Check authority.** Verify live enablement, company author, review hash and content confirmation.
2. **Create once.** Use the real company Posts operation for exact text and supported media or native reshare.
3. **Record uncertainty.** Return the actual URN or an ambiguous result for readback; never blindly retry.

## Needs and produces

Needs: Authorized provider operations when used, versioned deployment input, source evidence and current role state.
Produces: A role-scoped result with version evidence, or the precise missing capability.

## Details

Current catalog create_post uses POST /v2/ugcPosts, pure text and requiresApproval=true; this alone is not evidence of background readiness. Modern integration needs POST /rest/posts with w_organization_social and approved Community Management access. Exact organization author is deployment input. Native reshare uses reshareContext.parent with verified source URN. Media needs real upload URNs. Return raw allowed receipt fields only; no tokens, guessed URN or simulated success. No calls while draft_only. Missing company scopes/operation or mandatory owner approval without a supported background path is an integration gap.
