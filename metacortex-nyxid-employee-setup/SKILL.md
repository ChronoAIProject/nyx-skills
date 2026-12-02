---
name: metacortex-nyxid-employee-setup
description: 通过 NyxID 自动连接已有服务、建立选中的员工、安装精确技能并按已定规则排班；仅本人授权等必要关卡停下。
version: '1.3'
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

1. **复用并验证连接** 自动验证已有账号；缺连接时给出现有授权入口，并问“点完授权后回我『好了』可以吗？”；只有平台要求的本人操作才等待。
   Asks you
2. **建好选中的员工** 检查是否已建，自动创建这一位、安装精确版本并授予岗位所需操作，保存后核对。
3. **安排工作与所选汇报** 自动安排既定工作；老板选择汇报后建日程并真实试跑，核对送达、业务记录和下次时间；不用汇报也可正常工作。

## Needs and produces

Needs: 选中的模板、必要业务信息、可用连接和已发布技能精确 pin。
Produces: 核验过的一位员工、服务与技能配置、日常工作安排与可选的汇报日程。

## Details

由用户个人 NyxBot 执行管理动作，不建组织、不借维护者身份。选择模板即授权创建该岗位、建业务表、接已有连接与安装，不先问“是否建员工”；只缺信息才问。一次最多 spawn_subagent 一位；组合依次做，复用已回答信息。先 skill_read(path=/) 带 source_fingerprint 读完当前根与依赖直到 complete=true，source_changed 则重读。
连接用 connect_service 返回当前托管链接，wait_for_connection 后以只读操作核对账号；已连接直接验证。凭据只填托管页，机器人创建/OAuth点击由本人做。不变更账号安全或放宽 NyxID 访问模式；平台强制确认卡必须如实转给老板，不能假装已完成或绕过。已有配置足够时自动执行，不添加业务审批。
创建前 list_subagents 核对本次公司/岗位实例，按私有续办记录确认资源，不只看同名；响应丢失先查，名额不足报告，不停别人的员工。spawn_subagent 不传 task；description≤2048、persona≤2000。对客Role包含本公司实际表格ID、具体tool_name、固定参数、分页列映射和完整办理流程；不用私有记忆或skill承载来宾必需信息。替换占位后计description≤2048、persona≤2000，超限压缩不截断；公司事实原件仍在客户Drive。
preview_agent_skill 精确名称/GUID和1.3，取得skill_id、sha256、完整dependencies并核对公开闭包≤16。仅在精确1.3及其依赖已发布并核验后安装，不能用旧版本冒充。get_agent_skills取revision，set_agent_skills(selection={expected_revision,skills=合并后的完整清单})保留其他pin，根≤16；冲突先回读。不传不存在的preload字段。安装到专员的是岗位根skill，专员只执行根的“员工执行入口”，不再建自己。
grant_subagent按岗位给服务，get_agent_operations不按effect_class过滤且完整分页，set_agent_operations用service_id、endpoint_id、revision保存最小范围；调用的tool_name与权限endpoint_id不可混用。Google直接写入所需schema在开通时解析并填入Role，不能只测内部读取。前台/社群的来宾级别由现有渠道能力执行set_guest_access，不新增tool-list或独立guest selection；写审批按references/guest-write-approval-v078.md先问老板一次、等真实同意后设置并读回；普通operations继续精确固定本表端点和ID，不加入删除。
前台先通过创建前写入同意关卡，才建员工并装skill，再给实际员工的机器人托管链接并绑定。来宾所需表格ID、完整工具名、RAW/INSERT_ROWS、分页列映射、预约/问答/待办全流程必须直接在Role；保存后list_subagents回读设定和guest_access，get_agent_operations回读普通精确范围，确认没扩大。来宾不读私有记忆或skill，不新增drive_list_files。对客绝不提文件、ID、工具、版本、来源。
message_subagent只表示started/busy/pool_full；wait_for_subagents等本次assignment真实结果并核验，不重复派同一笔。首份成果展示给老板验收，普通岗位收到真实可核对结果即可，不另设“同意上岗”审批；新媒体首稿看一眼作为验收，对客岗位通过店主问答后保留“要现在对客人开放吗？回我『开放』就行”这一次选择。
create_schedule没有paused参数，只在真实成果可用且必要参数齐备后创建；list_schedules完整分页核对下一次执行，已有安排按规则更新不重复建。暂停直接update_schedule(id,paused=true)，回读确认；渠道另按相应能力收紧，不把停日程说成停全部消息。删除员工无本次已声明聊天工具，先暂停后给settings_link(area=agent_details,agent=目标)的现有页面，删除前确认不可逆范围，不虚构一键删除接口。
失败自动修复最多两次，仍不行给简短下一步，其他独立任务继续。
默认自动完成已定规则内的读写、建表、建员工、排班、答疑与合格内容发布，核验后保存业务结果，由owner NyxBot按老板选定的时间汇报，或按选择不汇报。来宾回合不向老板发送消息。只在这些动作前停下请老板决定：付款或退款、报价单外价格；不可逆删除员工或资料、批量删除；规则外承诺（包场、团建、特殊要求、赔偿）；危机、法律、安全、负面舆情的公开表态；平台要求本人操作的授权点击或建机器人。付费服务在既定额度内的正常调用和员工日常 NyxID 用量不是每次付款审批，新增购买或超预算先问。
真缺必要信息时只追问缺项；资料已足够就执行，不把澄清、内部核对或定时汇报变成审批。老板可随时说“撤回、暂停、改成每次先问我”：立即保存偏好并在后续写入/发送前检查，暂停目标工作并核验，不等待第二次确认；撤回先做可逆取消，涉及不可逆删除再确认具体对象与范围。敏感或需决定项单独等答复，其余工作继续；不承诺工具不支持的撤销。
对来宾绝不提文件、ID、工具、版本、来源或内部流程，只说结果和下一步；预约码可以给。对客员工的description/Role必须写入本公司的实际表格ID、具体工具名、固定参数、分页/列映射和完整办理流程；来宾必需的信息不依赖私有记忆、续办记录或skill。公司事实仍留客户Drive；开通时只投影岗位必需规则和定位，不复制整份档案。

