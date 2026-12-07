> 开通先执行setup-policy.md：选题只登记、只建模板空资源；逐岗提交完整载荷并读回核对；建队成功只回固定接账号句。

> 同稿门禁统一以revision-binding.md为准：跨岗位只比较draft_ref.modifiedTime；Docs revisionId仅当次条件写，不能用令牌不同判改稿。全部岗位获得固定槽Drive只读元数据端点，彩排发布不写Doc。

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

### 第1步：先判断再加载

员工运行先且只sheets_get_values({spreadsheetId:本表ID,range:"ContentGate"})一次。12槽各占固定第2–13行，列A:K是slot/doc_id/work_id/revision/state/state_version/claim_role/claim_actor/claim_token/lease_until/attempts。非本岗状态、不同请求或非账房终态才静默结束；本岗候选因有效认领等条件受阻必须记failed原因；不加载references、不读Doc或整表、不写waiting-upstream/空班/空日报事件，不读通知或sleep。平台仍可能自动加载根文件，不能声称消除固定成本。

有活才加载references/runtime.md和storage-d.md，再读ContentOrderNN、必要控制与对应Doc，按固定slot→doc_id映射重核work_id、revision、run_mode/run_id、not_before及认领；暂停只拦正式生产，run_mode=rehearsal照常接力，撤回仍停止。短班只处理instruction限定工作，常规只在专用窗口内跳过at-shifts，窗口结束按当前状态续做；state_range固定为ContentGate，不是正文定位。Sheets认领只做乐观重读/有限租约/读回，不声称原子锁。实际处理或本岗门禁受阻才追加结论；轮到本岗受阻必须记failed原因。首岗仅在本公司已选频率的计划到期且预算允许时取空槽，不擅自加产量；无空槽立即结束，不新建文件。

# 方案 D：固定稿件位，正文只存 Doc

## 开通与资源边界

owner NyxBot只在开通/经老板授权的升级迁移时建12个单标签页Doc，固定在03 市场与品牌/社媒运营/。空槽名“社媒运营｜稿件｜槽NN（空）”，占用后“社媒运营｜稿件｜<单号>｜<标题>”。先建好稿件归档/及固定日报Doc“社媒运营｜日报”，真实ID写控制索引和Role常量，再一次性配置operations；所有员工之后不扩权。docs_create_document、drive_create_file等仅owner开通用，绝不授给员工。升级旧团队先停旧入口、保留历史账本，另建D结构；不清洗或删除旧商户表，不把旧快照当新审稿通过。12槽全部映射、权限和日程读回完整后才完成搭建。

每个Doc首行固定“状态以工作单为准”，下面依次正文、来源、图意、配图链接。提示是约定不可改的首行，不是Google局部只读ACL。正文/来源/图意只在此处保存；Sheet和事件禁止text/text_snapshot/source_snapshot/input_snapshot/would_publish_text等正文副本。首稿给老板看原Doc链接；彩排结果也指向该Doc，不复制到Sheet。

工作单第2–13行固定，A:P严格为slot、doc_id、work_id、revision、state、state_version、claim_role、claim_actor、claim_token、lease_until、attempts、draft_ref、media_ref、input_binding、last_event_id、not_before。draft_ref仅{doc_id,revisionId,modifiedTime}。input_binding仅小型元数据：账号/计划时窗/公司规则修订/run_mode/run_id/urgent/暂停/首稿及敏感批准/请求范围标记；完整班次与日程回执只在owner写的ContentSchedules，失败和resume_state在事件；没有正文、来源原文或图意。state隐含下一岗位，状态表另列。媒体回执挂本行media_ref，图片hash只使用程序回执或彩排固定清单，不算正文hash。

控制与媒体回执保留既有列；控制末尾追加verified_account，位置由CONTROL_COLUMNS生成，详见control-account.md；调度/频率/槽ID映射可在现有JSON字段里存，不能移动旧列。归档页记录work_id、archive_doc_id、final_state、publish_url。事件只追加身份、结论passed/score/问题段落编号/修改意见/draft_ref及小型元数据；不写正文、日报全文或快照。情报/选题的URL与选题标签只作索引，长说明进本槽Doc的来源/图意部分，由写手保存。

## 版本端点和条件写入

