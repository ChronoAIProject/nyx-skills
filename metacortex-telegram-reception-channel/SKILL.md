---
name: metacortex-telegram-reception-channel
description: 经 NyxID 现有 Telegram 机器人托管页配置接待渠道，核对员工映射与来宾访问。
version: '1.0'
metadata:
  category: tool-based
  tool-list:
  - nyxid__channel_setup_guide
  - nyxid__get_agent_operations
  - nyxid__channel_bot_setup_link
  - nyxid__connect_channel_bot
  - nyxid__link_channel_bot
  - nyxid__get_channel_bot
  - nyxid__list_channel_agents
  - nyxid__update_channel_access
  - nyxid__set_guest_access
  - nyxid__settings_link
  tag:
  - ai-employee
  - capability
  depends-on: []
---

## Overview

让来宾在 Telegram 找到你的前台，并用真实消息验证接待结果。

需要你在托管页面填机器人凭据、确认来宾范围；不在聊天里收令牌。

## Approach

1. **打开设置** 提供当前机器人设置链接，按页面操作。
   Asks you
2. **核对接待范围** 确认机器人接到这位员工，来宾只得到接待所需能力。
   Asks you
3. **验证消息** 请第二个账号办理一笔预约请求并核对记录。
   Asks you

## Needs and produces

Needs: Telegram 机器人、已创建员工、负责人确认的来宾范围。
Produces: 已核对的渠道映射和真实来宾验收证据。

## Details

只配置 Telegram 私聊接待这一渠道。管理动作由个人 NyxBot 执行；专员在当前来宾回合只依已确认投影办理，不重新配置渠道。先用 channel_setup_guide 读取当前 Telegram 设置指引，再经 NyxID 的 channel_bot_setup_link(platform=telegram, agent=实际员工) 返回托管页面。页面要求时让用户找 @BotFather /newbot，把凭据贴回页面，不贴聊天。
get_channel_bot / list_channel_agents 核对 bot -> 员工、健康与消息记录。connect_channel_bot 绑定已有 bot，link_channel_bot 改接前先征得负责人同意。不能替换别人的机器人。
负责人同意后 update_channel_access 的 private_chats=everyone、set_guest_access 按当前 schema 开岗位所需的 use 范围；回读真实权限。服务的来宾操作需另行按现有白名单开放，技能依赖不授予服务。guest-only selection 从 get_agent_operations(guests=true) 取完整分页的 revision 与 endpoint_id；现有 assistant:guest-operation-scopes 不可用时如实记为待验收，不索取新平台权限或用 all 放宽。
来宾能否读取技能/事实包以实际运行模式为准，不能依赖他们能读：从事实包制作最小对客规则投影写入员工 Role（活动、时区、字段回读、请求编号与去重、负责人确认、取消追加事件、禁答项和负责人身份规则），不复制公司完整档案。description 不足容纳投影时停下缩小接待范围，不静默删规则。业务事实只维护在客户事实包，投影保存来源版本；修改事实后同步更新投影并回读、重验。
Google 来宾写入若被客户审批规则挡住，让负责人在 settings_link(area=approvals) 现有页面调整，仅对该岗位必须的追加操作做配置；不要求所有写操作自动放行，不用一个测试确认其他操作都安全。
正常回复由绑定渠道送回当前来宾会话，不另发一遍。送达以实际回执或负责人第二账号看到真实消息为据；没有正文读取工具时不伪造回读。第二个真实账号：发预约请求、负责人确认、回读表格、取消、回读释放。只在老板对话里回复正确不算来宾验收通过。未经确认的库存只记请求，不对外承诺座位。
