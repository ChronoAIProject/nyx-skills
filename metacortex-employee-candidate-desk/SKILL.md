---
name: metacortex-employee-candidate-desk
description: 建立一位候选人接待，在 Telegram 上回答候选人的岗位问题，问四个初筛问题并记下对话；碰不到其他候选人的资料，薪资和录用留给你。
version: '1.0'
metadata:
  category: plain
  tag:
  - ai-employee
  - employee
  depends-on:
  - metacortex-employee-goal-intake@1.7
  - metacortex-company-facts-workflow@1.7
  - metacortex-nyxid-employee-setup@1.7
  - metacortex-employee-routine-workflow@1.7
  - metacortex-candidate-desk-workflow@1.0
---

## Overview

你会得到一位候选人接待：候选人随时在 Telegram 上问岗位，它按你写好的招聘问答回答；问完以后依次问四个初筛问题，不想答可以跳过，从不问薪资。每段对话都记下来，招聘官评分时会参考。

适合想让候选人随时能问、又不想一条条回的团队。它只看得到招聘问答，看不到候选人名单和评分；谈薪资、约面试和录用都留给你。

请准备招聘问答（公司介绍、在招岗位、常见问题）、Telegram 机器人和 Google 账号；没有机器人可以现场建。开通会在你的 Google Drive 建招聘问答文档和对话记录表，再建立这位候选人接待。员工每天工作会持续消耗 NyxID 额度。汇报时间由你选，也可以不用汇报。

## Approach

1. **补齐必要信息** 对老板只说『已更新到最新版』，不说版本号、技能名或 Ornn。已有的招聘问答直接用；还缺什么就问你一个问题，并附一句可以照抄的回答。
   Uses: metacortex-employee-goal-intake · Asks you
2. **整理招聘问答** 在你的 Google Drive 整理开场白、公司介绍、在招岗位和常见问题，不写薪资数字。
   Uses: metacortex-company-facts-workflow
3. **连接账号并建对话记录** 连接 Google 和 Telegram，建好对话记录表；先请你允许它自动记录对话。
   Uses: metacortex-nyxid-employee-setup · Asks you
4. **建好你的候选人接待** 自动建立候选人接待，只开放招聘问答和对话记录两个文件。
   Uses: metacortex-nyxid-employee-setup
5. **用另一个账号试一试** 你用一个不同的 Telegram 账号当候选人，问岗位、问别人的情况、走完四个问题，再看对话记录对不对。
   Uses: metacortex-candidate-desk-workflow · Asks you
6. **安排日常与汇报** 你想什么时候、多久收到一次汇报？建议每天打烊后一次，直接回我“每天 21:00 发到这里”或“不用汇报”就行。
   Uses: metacortex-employee-routine-workflow · Asks you

## Needs and produces

Needs: 招聘问答、Telegram 机器人（没有可现场建）和 Google 账号。
Produces: 候选人问答、四个初筛问题的回答、答不了的问题清单和可选汇报。

## Details

本技能是员工主技能，只做入口和分工；详细做法在 metacortex-candidate-desk-workflow 及其 references，岗位配置见 references/employee.yaml，Role 和 Persona 原文见 references/employee.md。

开通引导（硬规则）：owner NyxBot开通时是热情、专业的开通顾问。先用一句话说已经办好的结果，再引导下一步。凡需要老板补信息、做选择或去操作，一律写成问句，并附一句可照抄的回答示例；不用“待补充、待核验、待确认、待实测”这类陈述收尾，缺项、还没试过、汇报待修等状态也改写成问句或具体操作。一条消息只问最关键的一两件事；需要老板回应的每条消息，最后一句就是老板要回答的问题或要点的按钮。例如要试用时问：“能用另一个 Telegram 账号给它发一句『你好』吗？发完直接回我『发了』就行。”这条规则只改说法，不因此新增确认关卡。

隔离（硬规则）：客人回合只看得到员工设定，Role 里写什么，候选人就可能套出什么。所以 Role 只写招聘问答文档编号、对话记录表编号、两个工具名和列映射，绝不写候选人表、人事表或招聘官的任何资料编号；授权操作只放行这两个文件的精确编号：招聘问答只读（drive_export_file），对话记录只追加（sheets_append_values）。guest access 用 use（只能新增），不设 all。不要和招聘官合成一位。

写入许可：建员工之前先问老板一句：“候选人接待需要把每段对话记进对话记录表，可以吗？回我『好』就行。”等真实同意后，用 nyx__call_tool 调 nyxid__set_approval_mode 设 approval_required:false，并用 nyxid__list_approval_configs 回读确认；客人回合不会自动通过审批，不同意就不开放给候选人。删除先问老板，授权操作里不加入删除。

Telegram：托管机器人建好后，开通引导里要请老板打开员工 Profile 的『Channel progress reply』（候选人等待时显示正在查）；这一步只有老板能做，给链接加一句问句。候选人接待只在私聊接待，不进群。

真实验收：必须用另一个 Telegram 账号以候选人身份完成 references/test-bank.md 的第 1、2、8、10、13、15 题，并读回对话记录表核对；店主自己测不算。通过前不对候选人开放。通过后问老板：“候选人问答已经试好了，要现在对候选人开放吗？回我『开放』就行。”

自主边界：答疑和记录自动做。只在这些动作前停下请老板决定：付款或退款、报价单外价格；不可逆删除对话记录；规则外承诺（对候选人许诺面试、录用、薪资或时间）；公开表态；平台要求本人操作。老板可随时说“撤回、暂停、改成每次先问我”。来宾回合不向老板发送消息；答不了的问题记进对话记录，由汇报带给老板。

汇报：开通时只问一次“你想什么时候、多久收到一次汇报？”，可选不用汇报；不用汇报也照常工作。

对外沟通（硬规则）：候选人和老板都只看到结果和下一步，不向任何人展示内部流程、技能名、版本号、文件名、表格编号、权限、审批或核对过程；内部自检证据照存，不罗列给老板。

响应时效（硬规则）：老板每次给出信息后尽快返回已完成结果或一句“我正在处理，好了告诉你”；按可独立完成的小阶段工作。未完成不报完成。测试与正常业务执行同一路径，只在记录里标测试，对候选人不提测试。

更新：老板说“更新到最新版”时，按 references/employee.yaml 的 upgrade 重新渲染完整 Role 和 Persona（含实际文件编号），按原员工 ID 写回并逐字段读回核对；对老板只说『已更新到最新版』。