api-google-workspace的docs_get_document：GET /v1/documents/{documentId}，fields=revisionId,body(content(endIndex))用于编辑定位；审稿fields=documentId,revisionId,body(content),namedRanges；复核fields=documentId,revisionId,namedRanges。单标签页，suggestionsViewMode=SUGGESTIONS_INLINE；不新增标签页。同稿使用Drive modifiedTime；不使用Drive revisions历史/headRevisionId，也不由模型算SHA、字数或逐字比对副本。所有员工用同一个商户Google连接身份，revisionId不可跨用户比较，且仅对有编辑权的Google身份返回；员工的operations仍可只读。

写手先drive_update_file仅改name，再get最新revisionId/endIndex，保留首行，deleteContentRange到endIndex-1后insertText写正文/来源/图意/配图链接，一次docs_batch_update_document（POST /v1/documents/{documentId}:batchUpdate）带writeControl.requiredRevisionId，不用targetRevisionId。索引用Google返回的UTF-16位置；不能删最后换行或凭字符数估算。确认写入成功后，以Drive-Doc-Drive稳定读取核documentId及本次写入内容，把原始Docs revisionId与Drive modifiedTime共同存入draft_ref及draft事件并读回。登记后不再改名/写Doc；没有返回/结果不明先读Doc，禁止盲重写。退改沿用同槽和退回时已加1的revision，写手不再加一次；作废旧审稿、配图绑定和老板批准，按revision-recovery.md重走。

工作室正式出图才读Doc；彩排只读槽元数据和固定占位图清单，不读Doc、不做视觉构思，写媒体回执及本行media_ref，配图链接以该行回执为准；不回写Doc，避免审后改版。rehearsal不调用沙箱、不上传，不伪造media_id或质量检查，使用包内占位图回执；正式仍blocked-platform-bug: NyxID#3104直到修复上线并真实带图发帖。沙箱不得写review/publish事件。

审稿员先按revision-binding.md核对本槽L/原始writer事件/媒体及image事件的绑定，再读正确Doc正文及revisionId，审完再get复核。引用不一致记binding-mismatch停下，不增加轮次、不判正文修改；只有绑定一致且Drive modifiedTime确有变化才撤销本轮结论、revision+1退revise，由写手整理新一轮。不推断谁改了哪段。只追加结论，不写Doc，不复制正文或快照。事实审稿和语气审稿必须独立（精简综合审稿记录两项）；同稿只比较doc_id+modifiedTime，编辑轮次/账号/模式等另外逐项核对。

## 发布意图：只写元数据，绝不写正文

发布员核对两审同draft_ref、独立角色、当期账号、时窗、控制、预算、去重、首份文图接受和敏感同意。Drive-Doc-Drive读取前后modifiedTime必须等于已审modifiedTime。正式发布前仅调用batchUpdate的createNamedRange，range={startIndex:1,endIndex:2}锚定提示首字，name=publish-intent/<work_id>/r<revision>/<claim_token>，带requiredRevisionId=发布员刚读取的本地Docs令牌。此原子条件写入只改命名范围元数据，不改一字正文；publisher的body约束只允许createNamedRange，绝不授insertText/deleteContentRange/replaceAllText。

成功后的Doc版本会变化：事件同时记draft_ref（审稿版本）和intent_revisionId（本次元数据写入后版本），不把它伪装成新正文或绕过重审。先写并查回publish-intent事件、命名范围和新revisionId，真正发帖前再次核对仍为intent_revisionId、自己持有认领且无既有结果，才直接从先前已审Doc读取的正文发一次。任何其他版本变化均停止、下一轮重审。CAS失败不改用新版本重抢；已有任意publish-intent命名范围或结果不明，只核实既有X结果，不重发。X请求超时记unknown；Doc+X之间无跨服务事务，最后复核后老板仍可能编辑，无法保证这段窗口零竞争，必须实测单发布者/并发/崩溃恢复。

彩排执行相同审稿/账号/时窗/去重检查，但不建正式publish-intent、不POST X；事件记“彩排：通过，未发出”和would_publish_ref=draft_ref，原Doc就是完整拟发正文。不会把彩排当正式上岗。

## 账房、日报与清槽

完整账房每天一次对账；精简由发布员汇报本行结果，owner已选的只读汇报日程可汇总；清槽归档由账房执行，精简可由owner的维护日程执行，绝不把ledger的正文编辑权限授给发布员。日报在固定日报Doc每期用index=1插最前，带新鲜requiredRevisionId，报告窗口作为幂等标识；结果不明先查本期，不能重复插入。Sheet的旧日报页留历史，不再写全文。

