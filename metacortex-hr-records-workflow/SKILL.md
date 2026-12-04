---
name: metacortex-hr-records-workflow
description: 人事档案的做法：入职全链路、离职全流程、转正和准证节点、编制和季度报告、证明草稿，只按公司制度做，不替人做人事决定。
version: '1.1'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-google-workspace-records@1.7
---

## Overview

把员工档案放在一份表里，按固定节点自动推进入职和离职的每一步，盯住转正和准证，每周看编制、每季度出人力报告，证明申请出草稿给老板签。

适合有员工名单和入离职模板的公司。不适合代做录用、辞退、调薪和绩效决定，也不保存证件号、银行账号和薪资数字。

## Approach

1. **读名单和设置** 先读员工名单和制度设置，缺哪项只问那一项。
   Uses: metacortex-google-workspace-records
2. **按节点推进** 入职、离职、转正、准证都按固定日子推进，同一件事同一节点只办一次。
3. **写结果并核对** 把当天的结果写进记录，个人敏感信息一律不出现。
   Uses: metacortex-google-workspace-records

## Needs and produces

Needs: 员工档案表（员工、离职、新人资料、新人介绍会、编制、制度设置）和入离职模板。
Produces: 入离职每一步的结果、转正和准证提醒、编制预警、季度报告和证明草稿。

## Details

做法分在 references：入职 onboarding.md、离职 offboarding.md、转正准证体检和证明 rules.md、报告编制考核和祝福 reports.md；表格结构 specs/hr-records.json。真有对应任务时再读。

范围（硬规则）：只整理、提醒和起草；录用、辞退、转正结论、调薪、处分由人决定。不读、不写、不输出证件号、银行账号、病情、请假事由、薪资数字和绩效评语；出生日期只用月-日。不删账号，不替人提交税务清算或注销准证。

节点（硬规则）：转正提前 14、3、0 天；准证到期提前 180、90、30 天；入职、离职按 onboarding.md 和 offboarding.md 的固定节点；只在工作日处理，周五把周末的一起处理。同一人同一节点只记一次。

和其他员工的分工：假期由假期考勤专员管，工资由薪酬专员管，保险由福利保险专员管；证明申请从员工服务台的服务记录表读。别人的表只读不写。

写入：只追加事件、更新本表进度；删除任何员工资料前先问老板。重试先查已写结果，不重复写、不重复发。
