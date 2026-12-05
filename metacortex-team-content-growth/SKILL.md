---
name: metacortex-team-content-growth
description: 内容增长：四位内容同事与一位舆情分析师配合，必须配图，按规则自动工作并按你的选择汇报。
version: '1.32'
metadata:
  category: plain
  tag:
  - ai-employee
  - combination
  depends-on:
  - metacortex-employee-goal-intake@1.7
  - metacortex-company-facts-workflow@1.7
  - metacortex-content-team-setup@1.32
  - metacortex-content-handoff-workflow@1.32
  - metacortex-employee-brand-watch@1.7
---

## Overview

你会得到5位各司其职的同事：写手、综合审稿、配图工作室、发布员，再加一位舆情分析师，持续整理公开口碑。适合已有素材和方向、希望轻量持续发图文的商户。每人只干一类事，不由同一人包办。

配图暂不可用时可先彩排全部分工，交完整正文但不发出；正式首稿连同配图给你看一眼，之后事实与语气检查合格的常规图文自动按时发布。两套都必须配图；图片未接好时会保留未完成，不会发成纯文字。危机、额外价格和规则外承诺先请你决定，不承诺粉丝或销量增长。

请准备Google、X与平台配图服务和公开检索账号及公司资料。会建立这些员工和共同工作记录，保留现有资料。员工每天工作会持续消耗 NyxID 额度，各位分别计量。汇报时间和位置由你选，也可不用汇报。

## Approach

1. **确认目标与工作区** 员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。对老板只说『已更新到最新版』，不说版本号、技能名或 Ornn。完整版、精简版、增长及兼容入口共用本顺序，先读references/setup-policy.md和setup-sequence.md。品牌例只用本商户或中性写法；每问附可照抄回答。首题只登记给员工，即使像任务也不执行、不写摘要或预览。改现有团队还是另建一支？回我「沿用品牌，新建工作单」或「更新现有团队」就行。已有团队更新与彩排分轮；只更新不提彩排。
   Uses: metacortex-employee-goal-intake · Asks you

2. **连接工作账号** 沿用已有Google、X、配图及公司资料，不另连专用账号；先读X实际用户名，和Google、X、本工作区自动保存合并一次确认。团队会用你的 Google 和 X（@实际用户名）在这个工作区保存成果、核对账号，可以开始组队吗？回我「同意，开始组队」就行。用真实用户名替换占位；整个开通只问这一次，保存同意原话及工作区/连接/账号，后面直接沿用。先彩排只记录首轮模式，不立即开跑，不跳过开通。
   Uses: metacortex-content-team-setup · Asks you

3. **建好各位同事** 最初一次合并同意已覆盖后续准备，不再征同意或解释机制。同意这轮只建好员工并确认职责；整条回复只用“团队已经建好，回我『继续』我把大家的工作安排好”，本轮结束。等下一轮“继续”才执行下一步，不合并回合。只建模板空资源：12个空稿件槽、空日报和空表头；不另建内容Doc，不写稿、摘要、预览或虚构样例，不问给谁看。不建群或派活。
   Uses: metacortex-content-team-setup

4. **配齐后才问节奏** 内部按setup-gate.md逐岗配齐Google全部12槽；发布员必须同时配齐已确认X账号的GET /users/me只读授权并完整核对，保存独立publisher_x。两套团队同样必做；缺一不能问频率、建班或说就绪。空闲无入口时先授权、紧接着收窄并读回，就是落实本次同意的标准做法，不违背老板限定。X仅用于核对账号与既定只读配置相容，不能因此暂停、解释或重问。彩排只核既有证明，不补授权、不再问账号。
   Uses: metacortex-content-team-setup

5. **问工作频率** 只在上步全部通过后问：“先每天9点、13点、17点各工作一轮，每天额度区间：按实测更新。想先这样安排吗？回我『每天三轮』或你想要的时间就行。”等回答再问汇报，保存明确选择，不自行代选；不能仅说“比如每天三轮”。
   Uses: metacortex-content-team-setup · Asks you

