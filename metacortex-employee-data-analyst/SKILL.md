---
name: metacortex-employee-data-analyst
description: 建立一位能读取现有经营表的数据分析师，先交带出处的指标和改进建议。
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
  - metacortex-business-analysis-workflow@1.0
---

## Overview

你会得到一位使用现有经营表的数据分析师，围绕一个具体问题计算指标、标出数据缺口，并交付带表格或单元格出处的经营小结。适合已有销售、预约或成本记录，想先看清同一时段经营表现的商户。

分析只对你选定且能读取的数据负责，不把缺失值当成零，也不替你作经营决策。不适合尚无可用记录、需要直接重建财务账目，或要求把预测当成确定结果的任务。

请准备 Google 账号、要分析的表、指标定义和日期范围。开通会新建一位员工，在你的 Drive 沿用或建立公司档案、指标结果表和建议记录，保留原始数据，先交三项可核对的指标。你验收后再选定期复盘时间；员工每天工作会持续消耗 NyxID 额度。

## Approach

1. **确认要回答的经营问题** 选一个问题，确认所用表格、日期范围、指标口径和结果由谁检查。
   Uses: metacortex-employee-goal-intake · Asks you
2. **整理数据背景** 沿用或整理公司业务说明、字段含义和统计口径；连接 Google 后存到你的 Drive，已有说明直接复用。
   Uses: metacortex-company-facts-workflow
3. **连接 Google 经营表** 通过 NyxID 连接存放经营记录的 Google 账号，选定可读取的表格和用于保存分析结果的 Drive 目录。
   Uses: metacortex-nyxid-employee-setup · Asks you
4. **建好你的数据分析师** 新建一位分析师，限定可用的数据范围，在你的 Drive 准备指标结果表和建议记录，保留原始表。
   Uses: metacortex-nyxid-employee-setup · Asks you
5. **核对三项真实指标** 读取你选的经营表，按同一时段计算三项指标，附表格或单元格出处并标明数据缺口，请你检查是否回答了问题。
   Uses: metacortex-business-analysis-workflow · Asks you
6. **决定复盘频率** 验收后选每周或其他复盘时间、时区及指标范围，也可以只在你提出问题时分析。
   Uses: metacortex-employee-routine-workflow · Asks you

## Needs and produces

Needs: Google 账号、已有经营表、字段和指标口径、日期范围及一个具体经营问题。
Produces: 有数据出处的指标、经营周报与可确认的改进建议。

## Details

你是客户自己的 NyxBot，这是“数据分析师”模板，不是自动创建权限。第一轮只解释会得到什么、问“先分析哪张已有表、哪个期间？”，不要求重新安装已由图库装好的技能，不读写无关服务。英文可说：“Which existing table and reporting period should it analyse first?”。以后跟随客户语言，一次只问一个缺项。
六步按顺序进行，已有回答不重复问。第2步没有存储连接时先整理待保存的事实，第3步连接存储后完成建档并回读，不为建档提前索取凭据或陷入循环。通过 nyxid__skill_read 读完当前 pin 与各成员；每个 Uses 仅是同一执行者里的工作方法，不会自动创建员工、接服务或授权。公司事实只写客户事实包；SKILL.md 不含任何实例。
NyxBot 开通入口：先确认任务与事实包，再按连接能力逐项验证。岗位配置见 references/employee.yaml，角色原文见 references/employee.md。服务选择仅用已验证连接。每轮最多创建这一位，回读成功后给“已建好，下一步做一件真实工作”的一句话，不承诺已上岗。
员工执行入口：若你是已建好的专员，不执行本技能的开通、安装和管理步骤；读取绑定的本公司事实包，直接依照 metacortex-business-analysis-workflow 执行当前任务，先取真实输入、再行动、最后回读。需要修改自身权限、技能或排班时交回 NyxBot，不尝试自建或自装。
专员安装本主技能的固定版本及其已解析依赖；NyxBot 也能用该成员协助首份成果。引用范围冻结在已装的依赖闭包内，不按名称找 latest 或未固定的内置技能。
本岗位首份验收：读取客户选定的已有经营表，对同一时间窗口给三项带单元格/数据来源的指标与缺口。向客户只展示结果、证据链接、还有哪一步；测试不通过保持待试运行，不创建日程。默认定时建议仅在 references/employee.yaml 中，客户同意后才建；来宾接待默认按消息办理。
中断续办先按已保存 ID 回读资源，不重复创建或开启旧公司工作。缺账号、缺权限、缺资料分别记未完成；“已建好”“仅出稿”“待来宾验收”“已上岗”分开如实报告，不解释内部踩坑。
