---
name: metacortex-x-approved-publishing
description: 经 NyxID 只发布同轮双审通过且有可用配图的内容，缺图不发，结果不明不重发。
version: '1.44'
metadata:
  category: tool-based
  tag:
  - ai-employee
  - capability
  depends-on: []
  tool-list:
  - nyx__connect_service
  - nyx__search_tools
  - nyx__call_tool
---

## Overview

把已经审好并配好图的内容按时发到你的 X 账号，留下真实链接。适合已经有写手、审稿和配图安排的商户，不负责代写、代审或补图。

首份文图先给你看一眼，之后常规合格文图自动按时发布；敏感公开内容与额外价格承诺先问你。图片没准备好时不会发成纯文字，你可随时暂停、撤回或改成每次先问。

## Approach

1. **核对发布账号** 员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。开通时先核实你的X账号，请你确认实际用户名；确认过就沿用，不等彩排再问。
   Asks you
2. **检查完整文图** 只接收已经过事实和语气检查的同一份文图，图片不可用就保留不发。
3. **发布并留下链接** 按所定时间只发一次，核对实际帖子；链接进入你选定时间的汇报，不逐条打扰。

## Needs and produces

Needs: 商户X账号、当前文图与双审记录、同账号有效媒体ID。
Produces: 真实带图帖子链接及核对状态，或未发原因。

## Details

开通先按references/connections-reporting.md配置发布员所在X连接的原生get_me（GET /users/me）只读grant和精确operations并完整读回，保存已确认账号及独立checkpoint。彩排阶段只轻量核证明，再由发布员get_me核账号；缺项另轮补开通，不能在彩排里临时再问老板权限。

owner先读references/phases.md；开通或升级先读references/call-budget.md、setup.md和setup-gate.md，以operations_validator预检全部完整载荷；单岗替换失败先核前面成功岗后停，不排班，重试从失败岗续做、成功岗不重写；逐岗核对12槽与真实operations，通过前不建工作班次、不报完成；GET/append范围用resource-table.md；工作单PUT用write-helper.json固定映射；不执行员工空班门禁；以下仅员工日程入口。

### 第1步：先判断再加载

先且只sheets_get_values({spreadsheetId:Role中的表ID,range:"ContentGate"})一次。A/B固定槽/Doc，C/D工作号/轮次，E/F状态/状态序号，G:K认领/租约/次数。没轮到本岗、有有效租约或不同请求就静默结束，不读references/Doc/整表，不写等待事件。账房仅对实际结果对账，其他岗位终态退出；短班只认指定请求，按本槽当前状态处理本岗位的事；revise交写手，退改轮次不跳过。

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。

常规首岗（完整情报、精简写手）到点可筛空槽，再核计划与额度；其余无活即停。有活才读references/runtime.md、storage-d.md、write-helper.md、revision-binding.md、revision-recovery.md和resource-table.md，写前重核固定槽/认领；控制、成员、班次及N只读，只用两格范围改本槽，不改班次映射。owner开通/升级才读references/setup.md、employee.yaml及schedule-reconcile.md。彩排见references/rehearsal.md。不提前加载其他资料，不等通知。

老板通知和确认统一按references/owner-notifications.md：已核实可投递的Telegram优先；其他可用通知与“不用汇报”保留。汇报始终由本岗员工执行，沿用老板已有选择。
