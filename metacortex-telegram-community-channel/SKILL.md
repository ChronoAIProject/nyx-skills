---
name: metacortex-telegram-community-channel
description: 通过 NyxID 现有托管页把社群员工接到指定 Telegram 群，核对范围并验证真实成员答复。
version: '1.0'
metadata:
  category: tool-based
  tool-list:
  - nyxid__channel_setup_guide
  - nyxid__channel_bot_setup_link
  - nyxid__connect_channel_bot
  - nyxid__link_channel_bot
  - nyxid__get_channel_bot
  - nyxid__list_channel_agents
  - nyxid__list_channel_chats
  - nyxid__list_channel_threads
  - nyxid__update_channel_chat
  - nyxid__get_agent_operations
  - nyxid__set_guest_access
  - nyxid__post_to_chat
  - nyxid__settings_link
  tag:
  - ai-employee
  - capability
  depends-on: []
---

## Overview

让社群员工在你指定的 Telegram 群里答疑，并用真实成员的问题验证结果。

机器人凭据在托管页面填写；群成员范围和主动发消息都由你确认。

## Approach

1. **接好机器人** 通过现有托管页建立或连接机器人，再由你加入目标群。
   Asks you
2. **核对群范围** 从实际消息识别群，核对员工、可提问成员和回复方式。
   Asks you
3. **验证真实答复** 由第二个账号提问，核对群中可见回复、送达证据和问题记录。
   Asks you

## Needs and produces

Needs: Telegram 机器人、已创建员工、目标群和负责人确认的成员范围。
Produces: 已核对的群与员工映射、真实成员答复和送达证据，或未完成项。

## Details

仅配置 Telegram 群这个渠道。管理动作由个人 NyxBot 执行；员工处理群内消息时只回复当前任务，不重做开通。先读取 channel_setup_guide 的当前 Telegram 指引，再 channel_bot_setup_link(platform=telegram, agent=实际员工) 返回托管页。页面支持时优先在 Telegram 创建；需要凭据时只填页面。已有机器人经 connect_channel_bot 验证所有权；改接用 link_channel_bot，必须由负责人确认。一个机器人默认路由一位员工，组合中不得把前台机器人静默改接给社群；默认另接一个，或仅在现有群级路由可用且获准时设置指定群的员工。
负责人把机器人加入目标群并发一条 @机器人 消息。list_channel_agents 核对员工，list_channel_chats 取得平台记录的 chat_id、kind 和当前设置；不要求用户抄聊天 ID，也不猜 ID。尚未出现目标群时等真实消息，不虚构已接通。
负责人确认后 update_channel_chat(chat_id=真实ID, agent=员工, members=everyone, reply_mode=mention)；all 仅在明确需要全部消息时设置。群配置与私聊范围独立；不为群答疑开放所有私聊。guest_readiness=ready 只说明模型路由，不代表公司资料和真实业务已验收。
资料与记录服务只按岗位最小范围 grant。set_guest_access 的 use 不允许编辑或删除已有对象；选具体操作时从 get_agent_operations(guests=true) 读完分页取得 revision/endpoint_id，不能传调用工具的 operation_id。现有 guest-operation-scopes 不可用时标待验收，不请求新平台权限或放宽成 all。审批仍按客户现有规则，来宾不能代负责人批准。
从事实包生成最小规则投影：可公开的FAQ、未知问题登记与升级、私有资料禁答、负责人身份与原群回复规则；经负责人核验写Role并标事实包版本。来宾不以读技能或完整事实包为前提。投影超出description 2048字符时缩小答疑范围，不省掉边界；事实变化后同步、回读、重验。
当前来宾消息的最终回复由已绑定渠道送回原群/话题；不要再用post_to_chat重复发一次。主动公告仅在负责人明确要求且该群allow_posts获准后用post_to_chat，不能把主动发帖权限当作正常回复的前置要求。
验收需真实第二账号问已知、未知及私有资料三个问题。记录实际送达回执，或由负责人在第二账号确认群内真实消息，再回读问题记录；未确认送达记待验收。list_channel_threads仅有元数据与会话链接，不把它说成正文读取API，不伪造Telegram链接或原文回读。
