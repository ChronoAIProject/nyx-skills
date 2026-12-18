---
name: metacortex-employee-data-analyst
description: 建立一位数据分析师，规则内工作自动完成，汇报时间由老板选择；只在必要关卡询问老板。
version: '1.10'
metadata:
  category: plain
  tag:
  - ai-employee
  - employee
  depends-on:
  - metacortex-employee-goal-intake@1.9
  - metacortex-company-facts-workflow@1.9
  - metacortex-nyxid-employee-setup@1.9
  - metacortex-employee-routine-workflow@1.9
  - metacortex-business-analysis-workflow@1.9
---

## Overview

你会得到一位能读取已有经营表的数据分析师，算清关键数字、比较经营变化并定期出报告。适合已有表格、希望持续了解生意情况的商户，不要求先开通其他员工。

不适合代办付款、退款，或在资料不完整时保证经营结论。日常计算、整理资料和写报告自动完成，缺少数据会如实说明；资金操作、永久删除资料和超出规则的承诺才请你决定。

请准备已有经营表、想分析的时间段、关心的数字和 Google 账号。开通会整理公司资料、建立报告表和一位数据分析师，使用你允许读取的经营数据。员工每天工作会持续消耗 NyxID 额度。汇报时间与位置由你选，也可不用汇报。

## Approach

1. **补齐必要信息** 对老板只说『已更新到最新版』，不说版本号、技能名或 Ornn。开通或更新先记住你的沟通偏好，确认保存后继续。已有的经营表、分析时间段和关注问题直接使用；还缺什么就用一个问题问你，并附一句可以直接照抄的回答。
   Uses: metacortex-employee-goal-intake · Asks you
2. **整理公司资料** 整理你自己 Google Drive 里的业务介绍，以及销售额、订单等数字该怎么算。
   Uses: metacortex-company-facts-workflow
3. **连接所需账号** 连接 Google 经营表与报告保存位置；已有账号直接沿用，缺少授权时请你点击授权。
   Uses: metacortex-nyxid-employee-setup
4. **建好你的数据分析师** 自动建立一位数据分析师，准备报告表，按你关心的问题分析经营情况。
   Uses: metacortex-nyxid-employee-setup
5. **当场试一试** 由这位数据分析师读取已有经营表，交出同一时间段的三项关键数字、变化原因和建议，并说明数字来自哪里、缺哪些数据。
   Uses: metacortex-business-analysis-workflow
6. **安排日常与汇报** 试用完成后询问频率和汇报方式，各附一句可照抄回复。优先给已核实可投递的 Telegram，比如“每天21:00发到Telegram私聊1”，同时保留 NyxID 手机推送和“不用汇报”；没有可投递 Telegram 时建议“每天21:00 NyxID手机推送”。按你的选择安排，由数据分析师执行汇报；不用汇报也照常工作。
   Uses: metacortex-employee-routine-workflow · Asks you

## Needs and produces

Needs: 已有经营表、分析期间、指标口径与Google账号。
Produces: 带数据出处的指标、差异与建议报告，以及日常报告安排。

## Details

owner只按references/role-setup.md开通一位数据分析员，沿用同一profile_doc_id及经营分析｜指标表。只处理本公司经营数据，不承担接待、写稿、知识维护或复盘。Role与Persona按references/employee.md和runtime.md填真实资源与工具；创建/更新回执作为checkpoint，完整operations由workspace_operations.supporting_rules生成并读回。建队与接账号使用本次已保存的两句同意，不重复确认已有选择。

员工执行入口：先按references/runtime.md读取档案0/7/8节、BusinessDefinitions、BusinessResults/BusinessSources，以及已批准且对象=data-analyst的RetroSuggestions；再读原经营源表。按已确认期间、单位和计算式计算，缺失不当0，不夸大因果。每个指标追加BusinessResults固定九列、每个来源追加BusinessSources六列，写完读回。源表只读；修正追加，不抹历史。幂等键取报告号/期间/定义/工具原始修订，不由模型算hash。

经营分析与复盘共用同一结果页，列定义取cross-role.json；每次真实消费保留producer_record、原表ID/range、profile_doc_id与read_at。复盘读取本岗结果作为经营背景，本岗只消费已批准且职责内的改进，不改建议状态或流程配置。结果不足写精确缺口，其余工作继续。

工作日程与所选汇报均由本岗自己的agent_id执行。owner只搭建，不代算、不派活、不等待，也不为自己排核对。老板通知与确认按references/owner-notifications.md，Telegram优先，保留其他可用通知及“不用汇报”；已有选择沿用。源和权限信息留内部，对老板只给结论、数字依据与一个下一步。

运行回复与任何写入先按output-policy.md清除引用标记和URL追踪参数。只有既有五类人工关卡前停对应动作，暂停/撤回照老板选择执行。本轮工具调用<200，根预载≤64KiB；结果分片逐片只读一次，失败先读回再按checkpoint续做。
