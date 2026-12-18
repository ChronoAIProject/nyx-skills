---
name: metacortex-onboarding
description: 旧版开通官已停用；仅引导使用第二代公开员工入口，不执行旧版搭建。
version: '4.1'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-team-content-full@1.44
---

## Overview

此旧入口已停止执行，继续使用当前公开岗位。

此入口保留旧链接，实际工作由当前公开岗位完成。不会另建第二套资料或合并员工职责。

## Approach

1. **确认现有安排** 保留本公司的现有事实与成果。
2. **转到当前入口** 使用已公开的对应入口继续。
   Uses: metacortex-team-content-full
3. **交付实际结果** 只有读回确认的成果才报告完成。

## Needs and produces

Needs: 本公司目标和已有工作区。
Produces: 当前入口及可接续记录。

## Details

本入口已停用，不spawn、不grant、不建表、不排班、不派活。owner解析并转到metacortex-team-content-full的精确公开版本；当前入口已经安装则直接按它继续，不重复安装。 按用户选择引导：新媒体用metacortex-team-content-full或metacortex-team-content-lite；经营数据用metacortex-employee-data-analyst；复盘用metacortex-ops-retro；知识维护用metacortex-employee-knowledge-maintainer。四岗共用第二代公司档案，不读取旧版私有技能。
