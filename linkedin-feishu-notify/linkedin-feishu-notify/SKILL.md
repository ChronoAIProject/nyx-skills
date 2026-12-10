---
name: linkedin-feishu-notify
description: Deliver a configured publishing confirmation or result through the real
  Feishu connection.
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

Deliver a configured publishing confirmation or result through the real Feishu connection.

It suits a live publishing transaction with an explicit recipient. Draft-only runs produce a local report and send no notification.

## Approach

1. **Check mode.** Exit with a report in draft-only mode.
2. **Send exact version.** Use the discovered provider operation and bind message ID to issue and content hash.
3. **Verify receipt.** Accept only the configured owner reply and return the recorded decision.

## Needs and produces

Needs: Authorized provider operations when used, versioned deployment input, source evidence and current role state.
Produces: A role-scoped result with version evidence, or the precise missing capability.

## Details

Never infer recipient identity or reuse another employee's chat. Discover actual Feishu tools and schema. Requires configured recipient and working send/read/event operations; absence is unavailable, not success. Live confirmation shows full text/media/alt/time and uses 发 N / 不发 N / 改 N：意见. Reply identity, message ID, hash and timestamp must match. No blocking waits or messaging other workers. Result is a delivery/decision receipt or precise capability error.