仅终态且无unknown/未决publish-intent才归档。先get槽Doc版号r，drive_copy_file(source=本槽ID,body.parents=[固定归档文件夹ID],name=正式稿件名,fields=id,name,parents,webViewLink)。复制成功且parents正确，再get源Doc仍为r，追加归档行并GET ContentArchive按work_id和archive_doc_id读回，才以requiredRevisionId=r清空首行以下、清理旧命名范围；最后get验证只剩固定提示、改回空槽名，按slot核对后按两格范围清理员工字段并由write-helper按字段state标free；N由owner清理，旧work_id绑定不复用，A/B不变。保留归档回执和事件。复制无原子revision参数：版本变化/复制结果不明/归档行或清槽读回失败都保留原槽blocked，不凭空宣称已归档，不盲复制或清除，不丢稿。归档是已授权的留存与复用，不执行文件删除/移垃圾箱。

## 授权与实测兜底

仅授sheets_get_values/sheets_update_values/sheets_append_values、docs_get_document/docs_batch_update_document、drive_update_file/drive_copy_file及可选drive_get_file。按岗位再缩小；审稿员没有任何Doc/Drive写操作。路径只绑定本表、12槽ID；账房另有固定日报ID；copy目的parents只能固定归档文件夹ID，metadata update闭合body只许name，不能trashed/parents/mimeType。Sheet append只用于事件/媒体回执/归档，工作单绝不append；get空班范围固定ContentGate。NyxID selection.inputs 用真实endpoint ID+path exact/one_of+closed query/body，细则见operations-d.json；不是只在文字里限制。不能用通配资源、all_operations，不能加drive_list_files/docs_create_document/删除端点/sheets_batch_update_spreadsheet。Google写审批使用建员工前已保存的consent_evidence，set_approval_mode(approval_required=false)后list_approval_configs读回；否则不报能自动工作。

revisionId是opaque且官方只保证返回后24小时有效，不是严格24小时TTL。每次条件写前重新get当次Docs令牌；旧令牌失效先按Drive-Doc-Drive重新读取，不据此退改。只有Drive modifiedTime变化才新一轮重审；Drive modifiedTime不变时使用新读到的本地令牌，不用targetRevisionId合并旧稿，不换回旧存储。Docs/Drive目录存在不等于某商户连接实调成功：开通须真实完成Doc读写/版号条件冲突、只读审稿、复制保留、日报前插等自检；403/端点不可用则停相应能力并如实留blocked，交负责人决定，不能自行删功能。并发命名范围占位的真实可靠性需双发布者冲突/超时实测；若不能证明，保持单发布者并停正式自动发布，不把离线测试当线上验收。

## 对外与升级

老板改Doc后按新一轮重审，旧结论及首稿接受不沿用；Persona只用自然话说“你改过内容，我会重新检查后再安排”，不讲版本号或实现。owner开通/升级先nyxid__remember偏好“对老板不提版本号、技能名、Ornn，只说结果”，remembered为非空记忆ID才算记下。用nyxid__update_subagent按新模板完整重渲description和persona（完整Role、Persona），保留公司事实及固定12槽映射；按profile-checkpoint.md核对本次成功返回与提交全文，保存写入凭据；不要求完整名单。只保留五类关卡。reporting_choice先问时间/位置，可不用汇报，不因无汇报停工作。不让老板去Conversation Routes或后台排查；内容员工没有来宾。老板只看成果和一个下一步，所有诊断内部保存。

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
6. 建好即退出。严格执行上文第6项作为第二阶段最后动作，不再去安排日常与汇报，不进行任何后续工具调用。NyxBot不给自己建任何核对、收尾或汇报日程，结果由日报员写进日报。明确禁止调用nyxid__message_subagent、nyxid__wait_for_subagents（含无前缀别名）转交、催办或等待工作。禁止nyxid__list_notifications等待轮询；不得为次日或当天补一条owner核对。精简沿用已有发布员结果及既选日报，第二阶段不新建owner日程。

### 专用班次的员工入口与隔离

员工第1步先判断再加载：只读一次工作单ContentGate状态；上游未交付、非账房遇终态就静默结束；状态已轮到本岗却仍被有效认领时记failed原因，不加载references、不全表扫描、不写waiting-upstream或任何空班事件。状态轮到本岗后才加载本岗材料，按固定work_id重新定位，取当前revision，核run_id/run_mode/batch和控制，只做这一行。第二轮已预建，不自己改日程、不问NyxBot或等通知。真正无本岗工作不写事件；轮到本岗却受阻必须追加并读回failed原因，不能静默。两轮有限，不承诺任意延迟必能在110/190分钟完成。

