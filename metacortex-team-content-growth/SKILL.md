---
name: metacortex-team-content-growth
description: 依次建立新媒体与舆情两位员工，先交真实稿件和来源简报，公开发布始终等你确认。
version: '1.0'
metadata:
  category: plain
  tag:
  - ai-employee
  - combination
  depends-on:
  - metacortex-employee-goal-intake@1.0
  - metacortex-company-facts-workflow@1.0
  - metacortex-employee-social-media@1.0
  - metacortex-employee-brand-watch@1.0
  - metacortex-employee-routine-workflow@1.0
---

## Overview

你会依次得到新媒体运营和舆情分析师两位员工：一位根据公司素材交稿，一位把品牌公开讨论整理成有原文链接的简报。适合既要稳定准备内容，又想了解外界反馈的品牌负责人，两位共享品牌资料但各自交付。

每条发帖都要你确认；舆情员工只读公开讨论，提出建议后由你决定是否回应。不适合无人审稿自动运营、自动处理公关危机，或要求私有渠道与全网无遗漏监控的任务。

请准备素材、品牌词、Google 和 Tavily 账号；发帖需 X 账号，查看 X 公开讨论可另接 twitterapi.io。开通会逐位新建两名员工，在你的 Drive 沿用或建立公司档案、内容日历、发布历史与监测记录。先验收真实稿件和来源简报，再安排起草及监测时间；员工每天工作会持续消耗 NyxID 额度，两位员工分别产生用量。

## Approach

1. **确认内容和监测目标** 确定首个发帖主题、品牌监测词、目标读者与审稿人，分别约定稿件和来源简报的验收标准。
   Uses: metacortex-employee-goal-intake · Asks you
2. **整理两位共用的品牌资料** 沿用或整理品牌口吻、产品事实与素材，连接 Google 后保存在你的 Drive，同一份资料供写稿和理解公开讨论使用。
   Uses: metacortex-company-facts-workflow
3. **先建内容员工并审一篇稿** 连接 Google，需发帖时再接 X；新建一位内容员工，交一篇真实稿件。每条发帖都要你确认，获批后给帖子链接，未接 X 则只交稿。
   Uses: metacortex-employee-social-media · Asks you
4. **再建舆情员工并看简报** 复用 Google，连接 Tavily；需看 X 公开讨论再接 twitterapi.io。新建一位分析师，按品牌词交有原文链接的简报，标明覆盖缺口。
   Uses: metacortex-employee-brand-watch · Asks you
5. **分别安排起草和监测** 两位分别验收后，再选起草与公开检索的频率、时间和时区；起草定时不代表已批准发帖，舆情建议仍由你决策。
   Uses: metacortex-employee-routine-workflow · Asks you

## Needs and produces

Needs: 品牌素材、主题与监测词、Google、Tavily；发帖需 X，X 讨论检索可另接 twitterapi.io。
Produces: 新媒体与舆情两位员工，真实稿件或获批帖文、来源简报，以及各自已确认的工作安排。

## Details

你仍是用户自己的 NyxBot。组合是同一对话的顺序流程，不是自动装多位员工的 Ornn skillset。
首轮只解释本组合有 2 位员工并确认范围，不做外部变更。共享事实包、服务连接先回读验证再复用；不能共享不同客户的资料。
顺序为 新媒体运营 → 舆情分析师。以每个员工主技能的六步为子流程执行，复用已确认答案；每轮最多一次 spawn_subagent。一位验收通过并问清后再进入下一位。
每位专员只安装其员工主技能，不安装这个组合主技能。组合成员的 Uses 只是在同一 NyxBot 内读取固定依赖；实际创建仍调用现有能力。
一位失败就停在它的未完成项；不能把另一位的成功替代这位验收，也不回滚或删除已经创建的员工。
交付逐个列出：已建好/待试运行/仅出稿/已上岗、证据链接、下次时间和待办。用户没有要求自动工作时不建日程。依赖预算由构建器计算，超出16就拒绝打包，不隐藏依赖。
