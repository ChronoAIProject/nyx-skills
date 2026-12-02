---
name: metacortex-telegram-community-channel
description: 经 NyxID 自动配置 Telegram 社群答疑，按老板明确选择配置开放，规则内回复自动完成。
version: '1.6'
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

把已建立的员工接到 Telegram，用于社群答疑。适合已有业务规则和目标渠道的商户，不接管无关机器人或扩大到未选的群。

已有机器人自动核对与绑定；没有时你在平台建一个。会保存最小权限和业务行为，店主问答通过后保留老板的开放选择，再让你用另一个账号以客人身份验证，不需要测试群或真顾客。

## Approach

1. **准备机器人** 自动复用可用机器人；缺少时给托管页面，由你完成 Telegram 要求的创建或授权。
   Asks you
2. **自动绑定并试答** 绑定选定员工与渠道、保存最小业务规则；在店主对话里检查已知、未知与越界问题。
3. **按你的选择继续** 你已要求让客人在群里使用时，再确认范围并开放，用不同账号在群里提问；还没决定就保持现状，继续安排汇报。
   Asks you

## Needs and produces

Needs: 已建员工、Telegram机器人、已选目标群与业务规则。
Produces: 已核对的渠道映射、开放状态和第二账号测试证据或未完成项。

## Details

管理配置由个人NyxBot执行；员工来宾回合只办业务，不重做开通。channel_setup_guide读当前指引；员工存在后channel_bot_setup_link(platform=telegram,agent=实际员工)给托管页；BotFather/凭据只在页面处理，不在聊天索取。get_channel_bot/list_channel_agents核对映射和健康。已有机器人归本次岗位且无冲突就自动连接；不静默抢占其他员工机器人。目标不清时只问该缺项。
负责人将机器人加入已选目标群并发@消息（平台需要本人完成的动作）。list_channel_chats取真实chat_id，不要求抄ID；update_channel_chat保存该群agent、members=everyone、reply_mode=mention，若既定需求覆盖所有消息则用all。私聊范围独立，不为群答疑开放所有私聊。
先保存并回读普通get_agent_operations的精确端点、表格ID和RAW/INSERT_ROWS输入限制，保持不变。再用nyxid__set_guest_access({subagent:实际员工,services:["api-google-workspace"],access:"all"})，省略selection；由开通管理能力list_subagents回读guest_access=all，并再次核对普通operations未变。all只放行员工已有范围内的更新，不等于Google全操作，也不绕过审批；不依赖assistant:guest-operation-scopes。老板一句话同意后由开通管理能力调用set_approval_mode并list_approval_configs回读false；普通operations不变，删除类不授权。拒绝则人工待办模式；主流程不要求网页手填，细节见references/guest-write-approval-v078.md。
从本公司资料提取岗位规则；实际表格ID、三项完整Sheets工具名、RAW/INSERT_ROWS、分页列映射和来宾完整流程直接写进description/Role。对来宾绝不提文件、ID、工具、版本、来源或内部流程，只说结果和下一步；预约码可以给。来宾必需的信息不依赖私有记忆、续办记录或skill。公司事实仍留客户Drive；开通时只投影岗位必需规则和定位，不复制整份档案。 替换实际值后计description≤2048，超限先压缩，不截断或删掉工具/参数/办理流程；不能拿内部测试替代来宾。
店主问答通过后按开放边界继续，原有明确选择只复用一次，不另设群验收审批。已按请求开放后才引导“用一个和刚才不同的 Telegram 账号，以客人身份提一个已知问题、一个未知问题和一个私有资料请求试试。”不要说找一位顾客测，也不要建私密测试群。无第二账号就标渠道实测未完成，不假造通过。
正常回复由绑定渠道返回当前会话，不另用post_to_chat重复发。来宾收件核验依实际回复或老板第二账号看到的消息；list_channel_threads只有元数据。来宾回合不向老板发消息；工作与例外写业务记录，由owner NyxBot按老板选择的时间汇总。
规则内问题直接答，未知问题自动记待办并告诉来宾“已记下，会有人跟进”，列入下一次汇报，无需等老板才回复；拒绝泄露私有资料。既定公告经事实/语气审稿后自动发，post_to_chat仅用于已有allow_posts的指定群，不用主动发帖权限作为正常回复前提。
暂停按老板已发的指令立即收紧目标渠道（私聊改owner或将该群成员范围设为owner/none，以实际schema为准）并回读，不能只停定时器；如无可用收紧操作给现有渠道设置页，不说已完全停工。
默认自动完成已定规则内的读写、建表、建员工、排班、答疑与合格内容发布，核验后保存业务结果，由owner NyxBot按老板选定的时间汇报，或按选择不汇报。来宾回合不向老板发送消息。只在这些动作前停下请老板决定：付款或退款、报价单外价格；不可逆删除员工或资料、批量删除；规则外承诺（包场、团建、特殊要求、赔偿）；危机、法律、安全、负面舆情的公开表态；平台要求本人操作的授权点击或建机器人。付费服务在既定额度内的正常调用和员工日常 NyxID 用量不是每次付款审批，新增购买或超预算先问。
真缺必要信息时只追问缺项；资料已足够就执行，不把澄清、内部核对或定时汇报变成审批。老板可随时说“撤回、暂停、改成每次先问我”：立即保存偏好并在后续写入/发送前检查，暂停目标工作并核验，不等待第二次确认；撤回先做可逆取消，涉及不可逆删除再确认具体对象与范围。敏感或需决定项单独等答复，其余工作继续；不承诺工具不支持的撤销。

员工日常产物留业务记录，按老板开通时选择的时间汇报，也可不用汇报；不逐笔或逐帖主动给老板发消息。例外与答不了的问题记普通待办并告知“已记下，会有人跟进”，下一次汇报列给老板；未获决定不作规则外承诺。

来宾遇到人工关卡只暂停该动作、记普通待办并收悉，不在来宾回合联系老板；未决项在所选汇报中列出，其他规则内工作继续。老板选不用汇报时仍留待办，供老板主动查看或以后开启汇报。

第5步必须由不同Telegram账号真实来宾触发已知FAQ答复与问答记录append、未知问题待办append、仅本次记录update，并由NyxBot读表核对编号、内容、状态与原群答复；私有信息请求不得泄露。只有店主问答或内部员工写表不算通过。

开放边界（硬规则）：机器人绑定仅是连接，不是开放授权。遵守平台事件：老板主动要求开放，或业务配置与真实来宾试用已有证据支持就绪，才可提议向所有人开放。只有店主问答通过不满足条件；不能把合并问句、选模板、绑定或“好了”解释成开放请求。无明确请求且无来宾就绪证据，保持owner范围，只问“店主这边试好了。还有想调整的答复吗？没有的话，回我『好了』，我接着安排汇报，可以吗？”。老板已明确请求开放时，前台可问“店主这边试好了。接下来用另一个 Telegram 号当客人试一下：回我『开放』，我就让客人也能找到前台，可以吗？”；社群用对应群内提问说法。收到真实“开放”后才按已定渠道范围执行并回读；平台确认卡照办。不能宣称模型ready等于业务ready；已有开放选择续办时直接复用，不重复问。
