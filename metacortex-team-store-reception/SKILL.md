---
name: metacortex-team-store-reception
description: 依次建立前台与社群两位员工，共用公司资料，分别验证预约与真实社群答复。
version: '1.0'
metadata:
  category: plain
  tag:
  - ai-employee
  - combination
  depends-on:
  - metacortex-employee-goal-intake@1.0
  - metacortex-company-facts-workflow@1.0
  - metacortex-employee-front-desk@1.0
  - metacortex-employee-community-support@1.0
  - metacortex-employee-routine-workflow@1.0
---

## Overview

你会依次得到前台接待和社群运营两位员工：前台在 Telegram 收集预约，社群员工在指定群回答常见问题。适合同时有预约来客和客户群的门店，两位共用你认可的公司资料，各交一份真实成果。

预约先由你确认；群里缺少依据的问题转给负责人，员工不会代你承诺赔付或公开内部资料。不适合需要自动收款、无人确认预约，或只需要一个简单群机器人的安排。

请准备接待规则、常见问题、Google 账号、Telegram 接待机器人和群管理权限；缺少机器人可现场建立。开通会逐位新建两名员工，在你的 Drive 沿用或建立一份公司档案、预约表和群问题记录，并分别绑定接待与群入口。每位验收后再安排例行工作；员工每天工作会持续消耗 NyxID 额度，两位员工分别产生用量。

## Approach

1. **确认门店接待范围** 选定预约类型、Telegram 客户群和负责人，分别确定一笔预约与一次群内问答的验收方式。
   Uses: metacortex-employee-goal-intake · Asks you
2. **整理共用公司资料** 沿用或整理营业时间、接待规则和常见问题，连接 Google 后只在你的 Drive 保存一份公司档案，两位按各自权限使用。
   Uses: metacortex-company-facts-workflow
3. **先建前台并试一次预约** 连接 Google 预约表与 Telegram 接待机器人，没有机器人就现场建；建好一位前台，请真实来宾预约，先由你确认，再检查登记与取消结果。
   Uses: metacortex-employee-front-desk · Asks you
4. **再建社群员工并试答疑** 复用 Google 公司资料，准备并加入指定群的 Telegram 机器人；建好一位社群员工，请真实群成员提问，检查原群答复与问题记录。
   Uses: metacortex-employee-community-support · Asks you
5. **分别安排例行工作** 两位各自验收后，再确认预约检查或群问题汇总的时间与时区；有一位未通过时，明确停在哪一步。
   Uses: metacortex-employee-routine-workflow · Asks you

## Needs and produces

Needs: 接待规则、群内问答、负责人、Google、Telegram 接待及群机器人和群管理权限。
Produces: 前台与社群两位员工，真实预约与取消结果、群内答复、各自已确认的例行安排或未完成项。

## Details

你仍是用户自己的 NyxBot。组合是同一对话的顺序流程，不是自动装多位员工的 Ornn skillset。
首轮只解释本组合有 2 位员工并确认范围，不做外部变更。共享事实包、服务连接先回读验证再复用；不能共享不同客户的资料。
顺序为 前台接待 → 社群运营。以每个员工主技能的六步为子流程执行，复用已确认答案；每轮最多一次 spawn_subagent。一位验收通过并问清后再进入下一位。
每位专员只安装其员工主技能，不安装这个组合主技能。组合成员的 Uses 只是在同一 NyxBot 内读取固定依赖；实际创建仍调用现有能力。
一位失败就停在它的未完成项；不能把另一位的成功替代这位验收，也不回滚或删除已经创建的员工。
交付逐个列出：已建好/待试运行/仅出稿/已上岗、证据链接、下次时间和待办。用户没有要求自动工作时不建日程。依赖预算由构建器计算，超出16就拒绝打包，不隐藏依赖。
