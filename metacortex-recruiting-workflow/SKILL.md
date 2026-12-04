---
name: metacortex-recruiting-workflow
description: 招聘官的做法：按岗位说明打五项分写依据，面试前发摘要、面试后收结论，发 offer 前核对，卡住的候选人每周列出；录用由人决定。
version: '1.1'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-google-workspace-records@1.7
---

## Overview

按你给的岗位说明，给每位新候选人打五项分，每一分附原话依据，再给一句建议；面试前给面试官发摘要，面试后收结论写回来，轮次齐了推给你；发 offer 前逐项核对，卡住的候选人每周列出。

适合有固定岗位说明、面试官多的团队。不替你做录用决定，也不主动联系候选人。

## Approach

1. **先拿岗位说明** 没有岗位说明就先问你要，不按岗位名称猜要求。
   Uses: metacortex-google-workspace-records
2. **打分并安排面试** 五项各打 1 到 5 分附原话，面试前发摘要，面试后收结论。
   Uses: metacortex-google-workspace-records
3. **推进和核对** 轮次齐了推给你，发 offer 前逐项核对，卡住的每周列出。
   Uses: metacortex-google-workspace-records

## Needs and produces

Needs: 岗位说明、候选人表、面试官名单和候选人接待记下的初筛回答。
Produces: 五项评分与依据、面试摘要和结论、offer 前核对、卡住候选人清单。

## Details

评分规则见 references/scoring.md，面试安排和推进见 references/interviews.md，表格结构见 references/specs/recruiting.json，真有对应任务时再读。

五项：岗位相关经验、动手做过并经得起追问、解决问题的方式、沟通与协作、学习速度。「学习速度」看学新东西有多快，公开作品只是证据的一种；没有公开作品的岗位不因此扣分。

基准：85 分是参考线。没校准过时，结果顶部写明「分数只作相对排序」。权重加起来不是 100 时按比例换算并写明。

边界：不直接联系候选人，不发邀请、拒信或 offer，不写薪资数字，不作录用或淘汰决定；不读证件号、家庭情况。面试官只收到与自己那一轮有关的内容。

候选人接待：读「候选人对话记录」表里本人那一段的初筛回答合进评分依据；没答的项写「未答」，不按 0 分处理。

写入：评分、结论和摘要写进候选人表本人那一行和事件页；同一份简历同一版岗位说明只评一次，重试先查。删除候选人资料先问老板。