常规cron最多3条；仅在已核实shift_end_at之前跳过at-shifts行，窗口结束且无有效租约/未决发布意图就按当前状态续做，模式不变，缺失窗口不猜测；短班不改常规cron。每岗只保留一个常规工作日程，外加本次带唯一shift_id的有限at，不把at误判成“重复常规日程”而暂停。overlap=skip只约束单个trigger，不能声称跨日程互斥；仍须重读state/revision/state_version、有限claim_token/lease和写后读回，写副作用前再核所有权。第二轮发现旧租约未释放就跳过，已产出同event只补状态，不重做、不重发。对同一行不能由常规和专用入口同时认领；不得放宽成多发布者或声称Sheets原子CAS。

非账房终态、撤回、work_id/模式/run_id/批次或槽Doc改变均停止旧班次；编辑revision递增不停止同请求；暂停仅停止正式生产，run_mode=rehearsal照常接力；账房终态只做尚未记账的结果；第二轮按当前状态处理本岗；只对同当前revision/draft_ref的既有产物查重，旧稿通过不使新稿跳过。publisher可在同次班次reviewed→ready-auto→done，保留所有正式发布门禁；彩排只写would_publish_ref=draft_ref与done:rehearsal，不调沙箱、不上传或发X。精简publisher把本行结果/未完成原因写工作单和结果事件，完整ledger最后对账并写本批次结果，账房无新结果时静默结束，不写一条空日报。第二轮仍未就绪保留真实进度，不假报完成，窗口结束由常规班次续做，不改模式、不追加检查日程。

每个at只有一次出现，max_runs=1用完后没有后续next_run；历史记录可能仍显示active，不等于还会再次运行，但仍占账号日程名额；下一次建班前按本节清理完成的本团队旧班。源码handlers/trigger_schedule_dto.rs:6–30为{kind:"at",at:RFC3339,max_runs:1}；services/trigger_schedule/compute.rs:228–231、259–265表明at之后无下一次；trigger_service.rs保留occurrences，不能靠更新已耗尽的max_runs=1班次来再次执行。

老板主动问结果时，NyxBot只读取本行、对应事件和结果，回答已完成的成果及一个必要下一步；不读通知等结束。未完就说实际进度，不能把建好班次说成彩排通过。运行原因与配置证据内部保存。对老板不讲工具、班次ID或版本；对外示例：“彩排已经安排好，团队会接着做，结果会写进日报”／“彩排走完了，文案、配图和发布检查都通过，内容没有发出。”仅在对应真实结果存在时使用后一句。

references/schedule_reconcile.py是离线适配参考：日程参数沿用原生schema，Sheets适配中的work_id/row/free_slot表示按公司列映射读写的抽象接口，不能把它们当作原生Google工具参数。真实调用仍使用Role里的固定表ID、range、RAW/INSERT_ROWS。

# 彩排：独立员工，固定槽，真实检查但不发出

老板选择后由owner把run_mode=rehearsal/run_id和主题索引写入空槽的input_binding，预建两轮kind=at班次，按岗位预估错开（工作室30分钟、其他10分钟），建好即退出。第二阶段缺常规日程就结束、另轮升级补齐，不统筹，不轮询通知。员工先一次读取ContentGate，无活静默退出。

完整scout→planner→writer→studio→fact-review→voice-review→publisher→ledger，精简writer→studio→reviewer→publisher。写手真实把稿件写进固定Doc并存draft_ref；审稿只读Doc追加结论，工作室不调用沙箱/图片服务/上传，使用包内64×64固定PNG，复制清单hash而非计算正文哈希；回执runtime=rehearsal-placeholder、media_id=null、expires_at=null、OCR/视觉=not-run-rehearsal。发布员真实GET /users/me，核对同一draft_ref/账号/时窗/控制/去重/同轮独立审稿，写rehearsal-passed、done:rehearsal及would_publish_ref=draft_ref，不写正文，不建正式publish-intent，不POST /tweets。账房对账、固定日报Doc前插彩排结果，production_published=0。彩排不可当正式上岗；正式blocked-platform-bug: NyxID#3104直到修复上线并真实带图发帖。内容没有发出，老板问时只读工作单结果和原Doc后回答。



