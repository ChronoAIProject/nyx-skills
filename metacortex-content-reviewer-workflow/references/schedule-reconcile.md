> 开通对老板的文字遵守onboarding-replies.md；自动保存仅问一次并跨回合沿用。内部配置不另要同意、不转述机制；建队及最终就绪各只用指定的一句话。

> 从零开通先读onboarding.md，严格按“同意→建队并结束→老板明确接账号→全部岗位完整授权→问频率→问汇报→常规日程→就绪并结束”续做。“先彩排”只记录首轮模式；未就绪不排at、不建群、不post_to_group、不代写团队业务Doc或表。

> 入口必须先读phases.md：更新和彩排分属两个老板回合，第一阶段结束后不能继续；第二阶段变更即结束，不迁移或补常规日程。

### 建班前先清理与核算容量，失败就结束

本节只在第二阶段建立一次性班次前执行；第一阶段不清理旧at。第二阶段先按phases.md证明升级仍有效及常规日程未变，失效结束，不能在本阶段补建常规入口。

1. owner用nyxid__list_schedules({limit:50})，不传enabled或agent_id，读完next_cursor所有页；ref先用read_tool_result拼全。解析owner真实ID、本团队员工ID及已保存的team_label_prefix（例如“某店 完整内容团队｜”，含末尾分隔符，完整/精简/增长各自不同），保存本轮创建前全部ID。前缀与成员从当前团队映射核实，不从相似字样推测。
2. 只用list_schedules可直接读到的证据清理：source=schedule、schedule.kind=at、next_run_at=null、next_runs=[]、last_run.outcome为completed/failed/skipped且finished_at有效并已过；delivery.agent_id在本团队员工集合，label以完整team_label_prefix开头。status=active不阻止清理。不要额外要求max_runs、at时间、严格content-shift行格式、历史run_id表或旧班ID映射；实测旧instruction把team和run放同一段，仍要按以上字段清理。当前run的已存回执/当前run_id明确匹配项保留，未来、未运行、非终态或缺证据项保留；cron、其他成员和其他团队不动。逐项nyxid__delete_schedule({id})后完整分页读回，目标必须消失、保护集合必须仍在；不明就结束，不创建。
3. 清理后按全账号source=schedule的实际条数（含disabled和已耗尽at），加上本次尚缺的两轮at，必须≤100。重试沿用原T0/shift_id/已建回执，已存在的班次不重复占预算。空间不足时一个都不建，不先补cron或建部分at，不擅自删除其他任务。只给老板一个业务动作，例如“这次彩排还没安排好，定时任务已满；可以删掉不再使用的『旧活动提醒』吗？”具体名称必须来自读回，老板同意前不动。对老板不报条数、ID或核算过程。
4. 容量通过才按原计划创建。每次回执都登记；中途失败/结果不明，有限重读完整列表，按同一shift_id核实已建项并保存，保留原T0，只补缺；不重建已用班、不重置整批、不隐去部分失败。再核容量不足或补不齐时保留真实进度，说明一个可做的下一步然后结束。任何情况下都禁止消息派活、转交或等待员工（包括任何工具别名），容量/创建失败也绝不退回统筹，不查通知等结果。
5. 所有create结束、工作单映射写完并确认后，执行最后一次完整list_schedules；不能提前把之前的检查当收口。逐项核完整唯一的员工班次、执行者、原T0和instruction；相对本轮初始ID集合检查全部新增日程，绝不能有NyxBot作为执行者。若误建了本轮自己的核对/收尾/汇报at，凭本轮创建回执，或本团队前缀+当前work_id/run_id确认归属，只删除这些误建项并再完整读回。无关旧汇报与同时新增的其他团队任务不动；归属不明或校验失败不报成功。最终清单仍有本轮owner日程就不通过。
6. 第二阶段最后动作：最终list_schedules确认完成后，只回复“彩排已经安排好，团队会接着做，结果会写进日报”（加急同理），立即结束本轮。此后禁止任何工具调用，尤其create_schedule、update_schedule、remember；不执行主流程的安排日常/汇报步骤。NyxBot不给自己建任何核对、收尾或汇报日程。创建/修改时agent必须显式为本团队员工，禁止省略agent（平台默认NyxBot）、nyxbot别名或owner真实ID；创建失败也不能派活或等待。

源码依据（NyxID 898fdf24）：assistant_team_tools.rs的delete_schedule参数为{id}、list_schedules分页；assistant_schedules.rs的delete分支校验owner并执行删除；trigger_service.rs的100条上限统计全部source=schedule而非active。triggers.rs的last_run/next_run_at/next_runs及trigger_run.rs的终态可区分完成与运行中。完成旧班不会自动删除，必须按以上窄范围回收。

