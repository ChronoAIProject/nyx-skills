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

# 彩排：同一套员工日程与状态机

老板说“先彩排一遍”就是明确选择；配图不可用而未选择时问一次“配图暂时还不能用，要先让团队彩排一遍、只看完整成果不发出去吗？回我『先彩排』就行。”等真实回答。彩排不是正式上岗，不能解除blocked-platform-bug: NyxID#3104。

搭建者只在Sheets追加一行run_mode=rehearsal与独立run_id，完整从requested开始、精简从brief开始。可按顺序各run_schedule_now({id:已有员工日程ID})一次，或等待各岗下一圈；调用成功不代表员工已完成，不能等待并转交。每个员工到点自己按references/contract.md重读认领/产物/状态写回规则工作。任何一岗慢了或失败，只留该行状态/原因，不阻止其他行下一圈。

完整：情报→选题→写手→工作室→事实审稿→语气审稿→发布检查，账房每天对账。精简：写手→工作室→综合审稿（事实+语气两项）→发布检查，由发布员或owner只读日报日程汇总。内容增长另有原1.7舆情员工独立定时分析，摘要进汇报。真实角色和服务调用证据照存，不能owner冒充员工或把建好日程当完成协作。

工作室不调用沙箱、图片服务或X媒体上传；使用包内references/rehearsal-placeholder.json与png.b64，64×64、179字节固定纯色PNG，SHA-256=21f2c19ee24680602803deed5ef2aea8e2e6d5c8bc5d50a87b16189175b66c18。只复制比对这个已给值，不让模型手算。记录runtime=rehearsal-placeholder、rehearsal=true、asset=package:references/rehearsal-placeholder.png.b64、media_id=null、expires_at=null、OCR/视觉=not-run-rehearsal；不能假装生成/上传或真实成图质量通过。保存image_event_id、input_fingerprint与完整input_snapshot，写checked，审稿下一次自行消费。

写手按references/fingerprint.md一次保存完整正文和content_fingerprint；审稿和发布员只比对当前轮次、指纹、完整正文/来源与媒体快照，不重算text_sha或综合SHA-256。缺旧字段只退给写手补齐，不能用“全文和综合输入的SHA-256未核验”阻塞已真实完成的彩排。不要用占位字符串冒充哈希。

发布员真实GET /users/me核对账号，检查同轮独立审稿、规则/模式/run_id、正文/来源/媒体快照、计划时间与publish_window_end、控制、预算、去重与敏感边界；不通过如实写原因。只不执行真正POST /tweets，写rehearsal-passed事件、state=done:rehearsal、“彩排：通过，未发出”和would_publish_text=如果正式发会发的完整正文，不写publish-intent/published、假media_id或假链接。图片真实检查/上传标not-run-rehearsal，不伪造完成。

账房真实对账并出彩排日报，rehearsal_passed单列、production_published=0；正式can_publish拒绝彩排事件和占位图。模式/轮次/暂停变化即停止旧结果；重复认领复用已有event，不能重复产出通过记录。彩排行完成即终态，工作日程仍保留给以后的请求，不自动改成production，不把彩排接受转换成正式首稿批准。

老板只看结果，例如实际全链完成后：“彩排走完了：选题、写稿、配图和两道审稿、发布检查都通过，内容没有发出。正式发出需要等配图恢复。”精简版不声称做过情报/选题/独立账房。没完成就只说已完成的部分与下一步，不报工具、版本、技能名或后台核对过程。