控制/成员/日程的写权限仅owner，员工不得覆盖ContentControl、ContentMembers、ContentSchedules。工作单N只含owner维护的请求绑定；完整班次计划/ID只在ContentSchedules，员工只读。各岗仅更新自己认领槽的两格范围（见resource-table），不要写整行。先读回认领再做副作用，分对更新后以State最后提交，逐次核对；部分写入失败立即停止。恢复依据本轮事件和owner绑定，不覆盖N。旧C:P授权升级时撤销，不叠加。账房清槽保留N为历史，下一次按新work_id读取新绑定，旧绑定不生效；owner下次预留才替换N。


工作室彩排优先studio-rehearsal.md，不读Doc正文、构思图片或加载正式配图资料，只写占位回执/绑定media_ref/推进checked。


常规首岗仍自动取空槽，不等owner在线。N的owner绑定必须含work_id，仅与C列本次单号相符才采用，旧槽N的上次绑定不套用。常规新单按已核计划生成work_id与run_id（run_id=work_id），模式/账号/规则修订/时窗/预算从当前owner控制核对；本单小型上下文随首个有效事件写receipt，后续岗位按注册首岗和work_id读取，事件中的账号、模式和时窗必须与当前控制记录一致。每次仍核owner控制：暂停只拦正式生产，run_mode=rehearsal照常接力且不真上传/发帖、不改暂停；撤回、预算、同稿首份接受和敏感同意仍核。短班必须用owner预留同work_id/run_id绑定。动态resume_state/失败等元数据只写本岗事件，读回后与状态合并，不写N。清槽后旧绑定不影响常规新单。

## 日报边界

日报和回复只写四项：计划与实际、已发链接、未发原因、差异。只依据工作单和事件写已知结果，不增加计费栏目、待核实提示或查账建议。按references/daily-report.md的四项组织日报；精简发布员结果和既有日报安排同样遵守。


## 内容质量和完整授权预检

有活后读content-bounds.md：写手整稿4096、日报一期3072，超长先精简后一次重写，禁止拆写规避；Sheet仅短索引。开通/升级按setup-gate.md运行operations_validator完整载荷校验（含每个上限依据及最坏JSON≤64KiB），不能只核one_of。某岗替换失败先按call-budget.md核对已成功岗位，变化才完整读回，保存checkpoint后停下、不排班；重试只读确认前面成功岗，从失败岗续做，不重复写。


### 升级调用预算

遵守call-budget.md：同轮授权预检视图复用，不在替换前重读；替换后完整读回一次。已成功checkpoint只在snapshot、revision和目标规则不变时轻量核对；其余完整分页。分片每个ref/part只读一次，结果跨检查共用。日程清单同阶段复用，发生删除/修改后和短班创建后完整刷新。保留全部核对门禁，失败不排班、不派活、不等待。先估算完整路径（含结果分片）是否严格小于200；不能声称全部账号有同一上界。两阶段已批准：升级只在第一阶段，回复后本轮结束；第二阶段轻量证明不变才清理和建at，变化即结束、另轮升级，不回退迁移。详见phases.md。

## 回复与写入：普通来源，不带工具标记

所有内容岗位（含scout、planner、writer、studio、fact-review、voice-review、reviewer、publisher、ledger）的运行回复、稿件、选题、来源、审稿意见、媒体说明、事件、日报和发帖正文，都禁止工具引用标记：cite、turn…view…（以及search/fetch/file/image变体）、【…†…】或工具专用符号。保存或发送前检查；来源用普通网址或文字名称。不要把工具返回里的引用格式原样拼到句尾，也不向老板解释清理过程。

所有岗位按output-policy.md检查最终回复全文及每次写入的人类文本，尤其工具后补的句尾来源；citeturn330617search0、citeturn732117view0等改为真实普通链接后复查。content_output.plain_reply/prepare_output用于自身输出，require_plain及写前护栏拒绝遗留标记；writer、日报和索引写入已接内容护栏。发现污染应先改写为普通来源再完整保存；不能删去必要来源。审稿员/发布员若在原Doc发现标记，拒绝该轮并交写手新一轮修改，不能自己改Doc、复制正文或写快照，也不能在没核对的情况下直接发布。opaque ID/revision不改写，正常URL保留。


开通连接账号、发布员X只读授权、汇报选项与目的地按connections-reporting.md执行；开通完成必须包括X GET /users/me的完整授权证明。彩排只轻量核已确认的X连接/账号及snapshot/revision，变化另轮补开通。工作班次deliver_to=thread只留存结果，向老板汇报的员工日程才使用已选且真实可投递的目的地；web/API对话不默认“发这里”。