### 更新完成前：逐人补齐日程，禁止统筹回退

此规则优先于旧版通用员工升级说明。owner NyxBot第一阶段开通/升级已有团队（包括原先从未建日程的团队）执行本节；第二阶段彩排/加急只核现有规格，不修复；不能只换pin、Role、Persona就宣布更新完成。执行员工只跑本岗，不执行本节搭建。

1. 解析本公司完整成员映射，保留原agent ID、公司事实、已选时区/时间、汇报选择及暂停状态。完整8位、精简4位、增长精简4位另加舆情；单岗入口只核该员工。名单缺失/不唯一先内部定位，不能省岗或让owner顶替。升级逐人重新渲染description/完整Role和persona/完整Persona，核精确pin，继续执行日程核对才算完成。
2. nyxid__list_schedules({limit:50})不传enabled，读完next_cursor所有分页；如返回ref，用nyxid__read_tool_result读全分片再处理分页。可按agent_id=实际员工UUID逐人过滤补核；列表空表示缺日程，不表示“用消息代替”。响应完整才可判断不存在。按本表ID、本岗位、原schedule_id和instruction核对身份；label相似、控制页旧ID、owner自己的汇报日程都不算员工日程。错执行者的本团队日程须修复；不碰其他业务日程。
3. 缺少日程即nyxid__create_schedule({agent:实际员工ID,label:本团队岗位唯一名称,instruction:本表ID+本人岗位+输入状态+精确根+每次最多3条+按行读取模式/轮次+本团队身份标记,schedule:{kind:"cron",expression:排班表达式,timezone:公司IANA时区},overlap:"skip",thread_policy:"dedicated",deliver_to:{type:"thread"}})。具体时间读references/schedule-plan.json；先沿用老板已有选择，缺项才问；账房每日一次，不因不用汇报省掉对账日程。增长舆情也要自己的日程。创建不附首发任务。旧日程执行者/指令/overlap不对用nyxid__update_schedule(id,...)修复；重复的本团队工作日程暂停多余项，留一个，不删除、不改无关日程。老板已暂停的保留disabled，缺项补建后立即paused=true且不触发；不得借升级恢复工作。
4. 创建/修改回执不是最终证据。若本阶段有修改，刷新完整list_schedules；没有修改则复用本阶段已经拼全的清单，不另重读。用该清单逐人按真实id确认source=schedule、delivery.agent_id=该员工ID（不是owner）、delivery.instruction完整含本表/岗位/精确根/状态入口、cron/时区正确、overlap=skip、thread_policy和deliver_to正确，status与老板暂停选择一致；活跃项应有next_runs。每岗唯一常规工作入口；只读汇报不能替代。把每位role/agent_id/schedule_id/实际时间/状态及核对结果保存控制页并读回。任何缺项、读不全、配额失败、创建结果不明都保持setup/upgrade incomplete；先查现有日程再重试，不盲目再建。不得声称完成，保留既有权限和平台额度。老板只听业务结果或一个能做的动作，不听核对过程。
5. 全部成员的设定、pin、独立日程及控制页映射核对通过才可说“已更新到最新版”。工作仍由每人自己的日程运行；不等员工交稿。保留既有汇报时间，未选则马上问一次，不等首份成果。

### 彩排与加急：两轮专用班次，建好即退出

本节替代旧版“一次触发所有员工的常规日程、等下一圈”的做法。适用于新开通、已有团队、完整/精简/内容增长。第二阶段常规日程只读核对、缺失另轮升级补齐；已有cron/时区/暂停/汇报选择不因本次短班改变。

源码已确认（固定898fdf24）：create_schedule/update_schedule在assistant_team_tools.rs:12–19的TOOL_NAMES，未列入:75–91的AGENT_TOOL_NAMES；handlers/assistant_team.rs:1401–1412对非NyxBot返回orchestrator_only。因此员工不能自行建/改日程，不能要求员工“顺延自己10分钟”。由owner NyxBot一次预建两轮kind=at的员工班次，不能用服务operations或first-party凭据绕过。

缺日程或补建失败均保留未完成，禁止退回统筹。

