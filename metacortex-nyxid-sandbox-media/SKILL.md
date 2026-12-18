---
name: metacortex-nyxid-sandbox-media
description: 经 NyxID 托管沙箱生成和检查商户配图、上传 X 媒体并返回真实回执。
version: '1.44'
metadata:
  category: tool-based
  tag:
  - ai-employee
  - capability
  depends-on: []
  tool-list:
  - nyx__list_connected_services
  - nyx__search_tools
  - nyx__call_tool
---

## Overview

用平台配图服务制作图片、检查图片并准备发布所需的配图结果，交给工作室和发布员使用。适合需要持续带图内容的商户，不代写文案、审稿或发帖。

需要商户自己的图片服务和 X 授权、可公开素材与预算。平台配图问题修好并实际发出一份合格图文后才算可用；缺图时保留未完成，不改发纯文字。

## Approach

1. **核对图片安排** 员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。核对你的图片服务、X 账号、可公开素材与预算；缺授权才请你点击。
   Asks you
2. **制作并检查配图** 由平台制作配图并检查图片文字与内容，失败时保留未完成。
3. **交付配图结果** 保存真实成图和可用的配图结果，供审稿与发布使用。

## Needs and produces

Needs: 商户图片与X授权、公司素材、预算和当前稿件。
Produces: 合格成图、真实媒体回执，或明确的未完成结果。

## Details

owner先读references/phases.md；开通或升级先读references/call-budget.md、setup.md和setup-gate.md，以operations_validator预检全部完整载荷；单岗替换失败先核前面成功岗后停，不排班，重试从失败岗续做、成功岗不重写；逐岗核对12槽与真实operations，通过前不建工作班次、不报完成；GET/append范围用resource-table.md；工作单PUT用write-helper.json固定映射；不执行员工空班门禁；以下仅员工日程入口。

### 第1步：先判断再加载

先且只sheets_get_values({spreadsheetId:Role中的表ID,range:"ContentGate"})一次。A/B固定槽/Doc，C/D工作号/轮次，E/F状态/状态序号，G:K认领/租约/次数。没轮到本岗、有有效租约或不同请求就静默结束，不读references/Doc/整表，不写等待事件。账房仅对实际结果对账，其他岗位终态退出；短班只认指定请求，按本槽当前状态处理本岗位的事；revise交写手，退改轮次不跳过。

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。

常规首岗（完整情报、精简写手）到点可筛空槽，再核计划与额度；其余无活即停。有活才读references/runtime.md、storage-d.md、write-helper.md、revision-binding.md、revision-recovery.md和resource-table.md，写前重核固定槽/认领；控制、成员、班次及N只读，只用两格范围改本槽，不改班次映射。owner开通/升级才读references/setup.md、employee.yaml及schedule-reconcile.md。彩排见references/rehearsal.md。不提前加载其他资料，不等通知。

老板通知和确认统一按references/owner-notifications.md：已核实可投递的Telegram优先；其他可用通知与“不用汇报”保留。汇报始终由本岗员工执行，沿用老板已有选择。
