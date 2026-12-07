---
name: metacortex-content-scout-workflow
description: 只搜集和核对公开线索，按文图同轮记录交给下一位。
version: '1.38'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-content-handoff-workflow@1.38
  - metacortex-tavily-source-search@1.7
  - metacortex-x-public-listening@1.7
---

## Overview

只负责搜集和核对公开线索，把原文链接、摘录、抓取时间、主题与重复簇交给选题员。适合需要这类专门工作的商户，不代做其他岗位。

需要完整的上游资料和公司规则；成果留下记录，后续工作按既定安排继续，敏感公开内容先请你决定。

## Approach

1. **领取工作** 员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。读取本岗位所需内容和已有记录，缺项只追问缺项。
   Uses: metacortex-content-handoff-workflow
2. **完成本职** 按岗位边界完成这一类事，不能把自查算作独立审稿。
   Uses: metacortex-content-handoff-workflow
3. **交接成果** 把原文链接、摘录、抓取时间、主题与重复簇交给选题员，并保留已完成与未完成的结果。
   Uses: metacortex-content-handoff-workflow

## Needs and produces

Needs: 本公司规则、工作单和当前上游产物。
Produces: 原文链接、摘录、抓取时间、主题与重复簇；交接对象与可核对记录。

## Details

owner先读references/phases.md；开通或升级先读references/call-budget.md、setup.md和setup-gate.md，以operations_validator预检全部完整载荷；单岗替换失败先核前面成功岗后停，不排班，重试从失败岗续做、成功岗不重写；逐岗核对12槽与真实operations，通过前不建工作班次、不报完成；GET/append范围用resource-table.md；工作单PUT用write-helper.json固定映射；不执行员工空班门禁；以下仅员工日程入口。

### 第1步：先判断再加载

先且只sheets_get_values({spreadsheetId:Role中的表ID,range:"ContentGate"})一次。A/B固定槽/Doc，C/D工作号/轮次，E/F状态/状态序号，G:K认领/租约/次数。没轮到本岗、有有效租约或不同请求就静默结束，不读references/Doc/整表，不写等待事件。账房仅对实际结果对账，其他岗位终态退出；短班只认指定请求，按本槽当前状态处理本岗位的事；revise交写手，退改轮次不跳过。

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。

常规首岗（完整情报、精简写手）到点可筛空槽，再核计划与额度；其余无活即停。有活才读references/runtime.md、storage-d.md、write-helper.md、revision-binding.md、revision-recovery.md和resource-table.md，写前重核固定槽/认领；控制、成员、班次及N只读，只用两格范围改本槽，不改班次映射。owner开通/升级才读references/setup.md、employee.yaml及schedule-reconcile.md。彩排见references/rehearsal.md。不提前加载其他资料，不等通知。

发送回复或写入前按references/output-policy.md检查全文；引用标记改为真实普通链接，复查通过才发送或保存。