1. 从受信老板请求解析work_id、revision、run_mode、run_id和公司表ID；先核对本公司各岗位真实agent ID、常规日程和自动写入授权。暂停只拦正式生产，run_mode=rehearsal照常接力，不真上传、不真发帖且不解除正式暂停；撤回仍停止；正式加急仍须同轮审稿、首稿接受和敏感同意、配图、账号、时窗、预算均通过。缺日程在第一阶段补齐；第二阶段发现缺失就结束、另轮升级，不退回消息派活。
2. 按work_id查重，只更新12槽中一个空闲槽的固定行来预留本次请求；无空槽就结束，不新建文件或追加工作单行。state_range固定ContentGate，调度元数据仅由owner写ContentSchedules，按work_id/run_id索引：dispatch_mode=at-shifts、shift_batch_id、shift_start_at、shift_end_at、shift_status=planning和shift_plan_json/shift_ids_json，写后按ID读回。完整初始requested，精简brief；urgent是优先标记，rehearsal是模式。不改变旧列/旧状态。相同请求重试沿用已存T0、班次编号和回执，不重复预留，也不重置已经执行过的班次。
3. T0取当前之后的最近未来时间，默认留2分钟创建余量，按公司时区转换为含偏移或Z的完整RFC3339，不能只写日期/“10分钟后”。按岗位预算累加：工作室30分钟、其余10分钟。精简writer/studio/reviewer/publisher分别T0+0/+10/+40/+50，第二轮+60/+70/+100/+110。完整scout/planner/writer/studio/fact-review/voice-review/publisher/ledger分别+0/+10/+20/+30/+60/+70/+80/+90，第二轮+100/+110/+120/+130/+160/+170/+180/+190，账房每轮最后。增长四人沿用精简，舆情旁支另排+0/+60只处理本行主题，不占内容行状态。预算是排班预估，不是实测承诺。
4. 每个班次用nyxid__create_schedule({agent:该员工真实ID,label:本团队/批次/岗位/第几轮,instruction:先只读state_range，无事静默退出+固定本表ID+槽Doc+work_id+initial_revision下界+run_id+run_mode+批次+本人岗位+shift_id+只处理这一行+按本槽当前状态处理本岗位的事+成果写回规则,schedule:{kind:"at",at:实际RFC3339,max_runs:1,grace_seconds:240},overlap:"skip",thread_policy:"dedicated",deliver_to:{type:"thread"}})。不带owner等待任务、不发message、不调用run_schedule_now来把所有员工同时唤醒。未来班次中继承完整Role和当前精确根，运行时间只由at决定。
5. 所有create及映射写入结束后，执行上文第5项最终清单检查；本轮误建的owner核对项删除并读回。不把早先的读回当最后校验；未知归属、缺班、重复或参数不一致均停止、保留真实回执，按同一计划补缺，不退回统筹。过期未建如实记missed。
6. 建好即退出。严格执行上文第6项作为第二阶段最后动作，不再去安排日常与汇报，不进行任何后续工具调用。NyxBot不给自己建任何核对、收尾或汇报日程，结果由日报员写进日报。禁止nyxid__message_subagent、nyxid__wait_for_subagents和nyxid__list_notifications等待轮询；不得为次日或当天补一条owner核对。精简沿用已有发布员结果及既选日报，第二阶段不新建owner日程。

### 专用班次的员工入口与隔离

员工第1步先判断再加载：只读一次工作单ContentGate状态；上游未交付、非账房遇终态就静默结束；状态已轮到本岗却仍被有效认领时记failed原因，不加载references、不全表扫描、不写waiting-upstream或任何空班事件。状态轮到本岗后才加载本岗材料，按固定work_id重新定位，取当前revision，核run_id/run_mode/batch和控制，只做这一行。第二轮已预建，不自己改日程、不问NyxBot或等通知。真正无本岗工作不写事件；轮到本岗却受阻必须追加并读回failed原因，不能静默。两轮有限，不承诺任意延迟必能在110/190分钟完成。

常规cron最多3条；仅在已核实shift_end_at之前跳过at-shifts行，窗口结束且无有效租约/未决发布意图就按当前状态续做，模式不变，缺失窗口不猜测；短班不改常规cron。每岗只保留一个常规工作日程，外加本次带唯一shift_id的有限at，不把at误判成“重复常规日程”而暂停。overlap=skip只约束单个trigger，不能声称跨日程互斥；仍须重读state/revision/state_version、有限claim_token/lease和写后读回，写副作用前再核所有权。第二轮发现旧租约未释放就跳过，已产出同event只补状态，不重做、不重发。对同一行不能由常规和专用入口同时认领；不得放宽成多发布者或声称Sheets原子CAS。

非账房终态、撤回、work_id/模式/run_id/批次或槽Doc改变均停止旧班次；编辑revision递增不停止同请求；暂停仅停止正式生产，run_mode=rehearsal照常接力；账房终态只做尚未记账的结果；第二轮按当前状态处理本岗；只对同当前revision/draft_ref的既有产物查重，旧稿通过不使新稿跳过。publisher可在同次班次reviewed→ready-auto→done，保留所有正式发布门禁；彩排只写would_publish_ref=draft_ref与done:rehearsal，不调沙箱、不上传或发X。精简publisher把本行结果/未完成原因写工作单和结果事件，完整ledger最后对账并写本批次结果，账房无新结果时静默结束，不写一条空日报。第二轮仍未就绪保留真实进度，不假报完成，窗口结束由常规班次续做，不改模式、不追加检查日程。

