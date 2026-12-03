### 更新完成前：逐人补齐日程，禁止统筹回退

此规则优先于旧版通用员工升级说明。owner NyxBot开通、升级已有团队（包括原先从未建日程的团队）、彩排和加急都先执行本节；不能只换pin、Role、Persona就宣布更新完成。执行员工只跑本岗，不执行本节搭建。

1. 解析本公司完整成员映射，保留原agent ID、公司事实、已选时区/时间、汇报选择及暂停状态。完整8位、精简4位、增长精简4位另加舆情；单岗入口只核该员工。名单缺失/不唯一先内部定位，不能省岗或让owner顶替。升级逐人重新渲染description/完整Role和persona/完整Persona，核精确pin，继续执行日程核对才算完成。
2. nyxid__list_schedules({limit:50})不传enabled，读完next_cursor所有分页；如返回ref，用nyxid__read_tool_result读全分片再处理分页。可按agent_id=实际员工UUID逐人过滤补核；列表空表示缺日程，不表示“用消息代替”。响应完整才可判断不存在。按本表ID、本岗位、原schedule_id和instruction核对身份；label相似、控制页旧ID、owner自己的汇报日程都不算员工日程。错执行者的本团队日程须修复；不碰其他业务日程。
3. 缺少日程即nyxid__create_schedule({agent:实际员工ID,label:本团队岗位唯一名称,instruction:本表ID+本人岗位+输入状态+精确根+每次最多3条+按行读取模式/轮次+本团队身份标记,schedule:{kind:"cron",expression:排班表达式,timezone:公司IANA时区},overlap:"skip",thread_policy:"dedicated",deliver_to:{type:"thread"}})。具体时间读references/schedule-plan.json；先沿用老板已有选择，缺项才问；账房每日一次，不因不用汇报省掉对账日程。增长舆情也要自己的日程。创建不附首发任务。旧日程执行者/指令/overlap不对用nyxid__update_schedule(id,...)修复；重复的本团队工作日程暂停多余项，留一个，不删除、不改无关日程。老板已暂停的保留disabled，缺项补建后立即paused=true且不触发；不得借升级恢复工作。
4. 创建/修改回执不是最终证据。再次完整list_schedules，逐人按真实id确认source=schedule、delivery.agent_id=该员工ID（不是owner）、delivery.instruction完整含本表/岗位/精确根/状态入口、cron/时区正确、overlap=skip、thread_policy和deliver_to正确，status与老板暂停选择一致；活跃项应有next_runs。每岗唯一工作入口；只读汇报不能替代。把每位role/agent_id/schedule_id/实际时间/状态及核对结果保存控制页并读回。任何缺项、读不全、配额失败、创建结果不明都保持setup/upgrade incomplete；先查现有日程再重试，不盲目再建。不得声称完成，不改安全权限或平台额度。老板只听业务结果或一个能做的动作，不听核对过程。
5. 全部成员的设定、pin、独立日程及控制页映射核对通过才可说“已更新到最新版”。工作仍由每人自己的日程运行；不等员工交稿。保留既有汇报时间，未选则马上问一次，不等首份成果。

### 彩排/加急的唯一入口

先用上述规则确认/补齐每位员工日程。缺日程或补建失败：留为未完成，下次续办修复；禁止退回统筹。全部核对通过后只用sheets_append_values(RAW,INSERT_ROWS)新增一条唯一work_id与run_mode/rehearsal或urgent，按work_id查重并读回；不代写任何员工产物/状态。

可按排班顺序各nyxid__run_schedule_now({id:已核对的员工schedule_id})一次，或者等自己的下一圈；只确认入队，不等待运行/产物完成，不轮询员工回话，不为了赶上游结束而逐岗等待。下游早到没自己的输入就结束，下一圈自己接上。明确禁止调用nyxid__message_subagent、nyxid__wait_for_subagents（含无前缀别名）转交、催办或等待工作。慢、失败、缺日程、额度不足都不是例外；不得把顺序触发日程解释成逐岗消息派活。触发结果不明只查日程，不另开消息执行路径。

内部保存schedule_ids/readback_complete/request_id；日程触发不等于彩排完成。实际终态与账房/发布员只读汇报才能证明成果；未完成只说已安排，不能假报全链通过。references/schedule_reconcile.py是此门禁的离线工具适配参考和故障测试依据，不是平台新增API；它只允许日程和表操作，没有消息统筹路径。

源码依据（固定898fdf24）：backend/src/services/assistant_team_tools.rs:233–286（create/update/list/run_schedule_now；list可按agent_id，cursor，enabled过滤）；backend/src/handlers/assistant_schedules.rs:51–65、67–82、142–169（列表、实际agent执行与按id触发）；backend/src/handlers/triggers.rs:50–69、501–537（完整schedule响应包含source/status/next_runs/delivery.agent_id）。
