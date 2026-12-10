---
name: linkedin-post-read
description: Read back an exact organization post and resolve an uncertain publish
  attempt using authorized LinkedIn read operations.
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

Read back an exact organization post and resolve an uncertain publish attempt using authorized LinkedIn read operations.

It checks evidence without writing a post. The current integration may lack these operations; report that gap explicitly.

## Approach

1. **Check read capability.** Require authorized organization read scope and actual endpoint.
2. **Read exact post.** Fetch the encoded URN, or find author posts to reconcile an uncertain attempt.
3. **Compare fields.** Return author, commentary, media, lifecycle state and canonical URL match evidence.

## Needs and produces

Needs: Authorized provider operations when used, versioned deployment input, source evidence and current role state.
Produces: A role-scoped result with version evidence, or the precise missing capability.

## Details

Needed: GET /rest/posts/{encodedURN}, author finder supported by Posts API, r_organization_social, approved app, supported Linkedin-Version YYYYMM and X-Restli-Protocol-Version 2.0.0. Scope is not access to arbitrary member posts. Do not create/retry/delete anything. No BATCH_GET in Development tier. Not attached to mc-test; absent endpoints return unavailable. Never derive a 'verified' permalink solely from a guessed activity ID.
