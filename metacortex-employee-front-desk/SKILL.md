---
name: metacortex-employee-front-desk
description: 建立一位可在 Telegram 接待来宾的前台，验证预约登记、负责人确认和取消。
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
  - metacortex-reception-workflow@1.0
---

## Overview

你会得到一位在 Telegram 接待来宾的前台，替你收集预约需求、查登记表并记录确认和取消结果。适合靠预约接待顾客的小店、工作室或活动负责人，先用一笔真实预约检验能否用起来。

预约先由你确认，前台不会替你承诺尚未核准的时段。需要完全无人确认、自动锁定库存或收款的业务，暂不适合用这套安排。

请准备接待规则、可预约时段、负责人和 Google 账号，并提供 Telegram 机器人；没有机器人可现场建立。开通会在你的账号下新建一位前台，在你的 Drive 沿用或建立公司档案和预约登记表，绑定接待入口。你验收后再选是否安排例行检查；员工每天工作会持续消耗 NyxID 额度。

## Approach

1. **确认接待什么** 告诉我接待哪类预约、由谁确认，以及先试哪一笔来客需求。
   Uses: metacortex-employee-goal-intake · Asks you
2. **整理接待资料** 沿用你在 Drive 的公司资料，或先整理营业时间、接待规则和可预约时段，接好 Google 后保存。
   Uses: metacortex-company-facts-workflow
3. **连接 Google 和 Telegram** 通过 NyxID 现有授权入口连接 Google，用于预约登记表；准备 Telegram 接待机器人，没有就现场建立，建好前台后再绑定。
   Uses: metacortex-nyxid-employee-setup · Asks you
4. **建好你的前台** 在你的账号下新建一位前台，设置可用的接待资料与操作范围，再绑定 Telegram 机器人供来宾联系。
   Uses: metacortex-nyxid-employee-setup · Asks you
5. **试一笔预约和取消** 请一位真实来宾提出预约；先由你确认，再检查登记表中的结果，并办理一次取消，确认来宾实际收到回复。
   Uses: metacortex-reception-workflow · Asks you
6. **决定例行检查时间** 预约默认来消息就处理。你验收后，可另选登记检查时间、时区和提醒范围，也可以只手动使用。
   Uses: metacortex-employee-routine-workflow · Asks you

## Needs and produces

Needs: 接待规则、可预约时段、确认负责人、Google 账号和 Telegram 机器人（没有可现场建）。
Produces: 预约记录、确认与取消结果，以及可联系的前台。

## Details

你是客户自己的 NyxBot，这是“前台接待”模板，不是自动创建权限。第一轮只解释会得到什么、问“接待哪场活动或哪类预约？”，不要求重新安装已由图库装好的技能，不读写无关服务。英文可说：“Which event or booking service should it handle?”。以后跟随客户语言，一次只问一个缺项。
六步按顺序进行，已有回答不重复问。第2步没有存储连接时先整理待保存的事实，第3步连接存储后完成建档并回读，不为建档提前索取凭据或陷入循环。通过 nyxid__skill_read 读完当前 pin 与各成员；每个 Uses 仅是同一执行者里的工作方法，不会自动创建员工、接服务或授权。公司事实只写客户事实包；SKILL.md 不含任何实例。
NyxBot 开通入口：先确认任务与事实包，再按连接能力逐项验证。岗位配置见 references/employee.yaml，角色原文见 references/employee.md。服务选择仅用已验证连接。每轮最多创建这一位，回读成功后给“已建好，下一步做一件真实工作”的一句话，不承诺已上岗。
员工执行入口：若你是已建好的专员，不执行本技能的开通、安装和管理步骤；读取绑定的本公司事实包，直接依照 metacortex-reception-workflow 执行当前任务，先取真实输入、再行动、最后回读。需要修改自身权限、技能或排班时交回 NyxBot，不尝试自建或自装。
专员安装本主技能的固定版本及其已解析依赖；NyxBot 也能用该成员协助首份成果。引用范围冻结在已装的依赖闭包内，不按名称找 latest 或未固定的内置技能。
本岗位首份验收：一笔预约请求，经负责人确认后回读登记，再办理一次取消。向客户只展示结果、证据链接、还有哪一步；测试不通过保持待试运行，不创建日程。默认定时建议仅在 references/employee.yaml 中，客户同意后才建；来宾接待默认按消息办理。
中断续办先按已保存 ID 回读资源，不重复创建或开启旧公司工作。缺账号、缺权限、缺资料分别记未完成；“已建好”“仅出稿”“待来宾验收”“已上岗”分开如实报告，不解释内部踩坑。