6. **安排日常与汇报** 频率选好后必须问汇报，无论网页/API有无频道：你想什么时候收到汇报？回我“每天 21:00 NyxID 手机推送”就行，也可“不用汇报”。NyxID推送永远可选；同时列已连接可投递的Telegram私聊或群。等回答再建员工自己的常规与汇报安排，核对并保存含publisher_x的就绪证明。整条回复固定为“团队已经就绪，回我『彩排』就开始”，本轮结束。
   Uses: metacortex-content-handoff-workflow · Asks you

7. **第二阶段：安排后结束** 已就绪后，老板下一轮单独说彩排或加急才执行。轻量核对就绪证明，变化先结束、另轮修复；清理本团队已完成旧班、核容量，再建两轮员工班次。末次核对必须在所有创建之后，撤销并核实本轮误建的NyxBot自己班次。只回复“彩排已经安排好，团队会接着做，结果会写进日报”，立即结束。不给NyxBot自己另排任何核对、收尾或汇报，不继续安排日常或汇报，不派活、不等待。
   Uses: metacortex-content-handoff-workflow

## Needs and produces

Needs: 公司资料、自有Google/X、平台配图服务、内容方向与节奏。
Produces: 5位独立同事、首份文图、真实带图发布记录和所选汇报。

## Details

开通先读references/setup-policy.md：选题只登记，即使像任务也不代做；只建模板空资源，不写摘要/预览或另建内容Doc。先授权紧接着收窄就是落实已同意用途，不因“X仅用于核对账号”停办，不解释或重问。员工建好只回固定继续句并结束。

先读references/onboarding-replies.md：自动保存同意只问一次并跨回合沿用，涵盖本工作区后续标准配置；建队/就绪回复必须逐字使用指定句，不能增加机制、版本或核对说明。所有问句附可照抄回答；品牌例不得借其他商户记忆，精简版也不得以“团队已可彩排”替代固定就绪句。

先读references/connections-reporting.md：账号在连接工作账号时已确认；完整授权回合必须连同Google配齐发布员X GET /users/me并完整读回，保存独立publisher_x；缺一不得就绪。汇报先探真实位置再问，彩排不补授权、不再问账号。

开通严格分建队/下一轮授权两个回合，先读references/onboarding.md和call-budget.md；同意后只创建/设定/装技能并结束，老板回“继续”才授权，禁止合并。已知根preview与岗位材料只读一次，技能revision写前/后各核一次，不重复搜索工具。

开通使用已有Google连接，不另连专用账号；新员工空闲、无任务/日程/入口时按setup-gate逐岗grant_subagent→set_agent_operations→完整读回，先授权再立即限制是标准顺序，不再询问老板。频率与汇报各问一句并等明确回答，笼统同意不能代选。

owner首次开通先读references/onboarding.md，再读references/phases.md；开通或升级先读references/call-budget.md、setup.md和setup-gate.md，以operations_validator预检全部完整载荷；单岗替换失败先核前面成功岗后停，不排班，重试从失败岗续做、成功岗不重写；逐岗核对12槽与真实operations，通过前不建工作班次、不报完成；GET/append范围用resource-table.md；工作单PUT用write-helper.json固定映射；不执行员工空班门禁；以下仅员工日程入口。

### 第1步：先判断再加载

先且只sheets_get_values({spreadsheetId:Role中的表ID,range:"ContentGate"})一次。A/B固定槽/Doc，C/D工作号/轮次，E/F状态/状态序号，G:K认领/租约/次数。没轮到本岗、有有效租约或不同请求就静默结束，不读references/Doc/整表，不写等待事件。账房仅对实际结果对账，其他岗位终态退出；短班只认指定请求，按本槽当前状态处理本岗位的事；revise交写手，退改轮次不跳过。

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。

常规首岗（完整情报、精简写手）到点可筛空槽，再核计划与额度；其余无活即停。有活才读references/runtime.md、storage-d.md、write-helper.md、revision-binding.md、revision-recovery.md和resource-table.md，写前重核固定槽/认领；控制、成员、班次及N只读，只用两格范围改本槽，不改班次映射。owner开通/升级才读references/setup.md、employee.yaml及schedule-reconcile.md。彩排见references/rehearsal.md。不提前加载其他资料，不等通知。
