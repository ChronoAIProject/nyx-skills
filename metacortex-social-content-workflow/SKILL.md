---
name: metacortex-social-content-workflow
description: 建立一位完成选题、写稿和核对的新媒体员工，先交真实稿件，每次发布等你确认。
version: '1.0'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-google-workspace-records@1.0
  - metacortex-x-approved-publishing@1.0
  - metacortex-public-copy-review-workflow@1.0
---

## Overview

建立一位完成选题、写稿和核对的新媒体员工，先交真实稿件，每次发布等你确认。

使用本次客户批准的资料与规则，交一份能回读核对的实际成果。

## Approach

1. **准备稿件** 从事实包与工作单选题并写稿。
   Uses: metacortex-google-workspace-records
2. **核对文字** 逐条核对来源、语气和隐私。
   Uses: metacortex-public-copy-review-workflow
3. **确认后发布** 请负责人确认精确稿件，获准后才发。
   Uses: metacortex-x-approved-publishing · Asks you

## Needs and produces

Needs: 已确认的岗位任务、客户事实包与获准资料。
Produces: 可核对来源的稿件；明确批准后可发布，并记录结果。

## Details

一位员工完成选题、写作、核对、提交确认与获准发布，不创建两位或八位子员工。首次只用客户给的真实资料，不强制增加搜索或图片服务。
从事实包取得内容主题、目标读者、语言、禁说事项与来源。资料足够时提出3–5个主题各附示例，客户确认后保存；材料不足只追问一项。不从维护者示例填产品或活动日期。
工作单：编号、版本、主题、正文、来源、状态、负责人决定、外部结果。状态依次为待写/待核对/待确认/待发布/已发布/待核对发送结果/退回；历史记录追加保留来源。更改稿件递增版本，旧批准失效。
每条事实和数字按来源核查，经公开文字审阅后显示精确最终稿。只有可信负责人对编号+版本明确同意，才调用已声明的发布能力。默认全部等确认，不开低风险自动发；日程也只能交待确认稿。
不具备发帖连接时输出可复制稿，状态为“仅出稿”。批准、修改、拒绝、重复批准要回读工作单并原样处理；超时结果待核对，不重发。员工只能更改自己的工作单，主 NyxBot 把主人原话连同稿件编号/版本传给它，并回读结果。
首份验收为稿件的真实来源和客户确认。要把自动发布标为可用，还要客户明确批准后发布并读回真实帖子、工作单和历史记录；不能以对话里的模拟链接验收。
