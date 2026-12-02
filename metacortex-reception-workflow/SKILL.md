---
name: metacortex-reception-workflow
description: 按已确认的接待规则登记预约请求，验证负责人确认、来宾回复和取消。
version: '1.0'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-google-workspace-records@1.0
  - metacortex-telegram-reception-channel@1.0
  - metacortex-booking-availability-workflow@1.0
  - metacortex-details-readback-workflow@1.0
---

## Overview

按已确认的接待规则登记预约请求，验证负责人确认、来宾回复和取消。

使用本次客户批准的资料与规则，交一份能回读核对的实际成果。

## Approach

1. **回读需求** 确认来宾要办理的时间、人数与资料。
   Uses: metacortex-details-readback-workflow · Asks you
2. **处理预约** 按容量与身份规则登记、确认或取消。
   Uses: metacortex-booking-availability-workflow
3. **保存结果** 回读当前有效记录。
   Uses: metacortex-google-workspace-records
4. **回复来宾** 在获准接待渠道告知可核对的结果。
   Uses: metacortex-telegram-reception-channel

## Needs and produces

Needs: 已确认的岗位任务、客户事实包与获准资料。
Produces: 预约记录、确认与取消结果，以及可联系的前台。

## Details

任务在已有接待规则与预约记录内完成，不假装提供电话能力。先完整读取公司事实包及已声明的预约、字段回读成员；在本次根技能的已固定依赖范围内读取，不靠同名内置技能回退。
每笔先收时间、人数、称呼与当前账号，用字段回读流程请来宾确认，再按预约流程查最新容量并登记请求。首版普通表格没有原子库存锁，登记请求不等于座位已确认；负责人核验批准后更新并回读才通知确认。取消追加同编号事件，读回有效预约是否释放；不直接删历史行。
存取走记录能力；来宾入口走渠道能力。来宾必要规则投影由开通时从事实包生成并核验，不能假设来宾读得到技能或完整档案。负责人更改规则后同步投影并重新用第二个账号测试。
验收：真实第二账号请求 → 登记可回读 → 负责人确认 → 来宾收到确认 → 同账号取消 → 状态释放；重复请求和同时请求不得被报告成独立确认座位。没有完成链路只报“待试运行”。
