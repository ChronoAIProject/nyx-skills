---
name: metacortex-brand-listening-workflow
description: 建立一位只读公开讨论的舆情员工，交付可回看来源的简报和待确认建议。
version: '1.0'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-google-workspace-records@1.0
  - metacortex-tavily-source-search@1.0
  - metacortex-x-public-listening@1.0
---

## Overview

建立一位只读公开讨论的舆情员工，交付可回看来源的简报和待确认建议。

使用本次客户批准的资料与规则，交一份能回读核对的实际成果。

## Approach

1. **查公开材料** 按已确认窗口检索允许的来源。
   Uses: metacortex-tavily-source-search
2. **查公开讨论** 读取获准平台的公开帖子并去重。
   Uses: metacortex-x-public-listening
3. **保存简报** 保留证据、分级与覆盖缺口。
   Uses: metacortex-google-workspace-records

## Needs and produces

Needs: 已确认的岗位任务、客户事实包与获准资料。
Produces: 带原文链接、时间与分级建议的舆情简报。

## Details

先确认品牌/产品名、排除词、平台、时间窗口和什么情况要提醒。来源只限客户批准的公开内容，使用已声明搜索和公开讨论读取能力；不登录抓取、私信或绕过平台限制。
每条发现记录原帖/网页链接、作者或来源、发生时间、读取时间、原句、去重键与判断依据。负面/中性/正面的分类区分原文和分析；单条帖子不能推断整个市场比例。
输出简报包含重点发现、证据、查询范围、覆盖缺口和需负责人确认的建议。没找到时说“本次查询未找到合格结果”，不说“没有负面舆情”。数据源未接不伪造零。
只做监测与建议；即使客户选了社群组合，也不自动公开回复。建议稿交负责人批准后，另按社群员工的公开边界办理。
