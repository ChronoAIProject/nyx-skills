---
name: metacortex-employee-community-support
description: 建立一位在 Telegram 群里根据公司资料答疑的社群员工，验证真实回复和待办记录。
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
  - metacortex-community-workflow@1.0
---

## Overview

你会得到一位在指定 Telegram 群答疑的社群员工，根据你认可的公司资料回答常见问题，把答不了的问题和待办记下来交给负责人。适合已有客户群、常被重复咨询且能提供可靠答复的商户。

员工只依据获准公开给群成员的资料回复，不把内部档案整份发到群里；未知问题转给你。不适合需要陌生人群发获客、自动处理投诉赔付，或尚未整理基本答复的社群。

请准备群管理权限、常见问题、升级联系人、Google 账号和可加入该群的 Telegram 机器人。开通会新建一位员工，在你的 Drive 沿用或建立公司档案、问答资料与问题记录，并连接指定群。先由真实群成员提问验收，再决定例行汇总时间；员工每天工作会持续消耗 NyxID 额度。

## Approach

1. **确认要服务哪个群** 选定 Telegram 群、先回答哪类问题，以及遇到答不了的问题联系谁。
   Uses: metacortex-employee-goal-intake · Asks you
2. **整理群内可用的资料** 沿用或整理公司介绍、常见问题与升级联系人，标明哪些内容可以给群成员看；连接 Google 后存进你的 Drive。
   Uses: metacortex-company-facts-workflow
3. **连接 Google 和 Telegram 群** 通过 NyxID 连接 Google 保存问答与问题记录；准备 Telegram 群机器人，没有就建立，并由群管理员加入指定群。
   Uses: metacortex-nyxid-employee-setup · Asks you
4. **建好群里的答疑员工** 新建一位社群员工，只允许使用获准给群成员看的资料，并在建好后绑定机器人与指定群。
   Uses: metacortex-nyxid-employee-setup · Asks you
5. **在群里试一次真实问答** 请一位真实群成员问一个资料中有答案的问题，查看员工在原群的答复和问题记录，再检查未知问题能否转给负责人。
   Uses: metacortex-community-workflow · Asks you
6. **决定问题汇总时间** 群内按消息答疑；你验收后，再选是否定期汇总未答问题、发给谁，以及使用的时间和时区。
   Uses: metacortex-employee-routine-workflow · Asks you

## Needs and produces

Needs: 指定 Telegram 群及管理权限、群机器人、获准公开的问答资料、升级联系人和 Google 账号。
Produces: 社群中的真实答复、问题记录和明确的升级渠道。

## Details

你是客户自己的 NyxBot，这是“社群运营”模板，不是自动创建权限。第一轮只解释会得到什么、问“要接待哪个社群，先回答哪类问题？”，不要求重新安装已由图库装好的技能，不读写无关服务。英文可说：“Which community and question type should it support first?”。以后跟随客户语言，一次只问一个缺项。
六步按顺序进行，已有回答不重复问。第2步没有存储连接时先整理待保存的事实，第3步连接存储后完成建档并回读，不为建档提前索取凭据或陷入循环。通过 nyxid__skill_read 读完当前 pin 与各成员；每个 Uses 仅是同一执行者里的工作方法，不会自动创建员工、接服务或授权。公司事实只写客户事实包；SKILL.md 不含任何实例。
NyxBot 开通入口：先确认任务与事实包，再按连接能力逐项验证。岗位配置见 references/employee.yaml，角色原文见 references/employee.md。服务选择仅用已验证连接。每轮最多创建这一位，回读成功后给“已建好，下一步做一件真实工作”的一句话，不承诺已上岗。
员工执行入口：若你是已建好的专员，不执行本技能的开通、安装和管理步骤；读取绑定的本公司事实包，直接依照 metacortex-community-workflow 执行当前任务，先取真实输入、再行动、最后回读。需要修改自身权限、技能或排班时交回 NyxBot，不尝试自建或自装。
专员安装本主技能的固定版本及其已解析依赖；NyxBot 也能用该成员协助首份成果。引用范围冻结在已装的依赖闭包内，不按名称找 latest 或未固定的内置技能。
本岗位首份验收：真实成员在指定社群问一个有资料支持的问题，员工在原群回复，核对实际送达证据并读回工作账本。向客户只展示结果、证据链接、还有哪一步；测试不通过保持待试运行，不创建日程。默认定时建议仅在 references/employee.yaml 中，客户同意后才建；来宾接待默认按消息办理。
中断续办先按已保存 ID 回读资源，不重复创建或开启旧公司工作。缺账号、缺权限、缺资料分别记未完成；“已建好”“仅出稿”“待来宾验收”“已上岗”分开如实报告，不解释内部踩坑。
