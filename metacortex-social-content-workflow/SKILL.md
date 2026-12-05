---
name: metacortex-social-content-workflow
description: 旧单人内容执行入口已停用；仅引导迁移到独立分工团队，不再自写自审自发。
version: '1.29'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-content-team-setup@1.29
---

## Overview

这条旧入口用于把原来的内容安排换成分工清楚的团队。适合已有旧员工的商户；不再提供一个人写稿、审稿和发布的安排。

原有记录会保留。改成四位或八位同事前先请你决定，不擅自删除或拆成员工，配图也不会被省略。

## Approach

1. **说明新的分工** 员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。只说明可以换成四位或八位各司其职的同事，先保留现有内容记录。更新和安排彩排分两次对话；更新好先结束，下一次说彩排再安排。
   Uses: metacortex-content-team-setup
2. **等你选择** 你想用四位同事还是完整八位团队？直接回我“四位”或“八位”就行。
   Uses: metacortex-content-team-setup · Asks you
3. **按选择安排** 同意后按相应团队建立和核对各位同事，不继续原来的单人包办安排。
   Uses: metacortex-content-team-setup

## Needs and produces

Needs: 旧内容员工与记录、老板明确的团队选择。
Produces: 保留记录的分工迁移安排，不执行单人发布。

## Details

owner先读references/phases.md；开通或升级先读references/call-budget.md、setup.md和setup-gate.md，以operations_validator预检全部完整载荷；单岗替换失败先核前面成功岗后停，不排班，重试从失败岗续做、成功岗不重写；逐岗核对12槽与真实operations，通过前不建工作班次、不报完成；GET/append范围用resource-table.md；工作单PUT用write-helper.json固定映射；不执行员工空班门禁；以下仅员工日程入口。

### 第1步：先判断再加载

先且只sheets_get_values({spreadsheetId:Role中的表ID,range:"ContentGate"})一次。A/B固定槽/Doc，C/D工作号/轮次，E/F状态/状态序号，G:K认领/租约/次数。没轮到本岗、有有效租约或旧轮次就静默结束，不读references/Doc/整表，不写等待事件。账房仅对实际结果对账，其他岗位终态退出；短班只认instruction指定工作。

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。

常规首岗（完整情报、精简写手）到点可筛空槽，再核计划与额度；其余无活即停。有活才读references/runtime.md、storage-d.md、write-helper.md、revision-binding.md和resource-table.md，写前重核固定槽/认领；控制、成员、班次及N只读，只用两格范围改本槽，不改班次映射。owner开通/升级才读references/setup.md、employee.yaml及schedule-reconcile.md。彩排见references/rehearsal.md。不提前加载其他资料，不等通知。
