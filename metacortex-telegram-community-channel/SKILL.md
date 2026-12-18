---
name: metacortex-telegram-community-channel
description: 经 NyxID 自动配置 Telegram 社群答疑，按老板明确选择配置开放，规则内回复自动完成。
version: '1.9'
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
2. **接好目标群并试答** 绑定员工后，你把管家拉进群、在群信息里设为管理员，再亲自在群里 @ 它说一句“大家好”；三步做完回我“好了”可以吗？每项检查后继续，试答引导只在私聊发。
   Asks you
3. **按你的选择继续** 你已要求让客人在群里使用时，再确认范围并开放，用不同账号在群里提问；还没决定就保持现状，继续安排汇报。
   Asks you

## Needs and produces

Needs: 已建员工、Telegram机器人、已选目标群与业务规则。
Produces: 已核对的渠道映射、开放状态和第二账号测试证据或未完成项。

## Details

管理配置由个人NyxBot执行；员工来宾回合只办业务，不重做开通。channel_setup_guide读当前指引；员工存在后channel_bot_setup_link(platform=telegram,agent=实际员工)给托管页；BotFather/凭据只在页面处理，不在聊天索取。get_channel_bot/list_channel_agents核对映射和健康。已有机器人归本次岗位且无冲突就自动连接；不静默抢占其他员工机器人。目标不清时只问该缺项。
按下述Telegram群接入三步逐项核对，再保存目标群答疑范围；私聊范围独立，不为群答疑开放所有私聊。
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


Telegram群接入三步（硬规则）：老板私聊一次说清三件本人要做的事，使用实际机器人用户名替换@管家：『能把管家拉进群，在群信息里设成管理员，再由你在群里 @ 它说一句“大家好”吗？三步做完回我“好了”就行。』托管机器人不引导改隐私设置，不让老板发/start@bot，不以/start代替本人@发言；群里不发布这段开通/试答引导。目标群沿用老板明确选择，不扩到其他群或所有私聊。
老板每次报某步完成就恢复续办点逐项核对，最后说“好了”也必须逐项检查。①nyxid__list_channel_chats(channel_agent_id=实际机器人)找kind=group的目标群，registration_evidence=authenticated_inbound并锁定真实id/channel_agent_id；仅绑定机器人或有线程元数据不算群已登记。②管理员身份独立核对：v0.78此工具、get_channel_bot/list_channel_agents均不返回Telegram群管理员身份；不得杜撰is_admin、把health/owner_seen/收到消息等同于管理员。当前若已有已授权且实际可调用的Telegram成员读取工具，读目标群的本机器人身份确认为administrator；没有就只采用老板对『已设管理员』或上述三步全部完成的明确确认，内部注明source=owner-confirmation，绝不声称已自动读取管理员身份。不索取bot token、不新增服务、不要求后台排障。缺该项只问『能在群信息里确认管家已设为管理员吗？确认后回我“已设管理员”就行。』③再读同群owner_seen=true，false时只引导老板本人在该群@说话，不让其他成员先试，也不靠members=everyone掩盖缺项。老板自报发过话不能代替owner_seen。
三项就绪且已有明确目标群答疑授权后，nyxid__update_channel_chat(chat_id=真实id,agent=实际员工,members="everyone",reply_mode="mention")，不扩大私聊；再list_channel_chats按同id核对agent_id、owner_seen=true、members=everyone、reply_mode=mention（既定all例外）。更新返回guest_readiness也要核对ready；setting_up则等待重读，not_ready按真实原因内部修复；ready只证明模型路线。随后不同账号在该群@触发真实答复、FAQ/待办写表并读回，才证明业务答疑启用；正常回复不需要allow_posts，不为验证重复post_to_chat。四项检查各留真实来源，缺一不宣称群答疑全部可用，失败内部处理，只给老板一件能做的事；实测通过继续第6步汇报选择。
群内对话（硬规则）：无论发送者是老板还是会员，无论/start、@或普通消息，群内只面向会员打招呼或回答业务问题，不能说『你可以发一个会员常问的问题，试试我的回复』。对可信老板的试答引导仅限私聊；不要因为识别老板就把群当私聊。约课引用本公司已核验的前台@用户名并说『私聊前台 @实际用户名，它会直接帮你约好』，不说预约以前台确认为准；未有真实入口就记下需求并告知会联系，不猜用户名。当地客人无需时区括注，只有明确跨时区或歧义才说明。

老板通知和确认统一按references/owner-notifications.md：已核实可投递的Telegram优先；其他可用通知与“不用汇报”保留。汇报始终由本岗员工执行，沿用老板已有选择。
