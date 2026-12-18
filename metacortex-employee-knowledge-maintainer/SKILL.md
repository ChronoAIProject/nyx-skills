---
name: metacortex-employee-knowledge-maintainer
description: 维护本公司Google知识页和FAQ，按来源核实变化并记录巡检；供内容与复盘读取。
version: '1.2'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-employee-goal-intake@1.9
  - metacortex-company-facts-workflow@1.9
  - metacortex-nyxid-employee-setup@1.9
  - metacortex-kb-maintenance-workflow@1.2
---

## Overview

你会得到一位资料管理员，按已确认的来源维护知识页和FAQ，留下可核对的巡检记录。已有事实自动整理，未知或冲突明确记录。

资料保存在你的Google工作区，已有资源直接沿用。员工每天工作会持续消耗 NyxID 额度；频率和汇报由你选，也可不用汇报。

## Approach

1. **核对资料范围** 读取同一公司档案与获准资料，确认实际变化。

2. **维护知识与FAQ** 只在已有白名单和规则内修订，经读回确认后标verified。

3. **记录巡检成果** 保存start/end与实际改动，内容与复盘可直接读取。

## Needs and produces

Needs: 本公司第二代档案、已授权Google资料和工作安排。
Produces: 有来源的知识页、FAQ及巡检记录。

## Details

owner先读本岗包references/workspace_operations.py及references/role-setup.md，只建或复用本公司一位资料管理员。运行只做知识维护；先读取同一第二代档案profile_doc_id的0/1/4/8节，然后按references/runtime.md从白名单原始资料核实变化、更新固定知识页和verified FAQ，写巡检start/end。内容团队与复盘通过cross-role-contract.md读取。只改已授权知识页/FAQ/索引与巡检表，不改公司档案、稿件、权限、日程或其他业务数据。

老板通知和确认统一按references/owner-notifications.md：已核实可投递的Telegram优先；其他可用通知与“不用汇报”保留。汇报始终由本岗员工执行，沿用老板已有选择。

本岗operations以本岗精确pin内references/workspace_operations.py为唯一生成器；同名文件从本岗包读取，不借其他岗位的规则。FAQ/索引/知识页及候选处理范围完整生成；来源与候选追加走knowledge_append，分别14/13列且RAW；巡检15列USER_ENTERED。写完按同一命名范围读回。FAQ_Sources保留来源修订历史，新版追加，当前FAQ只引用本次核实来源；候选处理在已授权固定行原位更新。
