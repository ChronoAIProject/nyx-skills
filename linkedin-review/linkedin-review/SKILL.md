---
name: linkedin-review
description: Independently evaluate a complete company LinkedIn draft against facts
  and a counted editorial rubric.
version: '1.0'
license: MIT
metadata:
  category: plain
  tag:
  - linkedin
  - company-content
---

## Overview

Independently evaluate a complete company LinkedIn draft against facts and a counted editorial rubric.

It produces a version-bound review, precise revision requests or a passing handoff. It never writes or publishes the draft.

## Approach

1. **Cold-read evidence.** Verify exact text, media, claim map and source limitations.
2. **Count fixed-severity issues.** Return complete issues, five voice dimensions and diagnostic score.
3. **Decide handoff.** Pass only with zero severe and at most five mild issues; stop after three rounds.

## Needs and produces

Needs: Authorized provider operations when used, versioned deployment input, source evidence and current role state.
Produces: A role-scoped result with version evidence, or the precise missing capability.

## Details

# Independent review rubric v1.0

Cold-read complete text, claim map, all media/alt/slide content, sources including
limitations, and exact rules/facts/config versions. Fetch original evidence where
needed. Previous X approval is a pointer only. A failed fetch is unknown, not true.
Compare up to 20 verified company posts if supplied; no history means no baseline.
Never rewrite the draft; give precise fixes to writer.

Rules and fixed severity:
- LI-FACT severe: unsupported or distorted claim/number/quote, limit exceeded,
  plan presented as shipped, misleading image/chart, new claim not rechecked.
- LI-BRAND severe: invented personal experience, internal codename/private data,
  unauthorized promise, outside-company @mention, company identity mismatch.
- LI-BAIT severe: engagement bait, generic CTA, unrelated hashtags or mentions.
- LI-NATIVE severe: stretched X post/thread residue, first two lines lack core
  information, promotion without useful professional detail.
- LI-FORMAT severe: original outside 120–220 words, >3 hashtags, unauthorized URL,
  >1 exception URL/not at end, placeholders/tool artifacts, invalid reshare source
  or commentary not 1–2 sentences.
- LI-MEDIA severe: text/media mismatch, fake 'real' material, missing alt with image,
  unreviewed slide claims, fallback text cannot stand alone.
- LI-LANGUAGE severe: explicit banned templates or repeated mechanical slogans,
  except necessary evidenced direct quotes/technical terms.
- LI-CRAFT mild: specific clarity, density, jargon, repetition or legibility issue.

Output issues[{rule,severity,quote,fix,evidence}], top_fixes <=3,
voice{rhythm,vocabulary,stance,structure,specificity} each integer 1–5,
score 0–10 diagnostic only, severe_count, mild_count, round, reviewed_hash,
facts_version, rubric_version, config_version and passed. Merge duplicates by
rule+location. Do not downgrade a severe rule or add a score threshold.
Passed iff complete valid review, matching hash, severe=0 and mild<=5.
Initial review is round 1, then 2 and 3. A failure before round 3 -> revise;
round 3 failure -> needs-human. Every subsequent substantive change consumes
another round; never a hidden fourth round. Missing platform upload does not
count as a writing defect if the reviewed text fallback stands alone.

Read references/editorial-rules.md and references/third-party-notices.md. The review must cover every new LinkedIn claim, even if X source was approved.
