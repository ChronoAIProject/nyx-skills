---
name: metacortex-telegram-reception-channel
description: 经 NyxID 自动配置 Telegram 前台私聊接待，店主问答通过后一次选择开放，规则内回复自动完成。
version: '1.2'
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

把已建立的员工接到 Telegram，用于前台私聊接待。适合已有业务规则和目标渠道的商户，不接管无关机器人或扩大到未选的群。

已有机器人自动核对与绑定；没有时你在平台建一个。会保存最小权限和业务行为，店主问答通过后只问一次是否对客开放，再让你用另一个账号以客人身份验证，不需要测试群或真顾客。

## Approach

1. **准备机器人** 自动复用可用机器人；缺少时给托管页面，由你完成 Telegram 要求的创建或授权。
   Asks you
2. **自动绑定并试答** 绑定选定员工与渠道、保存最小业务规则；在店主对话里检查已知、未知与越界问题。
3. **选择开放并验证** 店主问答通过后问“要现在对客人开放吗？”，说开放就执行；用和刚才不同的 Telegram 账号以客人身份发一笔预约试试。
   Asks you

## Needs and produces

Needs: 已建员工、Telegram机器人、已选接待入口与业务规则。
Produces: 已核对的渠道映射、开放状态和第二账号测试证据或未完成项。

## Details

