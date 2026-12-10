---
name: linkedin-document-upload
description: Upload a real PDF document for a configured LinkedIn organization when
  the background media integration is available.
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

Upload a real PDF document for a configured LinkedIn organization when the background media integration is available.

This capability currently describes an integration contract. It returns unavailable instead of substituting owner-chat attachment tools.

## Approach

1. **Check availability.** Require live mode and the actual background upload operation.
2. **Upload source.** Initialize, transfer exact validated bytes and poll real status.
3. **Return receipt.** Return the READY media URN, source hash and owner, or the actual failure.

## Needs and produces

Needs: Authorized provider operations when used, versioned deployment input, source evidence and current role state.
Produces: A role-scoped result with version evidence, or the precise missing capability.

## Details

Required: POST /rest/documents?action=initializeUpload, a supported binary PUT to the returned upload URL, GET /rest/documents/{encodedURN} status, w_organization_social, company authorization and supported version headers. Never expose signed upload URLs/tokens in public logs. The owner-chat image preview/publish/status/cancel flow requires a live owner and same-chat attachment and is not this background capability. No upload or create in draft_only. Use the independently reviewed text fallback if unavailable; a PDF document post needs a separate create operation.
