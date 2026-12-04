---
name: metacortex-team-content-growth
description: 内容增长：四位内容同事与一位舆情分析师配合，必须配图，按规则自动工作并按你的选择汇报。
version: '1.20'
metadata:
  category: plain
  tag:
  - ai-employee
  - combination
  depends-on:
  - metacortex-employee-goal-intake@1.7
  - metacortex-company-facts-workflow@1.7
  - metacortex-content-team-setup@1.20
  - metacortex-content-handoff-workflow@1.20
  - metacortex-employee-brand-watch@1.7
---

## Overview

你会得到5位各司其职的同事：写手、综合审稿、配图工作室、发布员，再加一位舆情分析师，持续整理公开口碑。适合已有素材和方向、希望轻量持续发图文的商户。每人只干一类事，不由同一人包办。

配图暂不可用时可先彩排全部分工，交完整正文但不发出；正式首稿连同配图给你看一眼，之后事实与语气检查合格的常规图文自动按时发布。两套都必须配图；图片未接好时会保留未完成，不会发成纯文字。危机、额外价格和规则外承诺先请你决定，不承诺粉丝或销量增长。

请准备Google、X与平台配图服务和公开检索账号及公司资料。会建立这些员工和共同工作记录，保留现有资料。员工每天工作会持续消耗 NyxID 额度，各位分别计量。汇报时间和位置由你选，也可不用汇报。

## Approach

1. **确认内容目标** 员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。对老板只说『已更新到最新版』，不说版本号、技能名或 Ornn。已有的方向、素材和节奏直接沿用，真缺信息才问：你想先发什么内容？回我“这周介绍新品，每天一条”就行。更新已有团队也逐人核对自动工作安排，缺了先补好；确认每位都能自己按时工作后才说更新完成。更新与彩排分两次对话；只要求更新就只回复已更新，同时要求彩排或加急就请你下一句再说，然后结束这次对话。
   Uses: metacortex-employee-goal-intake · Asks you
2. **整理公司资料** 整理你的产品介绍、可公开素材和品牌语气，供各位同事共用。
   Uses: metacortex-company-facts-workflow
3. **连接工作账号** 连接Google、X与平台配图服务及公开检索账号；缺授权请你点击。自动保存和发布前先问你一句，等同意后再安排员工。 配图不可用时问：要先彩排一遍、只看成果不发出去吗？回我“先彩排”就行。
   Uses: metacortex-content-team-setup · Asks you
4. **安排各位同事** 建立4位独立内容同事：写手、综合审稿、配图工作室、发布员。每位只负责自己的事，成果交给下一位。
   Uses: metacortex-content-team-setup
5. **安排第一项内容** 更新好后，等你下一次说彩排或加急才安排；先确认之前的安排仍然有效，有变先请你更新，不在这次重新更新。彩排或加急另排两轮短班，约每10分钟接着做；安排好就交给他们。彩排交完整正文，内容不发出去。正式首份文图会先给你看。 安排并确认后就结束，不给NyxBot自己另排任何核对、收尾或汇报；结果写进日报。 建班前清理本团队已完成旧班并核容量；不够就一个不建，补不齐就结束，禁止消息派活或等待员工。
   Uses: metacortex-employee-brand-watch
6. **看首份文图** 先问：每天9点、13点、17点各工作一轮，每天额度区间：按实测更新。你想用每天三轮，还是换个频率？选好再安排。接着问你想什么时候、多久收到汇报，也可不用汇报。
   Uses: metacortex-content-handoff-workflow · Asks you
7. **安排日常与汇报** 各位的工作时间安排好就问，不等首份成果：你想什么时候、多久收到一次汇报？建议每天打烊后一次，可回“每天21:00发到这里”或“不用汇报”。各位同事照常工作，汇报只问这一次。
   Uses: metacortex-content-team-setup · Asks you

## Needs and produces

Needs: 公司资料、自有Google/X、平台配图服务、内容方向与节奏。
Produces: 5位独立同事、首份文图、真实带图发布记录和所选汇报。

## Details

owner先读references/phases.md；开通或升级先读references/call-budget.md、setup.md和setup-gate.md，以operations_validator预检全部完整载荷；单岗替换失败先核前面成功岗后停，不排班，重试从失败岗续做、成功岗不重写；逐岗核对12槽与真实operations，通过前不建工作班次、不报完成；范围只用resource-table.md的原样名称；不执行员工空班门禁；以下仅员工日程入口。

### 第1步：先判断再加载

先且只sheets_get_values({spreadsheetId:Role中的表ID,range:"ContentGate"})一次。A/B固定槽/Doc，C/D工作号/轮次，E/F状态/状态序号，G:K认领/租约/次数。没轮到本岗、有有效租约或旧轮次就静默结束，不读references/Doc/整表，不写等待事件。账房仅对实际结果对账，其他岗位终态退出；短班只认instruction指定工作。

常规首岗（完整情报、精简写手）到点可筛空槽，再核计划与额度；其余无活即停。有活才读references/runtime.md、storage-d.md和resource-table.md，写前重核固定槽/认领；控制、成员、班次及N只读，只用两格范围改本槽，不改班次映射。owner开通/升级才读references/setup.md、employee.yaml及schedule-reconcile.md。彩排见references/rehearsal.md。不提前加载其他资料，不等通知。