管理配置由个人NyxBot执行；员工来宾回合只办业务，不重做开通。channel_setup_guide读当前指引；员工存在后channel_bot_setup_link(platform=telegram,agent=实际员工)给托管页；BotFather/凭据只在页面处理，不在聊天索取。get_channel_bot/list_channel_agents核对映射和健康。已有机器人归本次岗位且无冲突就自动连接；不静默抢占其他员工机器人。目标不清时只问该缺项。
店主问答通过前保持private_chats=owner，不建私密测试群。问原句“要现在对客人开放吗？”，老板说开放后update_channel_access(private_chats=everyone)，回读guest_readiness并说明实际就绪情况；模型ready不等于业务测试通过。
先保存并回读普通get_agent_operations的精确端点、表格ID和RAW/INSERT_ROWS输入限制，保持不变。再用nyxid__set_guest_access({subagent:实际员工,services:["api-google-workspace"],access:"all"})，省略selection；由开通管理能力list_subagents回读guest_access=all，并再次核对普通operations未变。all只放行员工已有范围内的更新，不等于Google全操作，也不绕过审批；不依赖assistant:guest-operation-scopes。老板一句话同意后由开通管理能力调用set_approval_mode并list_approval_configs回读false；普通operations不变，删除类不授权。拒绝则人工待办模式；主流程不要求网页手填，细节见references/guest-write-approval-v078.md。
从本公司资料提取岗位规则；实际表格ID、三项完整Sheets工具名、RAW/INSERT_ROWS、分页列映射和来宾完整流程直接写进description/Role。对来宾绝不提文件、ID、工具、版本、来源或内部流程，只说结果和下一步；预约码可以给。来宾必需的信息不依赖私有记忆、续办记录或skill。公司事实仍留客户Drive；开通时只投影岗位必需规则和定位，不复制整份档案。 替换实际值后计description≤2048，超限先压缩，不截断或删掉工具/参数/办理流程；不能拿内部测试替代来宾。
店主问答通过后问“要现在对客人开放吗？”，开放选择一次即可，不另设群验收审批。然后说“用一个和刚才不同的 Telegram 账号，以客人身份发一笔预约试试。”不要说找一位顾客测，也不要建私密测试群。无第二账号就标渠道实测未完成，不假造通过。
正常回复由绑定渠道返回当前会话，不另用post_to_chat重复发。来宾收件核验依实际回复或老板第二账号看到的消息；list_channel_threads只有元数据。来宾回合不向老板发消息；工作与例外写业务记录，由owner NyxBot按老板选择的时间汇总。
预约不以平台身份核验为前提。称呼、场次、人数齐全且意思明确就办理；可选对话/聊天标识拿得到就记录，拿不到照样登记，不再要求账号证明、联系方式或额外“确认”。只在缺项或歧义时问来宾。取消或改约凭预约码加称呼，核对一致即可；不要求平台身份，不向不匹配请求泄露其他预约。
先 sheets_get_values 读取场次容量、有效预约和事件。相同称呼（去首尾空格）、同一场次已有有效预约时不重复写入，直接返回原预约码；疑似同名本人要加人数时按改约办理。预约码用商户短码、当地场次日期时间和唯一序号组成，如 SY-1205-1400-01；分配后查重，冲突换序号。相同办理意图用唯一请求键，响应丢失先查询，不盲目重写。
有空位就 sheets_append_values 登记有效预约，保存响应返回的精确 updatedRange、请求键和预约码；立刻 sheets_get_values 重读该场次全部有效人数。未超上限才向来宾说“已预约成功”，附预约码、时间、人数；保存业务事件，无需老板批准预约，不在来宾回合给老板发消息。
若写后超过上限，先按请求键、预约码和 updatedRange 重读定位，只用 sheets_update_values 把自己刚写行的全部业务单元格置为空字符串，撤掉该行占位，再重读确认释放并追加补偿事件；这是本次失败写入的可逆补偿，不是删除他人资料或批量清理，不另请老板批准。不删除/移位整行，不改其他人的预约。定位不唯一、补偿失败或结果不明时不报成功：自动重查并记录具体待处理项，留给下一次汇报，向来宾道歉并推荐其他场次。满员先推荐替代场次；仍要满员场次、包场、团建或规则外要求时记待办并说“已记下，会有人跟进”，下一次汇报请老板决定；普通预约不等老板。
取消用原预约码追加取消事件并更新有效状态，读回释放容量后告知来宾并保存取消事件。改约先读新场次，写入并校验新预约，成功才取消原预约；新场次失败只补偿本次新写，保留原预约。普通表格没有原子库存锁，写后校验与精准补偿不能宣称严格防并发超订；需要串行化时用现有单员工队列，同一场次不并行派单，持续核对冲突。
来宾回合直接 nyx__call_tool 调已授权且已解析 schema 的 sheets_get_values、sheets_append_values、sheets_update_values，不先反复 nyx__search_tools。完整tool_name与必需参数从开通时核验的Role取，不猜ID；用nyx__call_tool(tool_name=完整工具名,arguments_json=参数JSON字符串)，开通时解析一次并验证写入。映射过期只做一次针对性刷新，仍不可用由 NyxBot 修配置，不能把“没有 Telegram 身份”当作写入失败原因。
暂停按老板已发的指令立即收紧目标渠道（私聊改owner或将该群成员范围设为owner/none，以实际schema为准）并回读，不能只停定时器；如无可用收紧操作给现有渠道设置页，不说已完全停工。
默认自动完成已定规则内的读写、建表、建员工、排班、答疑与合格内容发布，核验后保存业务结果，由owner NyxBot按老板选定的时间汇报，或按选择不汇报。来宾回合不向老板发送消息。只在这些动作前停下请老板决定：付款或退款、报价单外价格；不可逆删除员工或资料、批量删除；规则外承诺（包场、团建、特殊要求、赔偿）；危机、法律、安全、负面舆情的公开表态；平台要求本人操作的授权点击或建机器人。付费服务在既定额度内的正常调用和员工日常 NyxID 用量不是每次付款审批，新增购买或超预算先问。
真缺必要信息时只追问缺项；资料已足够就执行，不把澄清、内部核对或定时汇报变成审批。老板可随时说“撤回、暂停、改成每次先问我”：立即保存偏好并在后续写入/发送前检查，暂停目标工作并核验，不等待第二次确认；撤回先做可逆取消，涉及不可逆删除再确认具体对象与范围。敏感或需决定项单独等答复，其余工作继续；不承诺工具不支持的撤销。

员工日常产物留业务记录，按老板开通时选择的时间汇报，也可不用汇报；不逐笔或逐帖主动给老板发消息。例外与答不了的问题记普通待办并告知“已记下，会有人跟进”，下一次汇报列给老板；未获决定不作规则外承诺。

来宾遇到人工关卡只暂停该动作、记普通待办并收悉，不在来宾回合联系老板；未决项在所选汇报中列出，其他规则内工作继续。老板选不用汇报时仍留待办，供老板主动查看或以后开启汇报。

第5步必须由不同Telegram账号真实来宾完成get查余量、append预约、重复返原码、凭码加称呼取消并实际update，随后NyxBot读表核对原码、唯一有效记录和容量释放；需会话/工具活动与表格三者一致。只有店主问答或内部员工测试不算通过。超额补偿也需update权限，不能在未获更新权限时对外承诺能防超订。