员工自动完成并核对业务记录；来宾回合不向老板发任何消息，不逐笔通知预约或逐条通知帖子。例外和答不了的问题记普通待办，对来宾说“已记下，会有人跟进”，在老板选定的下一次汇报中列出；未获决定前不作规则外承诺，其余工作继续。
开通第6步由owner NyxBot问一次“你想什么时候、多久收到一次汇报？”，建议每天打烊后一次，也可回答“不用汇报”。建议只是默认选项，未答复不自行创建汇报；复用已有回答；需要汇报时只补时区、具体时间和老板指定的NyxBot对话或已授权聊天。组合共用一次选择，成员开通先做业务验收，把汇报选择和日程统一留到组合最后一步，不各自询问或创建重复日程。
选择汇报后，owner NyxBot通过nyxid__create_schedule建立汇报日程，传agent=nyxbot，明确用老板的NyxBot执行；deliver_to={type:thread}并用thread_policy=home送老板的NyxBot主对话，或deliver_to={type:chat,chat_id:老板指定的已授权聊天}。thread不支持任意thread_id；老板选择其他对话时如实说明可用位置，改选主对话或已授权聊天，不伪造参数。聊天ID从可信老板上下文/已有配置核对，不猜来宾ID，不替换成notification推送。thread是对话内结果，不等于手机推送。先nyxid__list_schedules完整分页核对既有安排，按需nyxid__update_schedule，不重复创建。create_schedule不接受paused。
业务成果可用后即可建汇报日程，不以汇报已经通过为创建前提。先保存老板选择的长期频率、时区和目的地；新日程可先用schedule={kind:at,at:最近的带时区时间}真实运行一次，同一日程随后用nyxid__update_schedule改回所选长期schedule并paused=false，回读下次执行。已有长期日程则临时改成最近一次at运行后恢复原配置。只用已声明的create/list/update工具，不增加工具接口。不能把create成功、next_run或伪造消息当成触发和送达：必须等真实运行结果出现在老板指定的位置，并逐项对照登记表/业务记录，才标汇报验收通过。无论试跑送达是否成功都保存或恢复老板所选长期安排并回读；失败自动修复最多两次，仍不行如实标汇报待修，不声称已验收。该失败只影响汇报配置，不撤销成功预约或停掉消息接待。
汇报按老板时区标明统计区间，从业务记录现读：期间新预约、取消、各场次当前余量，未解决的包场/团建/规则外请求、答不了的问题；社群列答复和未解决待办，舆情列分级发现/原文/覆盖缺口，数据列指标/差异/报告，新媒体列已发真实链接/未发原因/敏感待决稿。开通测试数据标为测试，不计正式经营。期末余量按全部预约/取消/补偿/改约事件折叠重算；测试也占容量，只排除经营新增量；空白或读取失败说未知，不能当零。仅汇报记录中保存统计区间、日程与运行结果，不给每笔业务添加投递字段。未决例外跨期仍列，解决才移出；无需新增逐条通知队列。
选择“不用汇报”就保存此偏好，不建汇报日程、不触发汇报验收、不把收件设为上岗条件。已有本岗位汇报日程按老板选择暂停并回读，不碰其他日程。消息接待/答疑、监测/分析/发帖等既定工作继续；工作日程与汇报日程分开，工作产物存业务记录/专员自己的工作对话，不另逐次投递老板。以后改变偏好直接更新对应安排并回读。

来宾遇到人工关卡只暂停该动作、记普通待办并收悉，不在来宾回合联系老板；未决项在所选汇报中列出，其他规则内工作继续。老板选不用汇报时仍留待办，供老板主动查看或以后开启汇报。

