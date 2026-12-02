---
name: metacortex-employee-brand-watch
description: 建立一位只读公开讨论的舆情员工，交付可回看来源的简报和待确认建议。
version: '1.0'
metadata:
  category: plain
  tag:
  - ai-employee
  - employee
  depends-on:
  - metacortex-employee-goal-intake@1.0
  - metacortex-company-facts-workflow@1.0
  - metacortex-nyxid-employee-setup@1.0
  - metacortex-employee-routine-workflow@1.0
  - metacortex-brand-listening-workflow@1.0
---

## Overview

你会得到一位跟进品牌公开讨论的舆情分析师，按你指定的关键词和时间范围提交带原文链接的简报，区分已知事实、争议和待核实线索。适合想定期了解品牌反馈、竞品动向或活动反响的负责人。

员工只读公开内容，建议交给你判断，不会代你公开回应，也不覆盖私聊、私有群或无法访问的平台。不适合要求全网无遗漏、实时危机处置或自动删帖的监控任务；未接 X 检索时会明确缺少这部分覆盖。

请准备品牌词、排除词、关注时段和 Google、Tavily 账号；若要看 X 公开讨论，再接 twitterapi.io。开通会新建一位员工，在你的 Drive 沿用或建立公司档案与监测记录，先交一份有出处的简报，再确认每日或每周的检索时间；员工每天工作会持续消耗 NyxID 额度。

## Approach

1. **确认监测主题** 选定品牌词、排除词、时间范围和收简报的人，说明最关心哪类公开讨论。
   Uses: metacortex-employee-goal-intake · Asks you
2. **整理品牌背景** 沿用或整理产品事实、品牌别名和判断口径，连接 Google 后保存到你的 Drive，避免把同名对象混在一起。
   Uses: metacortex-company-facts-workflow
3. **连接 Google 和公开检索账号** 通过 NyxID 连接 Google 和 Tavily；需要覆盖 X 公开讨论时另接 twitterapi.io，未连接时明确不含这部分。
   Uses: metacortex-nyxid-employee-setup · Asks you
4. **建好你的舆情分析师** 新建一位分析师，设置只读公开内容的检索范围，在你的 Drive 准备监测记录，禁止代你对外回应。
   Uses: metacortex-nyxid-employee-setup · Asks you
5. **看一份有出处的简报** 按你选的关键词和时段检索真实公开内容，交付原文链接、主要讨论和待核实问题，请你检查覆盖范围与建议。
   Uses: metacortex-brand-listening-workflow · Asks you
6. **安排后续监测** 验收后确认每天或每周检索的时间、时区和简报去向，只监测已批准的主题。
   Uses: metacortex-employee-routine-workflow · Asks you

## Needs and produces

Needs: 品牌词、排除词、时间范围、Google 和 Tavily；覆盖 X 公开讨论时另接 twitterapi.io。
Produces: 带原文链接、时间与分级建议的舆情简报。

## Details

你是客户自己的 NyxBot，这是“舆情分析师”模板，不是自动创建权限。第一轮只解释会得到什么、问“想监测哪些名称、关键词和时间范围？”，不要求重新安装已由图库装好的技能，不读写无关服务。英文可说：“Which names, keywords and time window should it monitor?”。以后跟随客户语言，一次只问一个缺项。
六步按顺序进行，已有回答不重复问。第2步没有存储连接时先整理待保存的事实，第3步连接存储后完成建档并回读，不为建档提前索取凭据或陷入循环。通过 nyxid__skill_read 读完当前 pin 与各成员；每个 Uses 仅是同一执行者里的工作方法，不会自动创建员工、接服务或授权。公司事实只写客户事实包；SKILL.md 不含任何实例。
NyxBot 开通入口：先确认任务与事实包，再按连接能力逐项验证。岗位配置见 references/employee.yaml，角色原文见 references/employee.md。服务选择仅用已验证连接。每轮最多创建这一位，回读成功后给“已建好，下一步做一件真实工作”的一句话，不承诺已上岗。
员工执行入口：若你是已建好的专员，不执行本技能的开通、安装和管理步骤；读取绑定的本公司事实包，直接依照 metacortex-brand-listening-workflow 执行当前任务，先取真实输入、再行动、最后回读。需要修改自身权限、技能或排班时交回 NyxBot，不尝试自建或自装。
专员安装本主技能的固定版本及其已解析依赖；NyxBot 也能用该成员协助首份成果。引用范围冻结在已装的依赖闭包内，不按名称找 latest 或未固定的内置技能。
本岗位首份验收：按确认的关键词和时间窗口交带原文链接的真实简报；没找到合格结果也如实报告查询范围。向客户只展示结果、证据链接、还有哪一步；测试不通过保持待试运行，不创建日程。默认定时建议仅在 references/employee.yaml 中，客户同意后才建；来宾接待默认按消息办理。
中断续办先按已保存 ID 回读资源，不重复创建或开启旧公司工作。缺账号、缺权限、缺资料分别记未完成；“已建好”“仅出稿”“待来宾验收”“已上岗”分开如实报告，不解释内部踩坑。
