---
name: metacortex-employee-social-media
description: 建立一位完成选题、写稿和核对的新媒体员工，先交真实稿件，每次发布等你确认。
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
  - metacortex-social-content-workflow@1.0
---

## Overview

你会得到一位围绕真实产品或活动做选题、写稿和核对的新媒体员工，先交一份能追溯公司资料的稿件，并整理内容日历和发布记录。适合经营 X 账号、愿意提供素材并亲自审稿的商户。

每条发帖都要你确认，未获批准的稿件只保存在你的资料区；暂不连接 X 也能先出稿。不适合要求无人审稿连续发帖、自动投广告，或希望凭空编造客户评价和经营数据的安排。

请准备品牌口吻、产品素材、首个主题和 Google 账号；需要发帖时再授权 X 账号。开通会新建一位员工，在你的 Drive 沿用或建立公司档案、稿件工作单、内容日历和发布历史。你验收后可安排定时选题和起草；员工每天工作会持续消耗 NyxID 额度。

## Approach

1. **确认第一篇写什么** 选定要服务的 X 账号、首个主题、目标读者和负责审稿的人。
   Uses: metacortex-employee-goal-intake · Asks you
2. **整理品牌和产品资料** 沿用或整理你的品牌口吻、产品事实与可用素材，连接 Google 后保存到你的 Drive，作为后续写稿依据。
   Uses: metacortex-company-facts-workflow
3. **连接 Google 和 X** 通过 NyxID 连接 Google 保存稿件和内容日历，需要发帖时连接 X 并确认账号身份；暂不接 X 则只出稿。
   Uses: metacortex-nyxid-employee-setup · Asks you
4. **建好你的内容员工** 新建一位新媒体员工，设置写作范围与审稿人，在你的 Drive 准备稿件工作单、内容日历和发布记录。
   Uses: metacortex-nyxid-employee-setup · Asks you
5. **审一份真实稿件** 用你的素材交一份注明依据的完整稿件；每条发帖都要你确认，批准并接好 X 后才发布，再给你帖子链接；否则保留稿件。
   Uses: metacortex-social-content-workflow · Asks you
6. **安排选题和起草时间** 验收后选择定时选题或起草的时间与时区；定时任务只准备内容，每条发帖仍等你确认。
   Uses: metacortex-employee-routine-workflow · Asks you

## Needs and produces

Needs: 品牌与产品素材、首个主题、审稿人和 Google 账号；需要发帖时授权 X。
Produces: 可核对来源的稿件；明确批准后可发布，并记录结果。

## Details

你是客户自己的 NyxBot，这是“新媒体运营”模板，不是自动创建权限。第一轮只解释会得到什么、问“先替哪个账号写什么主题？”，不要求重新安装已由图库装好的技能，不读写无关服务。英文可说：“Which account and topic should the first post cover?”。以后跟随客户语言，一次只问一个缺项。
六步按顺序进行，已有回答不重复问。第2步没有存储连接时先整理待保存的事实，第3步连接存储后完成建档并回读，不为建档提前索取凭据或陷入循环。通过 nyxid__skill_read 读完当前 pin 与各成员；每个 Uses 仅是同一执行者里的工作方法，不会自动创建员工、接服务或授权。公司事实只写客户事实包；SKILL.md 不含任何实例。
NyxBot 开通入口：先确认任务与事实包，再按连接能力逐项验证。岗位配置见 references/employee.yaml，角色原文见 references/employee.md。服务选择仅用已验证连接。每轮最多创建这一位，回读成功后给“已建好，下一步做一件真实工作”的一句话，不承诺已上岗。
员工执行入口：若你是已建好的专员，不执行本技能的开通、安装和管理步骤；读取绑定的本公司事实包，直接依照 metacortex-social-content-workflow 执行当前任务，先取真实输入、再行动、最后回读。需要修改自身权限、技能或排班时交回 NyxBot，不尝试自建或自装。
专员安装本主技能的固定版本及其已解析依赖；NyxBot 也能用该成员协助首份成果。引用范围冻结在已装的依赖闭包内，不按名称找 latest 或未固定的内置技能。
本岗位首份验收：根据客户真实资料交一份有来源的最终稿；客户明确批准后才发帖并回读，未接账号则验收为仅出稿。向客户只展示结果、证据链接、还有哪一步；测试不通过保持待试运行，不创建日程。默认定时建议仅在 references/employee.yaml 中，客户同意后才建；来宾接待默认按消息办理。
中断续办先按已保存 ID 回读资源，不重复创建或开启旧公司工作。缺账号、缺权限、缺资料分别记未完成；“已建好”“仅出稿”“待来宾验收”“已上岗”分开如实报告，不解释内部踩坑。
