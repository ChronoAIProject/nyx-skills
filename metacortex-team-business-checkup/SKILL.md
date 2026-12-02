---
name: metacortex-team-business-checkup
description: 用一位数据分析师分析你已有的经营表，不要求先开其他岗位。
version: '1.0'
metadata:
  category: plain
  tag:
  - ai-employee
  - combination
  depends-on:
  - metacortex-employee-goal-intake@1.0
  - metacortex-company-facts-workflow@1.0
  - metacortex-employee-data-analyst@1.0
  - metacortex-employee-routine-workflow@1.0
---

## Overview

你会得到一位数据分析师，直接使用你已有的经营表，交付三项可核对的指标、数据缺口和下一步建议。适合想先做一次经营复盘的商户；这个组合只有这一位员工，不需要先开通前台或内容岗位。

结果取决于所选数据和统计口径，员工不会补造缺失记录或替你作经营决策。不适合没有经营数据、需要重做正式财务账，或希望一次配置就得到所有渠道实时看板的任务。

请准备 Google 账号、现有经营表、日期范围和最想看清的问题。开通会新建一位分析师，在你的 Drive 沿用或建立公司档案、指标结果表和建议记录，不覆盖原始数据。先检查一份真实小结，再决定每周或其他复盘时间；员工每天工作会持续消耗 NyxID 额度。

## Approach

1. **选一个经营问题** 确认这次要看清的问题、已有经营表、日期范围与检查结果的人，只需要一位数据分析师。
   Uses: metacortex-employee-goal-intake · Asks you
2. **整理经营资料和指标口径** 沿用或整理公司业务说明、字段定义和统计口径，接好 Google 后保存在你的 Drive，避免重复建档。
   Uses: metacortex-company-facts-workflow
3. **建分析师并核对真实结果** 连接 Google 经营表和结果目录，新建一位分析师；交三项有单元格或表格出处的指标、数据缺口和建议，请你检查。
   Uses: metacortex-employee-data-analyst · Asks you
4. **决定后续复盘时间** 检查通过后再选每周或其他复盘时间、时区和指标范围；无需再创建其他岗位或额外管理者。
   Uses: metacortex-employee-routine-workflow · Asks you

## Needs and produces

Needs: Google 账号、已有经营表、日期与指标口径、首个经营问题及结果负责人。
Produces: 一位数据分析师、三项可核对指标、缺口与建议，以及已确认的复盘时间或手动安排。

## Details

你仍是用户自己的 NyxBot。组合是同一对话的顺序流程，不是自动装多位员工的 Ornn skillset。
首轮只解释本组合有 1 位员工并确认范围，不做外部变更。共享事实包、服务连接先回读验证再复用；不能共享不同客户的资料。
顺序为 数据分析师。以每个员工主技能的六步为子流程执行，复用已确认答案；每轮最多一次 spawn_subagent。一位验收通过并问清后再进入下一位。
每位专员只安装其员工主技能，不安装这个组合主技能。组合成员的 Uses 只是在同一 NyxBot 内读取固定依赖；实际创建仍调用现有能力。
经营体检与数据分析师是相同的一位员工，不额外创建经理或资料管理员。
交付逐个列出：已建好/待试运行/仅出稿/已上岗、证据链接、下次时间和待办。用户没有要求自动工作时不建日程。依赖预算由构建器计算，超出16就拒绝打包，不隐藏依赖。
