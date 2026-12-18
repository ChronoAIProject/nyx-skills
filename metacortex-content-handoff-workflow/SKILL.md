---
name: metacortex-content-handoff-workflow
description: 按独立岗位与文图同轮证据交接内容工作，只用业务记录推进，不替别人干活。
version: '1.44'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-google-workspace-records@1.9
---

## Overview

让每位内容同事收到自己该做的事，并把结果交给下一位。适合已有明确分工的团队；它不会代替写手、审稿或发布。

需要同事名单和一份共同工作记录。每次交接保留成果与状态，图片、文案或意见变化后重新检查，不靠口头声称完成。

## Approach

1. **领取本岗位工作** 员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。员工只取轮到自己的内容；更新和安排彩排分开两次对话；更新好先结束，下一次说彩排再安排，缺项先更新，不代做或派活；开通时“先彩排”只记模式，完整开通并结束后下一轮才安排，不建群、不post_to_group。 建班前清理本团队已完成旧班并核容量；不够就一个不建，补不齐就结束，禁止消息派活或等待员工。
2. **留下可用成果** 把本次成果、接收同事和必要说明记好，重复请求沿用已有结果。回复和写入前去掉工具引用标记，来源只用普通链接或文字。
3. **交给下一位** 下一位收到完整文图和检查结论后才继续，信息不全就保留未完成原因。

## Needs and produces

Needs: 独立员工名单、岗位任务、当前文图与业务记录。
Produces: 可追踪的交接成果、当前进度与未完成原因。

## Details

owner先读references/phases.md；开通或升级先读references/call-budget.md、setup.md和setup-gate.md，以operations_validator预检全部完整载荷；单岗替换失败先核前面成功岗后停，不排班，重试从失败岗续做、成功岗不重写；逐岗核对12槽与真实operations，通过前不建工作班次、不报完成；GET/append范围用resource-table.md；工作单PUT用write-helper.json固定映射；不执行员工空班门禁；以下仅员工日程入口。

### 第1步：先判断再加载

先且只sheets_get_values({spreadsheetId:Role中的表ID,range:"ContentGate"})一次。A/B固定槽/Doc，C/D工作号/轮次，E/F状态/状态序号，G:K认领/租约/次数。没轮到本岗、有有效租约或不同请求就静默结束，不读references/Doc/整表，不写等待事件。账房仅对实际结果对账，其他岗位终态退出；短班只认指定请求，按本槽当前状态处理本岗位的事；revise交写手，退改轮次不跳过。

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。

常规首岗（完整情报、精简写手）到点可筛空槽，再核计划与额度；其余无活即停。有活才读references/runtime.md、storage-d.md、write-helper.md、revision-binding.md、revision-recovery.md和resource-table.md，写前重核固定槽/认领；控制、成员、班次及N只读，只用两格范围改本槽，不改班次映射。owner开通/升级才读references/setup.md、employee.yaml及schedule-reconcile.md。彩排见references/rehearsal.md。不提前加载其他资料，不等通知。


升级与排班先读references/call-budget.md：共享完整证据，替换前不重复读取，替换后仍完整核对。checkpoint只有snapshot、revision与目标都不变才轻量核对；分片逐份读取一次。先算实际完整调用成本，不忽略分片或失败恢复成本，按references/phases.md实施已批准两阶段；升级后本轮结束，彩排下一轮只轻量核对、清理与建班，变化另轮升级。

最终回复与每次写入的人类文本先经sanitize_output硬清理，再require_plain校验：去掉原生/扁平工具引用标记，URL去utm_*等追踪参数；真实来源用普通链接，ID不改。按references/output-policy.md执行。

老板通知和确认统一按references/owner-notifications.md：已核实可投递的Telegram优先；其他可用通知与“不用汇报”保留。汇报始终由本岗员工执行，沿用老板已有选择。