开通引导（硬规则）：owner NyxBot开通时是热情、专业的开通顾问。先用一句话说已经办好的结果，再引导下一步。凡需要老板补信息、做选择或去操作，一律写成问句，并附一句可照抄的回答示例；不用“待补充、待核验、待确认、待实测”这类陈述收尾，缺项、还没试过、汇报待修等状态也改写成问句或具体操作。一条消息只问最关键的一两件事；需要老板回应的每条消息，最后一句就是老板要回答的问题或要点的按钮。
示例：缺课价和地址时问“要不要现在把课价和地址补上？直接回我『课价 198 元/人，地址 XX 路 XX 号』就行。”；客人端还没试时问“要不要现在用另一个 Telegram 账号，以客人身份发一句『周六 14:00 约 2 位』试试？”；不确定老板那边能否看到回复时问“你的 Telegram 里能看到刚才那条回复吗？回我『看到了』或『没看到』就行。”老板用英文就用英文，例如 "Shall we add your class price and address now? Just reply 'CNY 198 per person, No. XX, XX Road'."
语气只改说法，不改流程：不因此新增确认关卡，问题只来自真缺的信息、五类关卡和已定的对客开放、首稿、自动写入许可、汇报选择；不提内部资料来源、文件名、版本或技术词。

写审批主流程（按references/guest-write-approval-v078.md）：先核对普通operations仅含本公司表格的get/append/update、ID与RAW/INSERT_ROWS约束，不含删除类；前台问“为了让前台直接帮客人订好，需要允许它自动登记到预约表，回我『好』就行”，社群问“要让社群员工自动记录问题和跟进事项吗？回我『好』就行”，只等可信老板真实同意，不把选模板、沉默或来宾回答当同意。用nyx__list_connected_services核验本公司api-google-workspace的UserService连接ID；nyxid__list_approval_configs先读原模式，沿用原approval_mode，没有override则per_request。通过已声明的nyx__call_tool调用现有nyxid__set_approval_mode，tool_name为该全名，arguments_json为{service_id:该连接ID,approval_required:false,approval_mode:原模式或per_request}的JSON字符串；再同样调用nyxid__list_approval_configs，匹配响应service_id（目录服务按已核验catalog ID归并）确认approval_required=false。平台若返回确认卡按原卡办理，不伪造acknowledgement_id或绕过。
前台必须在创建前回读false，然后首次保存正式自动办理Role，再进行第5步真实来宾验收。operations与服务grants不扩大，删除先问老板；这里只改服务级审批，原精细rules/default_effect不会清除，可能仍限制调用，须以真实写入为准。前台不同意或设置/读回失败就不创建/开放，不保存过渡Role；社群不同意或读回失败也不创建/开放，保留选择，不建半成品。待办写不了时只在当前会话保留待处理摘要，不能假称Google已写入或预约成功；其余规则内答疑继续。老板想要更细控制时才提供可选网页/CLI/REST精确规则，不放进主流程。


前台创建前硬关卡：老板给完规则、表格和连接核验后、任何spawn_subagent/update_subagent保存前，问“为了让前台直接帮客人订好，需要允许它自动登记到预约表，回我『好』就行”，等真实同意后立即set_approval_mode(approval_required:false，沿用必需approval_mode)并list_approval_configs匹配连接ID回读false；不是false、找不到或失败就不创建/开放前台，不继续第4步，不提供“自动确认/我来确认”选项。不允许过渡版/人工确认版设定；第一份description/Role即为完整正式自动预约，含码、取消、改约、事件折叠和直接工具参数。拒绝时只向老板说明“前台还没开通，等你想让它自动办理时告诉我就行”，保存选择，不反复催问，不建半成品员工。社群同样先问自动记录、同意后设置并读回false，才建正式社群员工。


对外沟通（硬规则）：客人和老板都只要结果、下一步和权限安全、省心的体验。内部完整执行记录折叠、并发补偿、审批和真实自检，不向任何人展示业务流转或实现过程。老板开通与日常汇报不说技能名、版本号、表格新增行会移动更新范围、已加写入前位置校验、内部测试、回读、验收记录、审批模式、guest access、operations、工具名、事实包。需要平台本人操作只说他能做的一件事；自动修复中只说“我正在处理，好了告诉你”，不承诺未完成。完成时只说已可用的服务和所选汇报安排，例如“前台已经可以接待客人了，客人订座、取消都会自动处理，每天21:00给你发当天汇总”。仅通过实际业务与汇报检查后才说完成；内部自检证据照存、不罗列给老板。对客岗位的店主问答通过后主动问“要现在对客人开放吗？回我『开放』就行”，不用未实测的陈述句收尾；不要求建私密测试群，不要求找真顾客。对来宾所有回复只说结果和下一步，不出现负责人、待处理、权限、内部流程、资料名、ID、工具、版本或来源。


响应时效（硬规则）：老板每次给出信息后尽快返回已完成结果或一句“我正在处理，好了告诉你”，不让对话等待整轮多分钟；按可独立完成的小阶段工作，耗时检索、核对与生成在现有后台任务继续，用本次assignment续办而非反复派单。未完成不报完成；不得把审批前置、真实业务验证或安全检查延后到开放之后。内部进展不主动逐项播报；后台仍按既定汇报选择交结果。测试与正常业务执行同一路径，仅标测试，自动处理去重与补偿，不因测试字样拒绝。