每个at只有一次出现，max_runs=1用完后没有后续next_run；历史记录可能仍显示active，不等于还会再次运行，但仍占账号日程名额；下一次建班前按本节清理完成的本团队旧班。源码handlers/trigger_schedule_dto.rs:6–30为{kind:"at",at:RFC3339,max_runs:1}；services/trigger_schedule/compute.rs:228–231、259–265表明at之后无下一次；trigger_service.rs保留occurrences，不能靠更新已耗尽的max_runs=1班次来再次执行。

老板主动问结果时，NyxBot只读取本行、对应事件和结果，回答已完成的成果及一个必要下一步；不读通知等结束。未完就说实际进度，不能把建好班次说成彩排通过。运行原因与配置证据内部保存。对老板不讲工具、班次ID或版本；对外示例：“彩排已经安排好，团队会接着做，结果会写进日报”／“彩排走完了，文案、配图和发布检查都通过，内容没有发出。”仅在对应真实结果存在时使用后一句。

references/schedule_reconcile.py是离线适配参考：日程参数沿用原生schema，Sheets适配中的work_id/row/free_slot表示按公司列映射读写的抽象接口，不能把它们当作原生Google工具参数。真实调用仍使用Role里的固定表ID、range、RAW/INSERT_ROWS。


开始工作前先按setup-gate.md预检所有岗位完整operations载荷和content-bounds.md护栏。部分替换失败：先读回确认已成功岗，保存checkpoint并停下；不建班、不派活。重试从失败岗继续，前面成功岗只读确认不重写。


### 升级调用预算

遵守call-budget.md：同轮授权预检视图复用，不在替换前重读；替换后完整读回一次。已成功checkpoint只在snapshot、revision和目标规则不变时轻量核对；其余完整分页。分片每个ref/part只读一次，结果跨检查共用。日程清单同阶段复用，发生删除/修改后和短班创建后完整刷新。保留全部核对门禁，失败不排班、不派活、不等待。先估算完整路径（含结果分片）是否严格小于200；不能声称全部账号有同一上界。两阶段已批准：升级只在第一阶段，回复后本轮结束；第二阶段轻量证明不变才清理和建at，变化即结束、另轮升级，不回退迁移。详见phases.md。


开通连接账号、发布员X只读授权、汇报选项与目的地按connections-reporting.md执行；开通完成必须包括X GET /users/me的完整授权证明。彩排只轻量核已确认的X连接/账号及snapshot/revision，变化另轮补开通。工作班次deliver_to=thread只留存结果，向老板汇报的员工日程才使用已选且真实可投递的目的地；web/API对话不默认“发这里”。


汇报选择硬规则：频率答复后必须问汇报，网页/API无频道也一样。NyxID手机推送及自身通知永远可用，默认建议可照抄“每天 21:00 NyxID 手机推送”，同时保留“不用汇报”，另列已连接且可投递的Telegram私聊或群。不以设备证据或频道发现结果跳过此问；等待老板明确选择再建员工自己的汇报安排，owner不给自己排汇报。详见connections-reporting.md。


退改接续必须读revision-recovery.md：按本槽当前状态处理本岗位的事，起始轮次不是相等过滤条件；旧稿通过不使新稿跳过，专用窗口后由常规班次续做。

## 催办统一走加急（含退改与接力）

老板说“让写手现在就按审稿意见改第2版，改完继续走配图、审稿和模拟发布”“不等下一班，现在让审稿员重新接手”“马上改完接着做”等，都是加急指令，不要求老板说出“加急”二字。先识别这个入口，再做其他工具调用；已有消息派活上下文也不能继续沿用。

只读定位原work_id/槽Doc、当前revision/state、可信run_mode和有效认领；现有稿件保留原槽、当前轮次、审稿意见，urgent只改优先级，不把rehearsal改成production，不重置为brief。仅在没有未到期员工租约后，为本次加急建立新run_id/批次和两轮员工at班次，owner只更新自己的调度绑定，读回确认后结束。仍有有效租约或身份/权限/checkpoint不全，记录真实阻塞后结束，不消息唤醒、不等待、不轮询。不另建一个同题工作。

所有create之后做最终完整清单核对，所有执行者均是本团队员工；无NyxBot日程。成功整条回复逐字固定“加急已经安排好，团队会接着做，结果会写进日报”。明确禁止调用nyxid__message_subagent、nyxid__wait_for_subagents（含无前缀别名）转交、催办或等待工作。post_to_group及通知轮询同样禁用，覆盖催改、重新接手、修订后接力或失败兜底；排完即结束。