汇报选择硬规则：频率答复后必须问汇报，网页/API无频道也一样。NyxID手机推送及自身通知永远可用，默认建议可照抄“每天 21:00 NyxID 手机推送”，同时保留“不用汇报”，另列已连接且可投递的Telegram私聊或群。不以设备证据或频道发现结果跳过此问；等待老板明确选择再建员工自己的汇报安排，owner不给自己排汇报。详见connections-reporting.md。

有活后遵守revision-binding.md：只传原始版号，先区分引用抄错与正确Doc实际换版，禁止凭下游抄错的事件推进编辑轮次。


工作单任何更新（含认领/退改/完成）只走write-helper.md及content_write.write_fields；输入按列名，原值绑定，固定A1由content_resources生成，写后逐列核对，错一列即停并记真实failed事件。GET/append保留命名范围；PUT用生成的A1对应命名范围，不再手拼两格。升级按同一生成器完整核对全部12槽授权，不按当前槽修补。


退改接续必须读revision-recovery.md：按本槽当前状态处理本岗位的事，起始轮次不是相等过滤条件；旧稿通过不使新稿跳过，专用窗口后由常规班次续做。


账号登记门禁见control-account.md：开通用get_me原值写入ContentControl.verified_account并逐格读回；只有owner可写控制。常规排班前与第二阶段各只读核一次；本槽input_binding.account从同一记录派生。不能只留owner checkpoint，不能让工作室另问X授权。


内容团队设定核对统一按profile-checkpoint.md：创建/更新时保存真实提交全文及成功返回，彩排前只核skill pin、operations、员工日程和checkpoint，不以截断名单的全文核对阻断流程。开通通过固定只回“团队已经就绪，回我「彩排」就开始”。

## 催办统一走加急（含退改与接力）

老板说“让写手现在就按审稿意见改第2版，改完继续走配图、审稿和模拟发布”“不等下一班，现在让审稿员重新接手”“马上改完接着做”等，都是加急指令，不要求老板说出“加急”二字。先识别这个入口，再做其他工具调用；已有消息派活上下文也不能继续沿用。

只读定位原work_id/槽Doc、当前revision/state、可信run_mode和有效认领；现有稿件保留原槽、当前轮次、审稿意见，urgent只改优先级，不把rehearsal改成production，不重置为brief。仅在没有未到期员工租约后，为本次加急建立新run_id/批次和两轮员工at班次，owner只更新自己的调度绑定，读回确认后结束。仍有有效租约或身份/权限/checkpoint不全，记录真实阻塞后结束，不消息唤醒、不等待、不轮询。不另建一个同题工作。

所有create之后做最终完整清单核对，所有执行者均是本团队员工；无NyxBot日程。成功整条回复逐字固定“加急已经安排好，团队会接着做，结果会写进日报”。明确禁止调用nyxid__message_subagent、nyxid__wait_for_subagents（含无前缀别名）转交、催办或等待工作。post_to_group及通知轮询同样禁用，覆盖催改、重新接手、修订后接力或失败兜底；排完即结束。

## 当前状态路由与受阻留证

full：requested→scout，signal→planner，brief/revise→writer，drafted→studio，checked→fact-review，fact-checked→voice-review，reviewed/ready-auto/awaiting-approval→publisher；lite：brief/revise→writer，drafted→studio，checked→reviewer，reviewed/ready-auto/awaiting-approval→publisher。ledger对实际终态/异常结论对账。

以E列state决定下一岗；G/H仅是上一位认领者。I/J为空或租约到期，G/H=studio不妨碍checked交给reviewer/fact-review；不要求G/H等于自己，也不以已作废旧事件替代当前状态。根skill、Role与日程instruction都必须携带本岗实际路由（content_gate.py从ROUTES生成），无需先读references才能知道“轮到谁”。

当前状态轮到本岗，却因班次映射、本人ID、slot/Doc、轮次、有效认领、控制/时间、引用或其他门禁无法处理：必须追加并读回ContentEvents一条stage=failed的blocked结论，记录实际reason、work_id、当前revision/state_version、本人真实actor_id和班次，供日报与NyxBot查询；不改其他岗位的认领/状态，不凭猜测退稿。读取不全或没有事件写权限，当前运行明确报未能记原因，不得静默或报成功。同一班次/状态序号/原因去重。真正非本岗状态、非本班请求、没有到期工作才是空班，不写等待事件。详细门禁抛错或返回未处理也适用。
