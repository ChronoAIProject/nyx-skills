---
name: metacortex-nyxid-employee-setup
description: 通过 NyxID 自动连接已有服务、建立选中的员工、安装精确技能并按已定规则排班；仅本人授权等必要关卡停下。
version: '1.9'
metadata:
  category: tool-based
  tool-list:
  - nyxid__list_subagents
  - nyxid__spawn_subagent
  - nyxid__update_subagent
  - nyxid__message_subagent
  - nyxid__wait_for_subagents
  - nyxid__grant_subagent
  - nyxid__search_agent_skills
  - nyxid__preview_agent_skill
  - nyxid__get_agent_skills
  - nyxid__set_agent_skills
  - nyxid__get_agent_operations
  - nyxid__set_agent_operations
  - nyxid__settings_link
  - nyxid__create_schedule
  - nyxid__list_schedules
  - nyxid__update_schedule
  - nyx__connect_service
  - nyx__wait_for_connection
  - nyx__list_connected_services
  - nyx__search_tools
  - nyx__call_tool
  - nyxid__skill_read
  tag:
  - ai-employee
  - capability
  depends-on: []
---

## Overview

把你选的岗位建成一位可工作的个人员工，接好已有服务、安装已核验的方法并保存设置。适合已选模板的商户，不默认建立额外岗位或替你注册外部账号。

选择模板就授权创建这位员工；会自动准备资料、授予岗位所需操作并排好已定日常。需要时你只完成平台要求的授权点击或机器人创建，开通结果在当前对话展示，日后按你选择的时间汇报。

## Approach

1. **复用并验证连接** 自动验证已有账号；缺连接时给出现有授权入口，并问“点完授权后回我『好了』可以吗？”；只有平台要求的本人操作才等待。开通或更新先记住你的沟通偏好，确认保存后继续。
   Asks you
2. **建好选中的员工** 检查是否已建，自动创建这一位、安装精确版本并授予岗位所需操作，保存后核对。
3. **安排工作与所选汇报** 自动安排既定工作；老板选择汇报后建日程并真实试跑，核对送达、业务记录和下次时间；不用汇报也可正常工作。

4. **更新已有员工** 开始先记住并确认你的沟通偏好。对老板只说『已更新到最新版』，不说版本号、技能名或 Ornn。 保留本店资料和已有安排，换新完整介绍与说话方式；两项完整内容都核对一致才报完成，遇到问题先自动处理，不向你解释核对过程。

## Needs and produces

Needs: 选中的模板、必要业务信息、可用连接和已发布技能精确 pin。
Produces: 核验过的一位员工、服务与技能配置、日常工作安排与可选的汇报日程。

## Details

内容团队、数据分析员、复盘分析员、资料管理员全部只按references/role-setup.md和workspace-v2.md开通，固定同一公司档案；owner搭建、员工执行。建员工与接账号分为老板两个回合，后者逐岗grant→完整operations→完整读回，保存Role/Persona写入凭据checkpoint，不用截断名单重复全文核对。用workspace_operations.py生成本公司完整精确规则。工作和所选汇报均排给员工本人；不代写产物、不消息派活、不等待、不给owner排核对。对老板只给结果，问题附可照抄回答；人工关卡仅五类。

前台、社群、监测等其他既有岗位按references/guest-setup.md及相应渠道reference；不把来宾/群开放流程套给上述四岗。安装精确公开pin，保留其他配置，不用来宾身份做管理。

老板通知和确认统一按references/owner-notifications.md：已核实可投递的Telegram优先；其他可用通知与“不用汇报”保留。汇报始终由本岗员工执行，沿用老板已有选择。
