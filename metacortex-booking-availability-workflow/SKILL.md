---
name: metacortex-booking-availability-workflow
description: 重复预约入口已停用；预约由当前接待流程统一执行。
version: '1.9'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-reception-workflow@1.12
---

## Overview

此旧入口已停止执行，继续使用当前公开岗位。

此入口保留旧链接，实际工作由当前公开岗位完成。不会另建第二套资料或合并员工职责。

## Approach

1. **确认现有安排** 保留本公司的现有事实与成果。
2. **转到当前入口** 使用已公开的对应入口继续。
   Uses: metacortex-reception-workflow
3. **交付实际结果** 只有读回确认的成果才报告完成。

## Needs and produces

Needs: 本公司目标和已有工作区。
Produces: 当前入口及可接续记录。

## Details

本入口已停用，不spawn、不grant、不建表、不排班、不派活。owner解析并转到metacortex-reception-workflow的精确公开版本；当前入口已经安装则直接按它继续，不重复安装。
