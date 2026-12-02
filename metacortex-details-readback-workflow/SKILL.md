---
name: metacortex-details-readback-workflow
description: 在承诺或登记前，用短句回读来宾提供的关键细节，避免姓名、时间和数量录错。
version: '1.0'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on: []
---

## Overview

把姓名、日期、人数等关键细节说回给对方确认，再完成登记。

只回读当前办理事项，不在公开场所展示他人的信息。

## Approach

1. **整理信息** 找出当前事项的关键字段。
2. **请对方确认** 用一条短句回读，只追问缺失的一项。
   Asks you
3. **交付确认值** 把确认后的字段交给当前业务流程，不自行补猜。

## Needs and produces

Needs: 当前来宾提供的资料和该事项必需字段。
Produces: 经本人确认的字段与仍缺少的信息。

## Details

不指定任何服务。日期必须包含时区或已确认的当地时间；人数和数量不从含糊话推断。姓名、联系方式只用于当前事项，不把完整个人资料发到公共频道。
对方更正后以最后确认值为准。确认只是字段确认，不代替付款、外发、访问权限或管理操作的批准。
