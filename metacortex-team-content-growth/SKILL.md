---
name: metacortex-team-content-growth
description: 内容增长：四位内容同事与一位舆情分析师配合，必须配图，按规则自动工作并按你的选择汇报。
version: '1.29'
metadata:
  category: plain
  tag:
  - ai-employee
  - combination
  depends-on:
  - metacortex-employee-goal-intake@1.7
  - metacortex-company-facts-workflow@1.7
  - metacortex-content-team-setup@1.29
  - metacortex-content-handoff-workflow@1.29
  - metacortex-employee-brand-watch@1.7
---

## Overview

你会得到5位各司其职的同事：写手、综合审稿、配图工作室、发布员，再加一位舆情分析师，持续整理公开口碑。适合已有素材和方向、希望轻量持续发图文的商户。每人只干一类事，不由同一人包办。

配图暂不可用时可先彩排全部分工，交完整正文但不发出；正式首稿连同配图给你看一眼，之后事实与语气检查合格的常规图文自动按时发布。两套都必须配图；图片未接好时会保留未完成，不会发成纯文字。危机、额外价格和规则外承诺先请你决定，不承诺粉丝或销量增长。

请准备Google、X与平台配图服务和公开检索账号及公司资料。会建立这些员工和共同工作记录，保留现有资料。员工每天工作会持续消耗 NyxID 额度，各位分别计量。汇报时间和位置由你选，也可不用汇报。

## Approach

1. **确认内容目标** 员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。对老板只说『已更新到最新版』，不说版本号、技能名或 Ornn。已有的方向、素材和节奏直接沿用，真缺信息才问：你想先发什么内容？回我“这周介绍新品，每天一条”就行。更新已有团队也逐人核对自动工作安排，缺了先补好；确认每位都能自己按时工作后才说更新完成。更新与彩排分开；只更新就回复已更新。团队已开通时，彩排或加急直接执行最后一步，不再走开通或日常安排。 品牌例只用本商户或中性写法；每问附可照抄回答，含改/新建与保存。
   Uses: metacortex-employee-goal-intake · Asks you

2. **整理公司资料** 整理你的产品介绍、可公开素材和品牌语气，供各位同事共用。
   Uses: metacortex-company-facts-workflow

3. **连接工作账号** 沿用已有Google、X、配图及检索账号，不另连专用账号；先核实X账号，请你确认实际用户名，确认过就沿用。要让团队自动保存成果吗？回我“同意自动保存”就行。整个开通只问这一次，已同意直接沿用。配图不可用可选先彩排；这只记录首轮模式，仍要完成全部开通安排，不立即开跑。
   Uses: metacortex-content-team-setup · Asks you

4. **安排各位同事** 最初自动保存同意已覆盖后续准备，不再征同意或解释机制。老板同意后，这轮只建好各位同事，并确认各自负责的事。整条回复只用“团队已经建好，回我『继续』我把大家的工作安排好”，本轮结束；不附机制说明或再次确认问题。等下一轮“继续”才把大家接下来的工作准备好；全部完成才问日常节奏和汇报。不建群、不群聊或私信派活，不代写业务材料，不给NyxBot自己安排核对。
   Uses: metacortex-content-team-setup

5. **安排舆情同事** 建立舆情分析师，持续整理公开口碑，遇到需要公开回应的负面问题先请你决定。
   Uses: metacortex-employee-brand-watch

6. **安排日常与汇报** 先问：每天9点、13点、17点各工作一轮，每天额度区间：按实测更新。回我“每天三轮”或你想要的时间就行。等回答再问：频率选好后必须问汇报，无论网页/API有无频道：回我“每天 21:00 NyxID 手机推送”就行，也可以“不用汇报”。NyxID推送永远可选，不加设备门槛；同时列出已连接且能投递的Telegram私聊或群，等待回答。选好后建妥各位的日常安排，整条回复固定为“团队已经就绪，回我『彩排』就开始”，本轮结束，不简写成已完成排班。
   Uses: metacortex-content-team-setup · Asks you

7. **第二阶段：安排后结束** 团队已就绪后，等你下一轮说彩排或加急才安排。确认团队可用，清理已完成的本团队旧安排，再排两轮员工工作；不给NyxBot自己另排任何核对、收尾或汇报。最后确认无误，只回复“彩排已经安排好，团队会接着做，结果会写进日报”，立即结束。不建群、不群聊或私信派活、不代写业务材料、不等待，不继续安排日常或汇报。
   Uses: metacortex-content-handoff-workflow · Asks you

## Needs and produces

Needs: 公司资料、自有Google/X、平台配图服务、内容方向与节奏。
Produces: 5位独立同事、首份文图、真实带图发布记录和所选汇报。

## Details

先读references/onboarding-replies.md：自动保存同意只问一次并跨回合沿用，涵盖本工作区后续标准配置；建队/就绪回复必须逐字使用指定句，不能增加机制、版本或核对说明。所有问句附可照抄回答；品牌例不得借其他商户记忆，精简版也不得以“团队已可彩排”替代固定就绪句。

先读references/connections-reporting.md：账号在连接工作账号时已确认；完整授权回合必须连同Google配齐发布员X GET /users/me并完整读回，保存独立publisher_x；缺一不得就绪。汇报先探真实位置再问，彩排不补授权、不再问账号。

开通严格分建队/下一轮授权两个回合，先读references/onboarding.md和call-budget.md；同意后只创建/设定/装技能并结束，老板回“继续”才授权，禁止合并。已知根preview与岗位材料只读一次，技能revision写前/后各核一次，不重复搜索工具。

开通使用已有Google连接，不另连专用账号；新员工空闲、无任务/日程/入口时按setup-gate逐岗grant_subagent→set_agent_operations→完整读回，先授权再立即限制是标准顺序，不再询问老板。频率与汇报各问一句并等明确回答，笼统同意不能代选。

owner首次开通先读references/onboarding.md，再读references/phases.md；开通或升级先读references/call-budget.md、setup.md和setup-gate.md，以operations_validator预检全部完整载荷；单岗替换失败先核前面成功岗后停，不排班，重试从失败岗续做、成功岗不重写；逐岗核对12槽与真实operations，通过前不建工作班次、不报完成；GET/append范围用resource-table.md；工作单PUT用write-helper.json固定映射；不执行员工空班门禁；以下仅员工日程入口。

### 第1步：先判断再加载

先且只sheets_get_values({spreadsheetId:Role中的表ID,range:"ContentGate"})一次。A/B固定槽/Doc，C/D工作号/轮次，E/F状态/状态序号，G:K认领/租约/次数。没轮到本岗、有有效租约或旧轮次就静默结束，不读references/Doc/整表，不写等待事件。账房仅对实际结果对账，其他岗位终态退出；短班只认instruction指定工作。

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。

常规首岗（完整情报、精简写手）到点可筛空槽，再核计划与额度；其余无活即停。有活才读references/runtime.md、storage-d.md、write-helper.md、revision-binding.md和resource-table.md，写前重核固定槽/认领；控制、成员、班次及N只读，只用两格范围改本槽，不改班次映射。owner开通/升级才读references/setup.md、employee.yaml及schedule-reconcile.md。彩排见references/rehearsal.md。不提前加载其他资料，不等通知。
