> Role/Persona采用profile-checkpoint.md的写入凭据门禁；内容团队不沿用通用完整名单核对。彩排只核pin、operations、日程及checkpoint，名单截断不拦就绪。

> 开通先执行setup-policy.md：选题只登记、只建模板空资源；逐岗提交完整载荷并读回核对；建队成功只回固定接账号句。

> 第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。按connections-reporting.md记录实际账号、工作区及consent_evidence。

> 对老板的回复按onboarding-replies.md使用本阶段固定句；建好回接账号句，就绪回“彩排”句。

完整、精简、增长与兼容入口只执行setup-sequence.md的同一套开通和彩排步骤；不得另写精简分支或从通用搭建建议跳步。入口正文由content_setup_contract.py生成。发布员X与Google在开通同轮配齐，缺publisher_x保持production暂停，Google与内部彩排继续；同意记录按当前setup_stage沿用。

> 先按connections-reporting.md核实Google及真实汇报目的地；X状态单独保存，失效不撤销Google。

## 从零开通分轮硬边界（先于下面授权说明）

同意自动保存后的这一轮只建员工、装精确技能、把完整Role/Persona一次放入spawn_subagent，按profile-checkpoint.md核对成功返回与提交全文并保存凭据，不grant、不set_agent_operations、不排班。全部建好后只回“团队已经建好了，回我『把账号接给团队』，大家就开始干活。”，立即结束，零后续工具。老板下一轮回“把账号接给团队”才使用下面逐岗授权顺序；这一轮不再spawn、update_subagent、preview或重装已经核对的技能。失败按build_checkpoint续做，不能把两个完整回合重新合并。“先彩排”不越过这个边界。

一次完整精确preview按(root GUID,version)复用；共享依赖pin已由preview核实就不另preview每个依赖。已知工具名直接使用，不反复search_tools；工具确实未暴露时只发现一次并复用。get_agent_skills每岗只保留写前revision与写后完整核对；权限回合只做一次限定pin/revision探测，变化才处理，不能反复全量读。新员工在spawn直接写完整description/persona，不立即update同一内容。Role/Persona只核本次创建/更新返回与提交全文，保存真实ID/工具返回/精确pin绑定；无需读取完整员工名单，不发明get_agent/get_subagent或list过滤参数。所有真实分片/outline/source分页必须读完，每(ref,part)及同源offset只读一次；SetupReads是离线参考，不是新工具。

### 新员工服务配置步骤

第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。

1. 核对已保存的建队同意及账号接入同意。读取已有Google连接、已保存的X账号记录及build_checkpoint。核对员工services=[]、idle、无排队任务、无日程和频道入口；保存真实员工ID与精确pin。已有运行团队走升级入口。
2. 按现有连接set_approval_mode(false)，用list_approval_configs核对false。按部署表逐岗执行以下顺序，本岗通过后处理下一岗。
3. nyxid__grant_subagent({subagent:本岗ID,services:[已有Google连接ID],account_read:false})。随后get_agent_operations取完整目录/revision；用operations-d.json的rulesByRole填入真实员工、连接、12槽/日报/归档ID及目录endpoint ID，运行完整载荷预检。
4. nyxid__set_agent_operations({subagent:本岗ID,service_id:已有Google连接ID,selection:{expected_revision:刚读revision,all_operations:false,endpoint_ids:本岗完整端点集合,rules:[],inputs:本岗完整生成规则}})。
5. 完整分页读回到complete=true，逐项比较全部endpoint_ids、inputs、range、documentId、fileId、query/body和新revision；运行check_coverage及verify_setup，保存原生证据和本岗checkpoint，再处理下一岗。每个结果页/分片读一次并共享。
6. **Google 完成屏障**：先完成全部岗位的 Google grant、完整 operations 载荷、分页读回和 checkpoint；保存完整 Google 成功集合后，才能进入下一步。Google 已通过的岗位不因后面的 X 步骤失败而撤销或重做。
7. Google 屏障通过后，才用get_me实时核验已记录X账号；连接失效保留Google成功集合并停在发布员X待办。核验通过再按connections-reporting.md配置X连接：grant_subagent→GET /users/me的完整selection→set_agent_operations→完整读回，核对账号并保存publisher_x。用content_control.persist_x_account将get_me原始service_id/id/username写入ContentControl的verified_account，按CONTROL_COLUMNS生成位置并读回；各岗从同一记录派生账号。X失败时保留Google checkpoint，停在当前岗位；重试只从X步骤继续，不重做Google。
8. 真实拒绝、revision冲突、缺项、结果不明或读回失败：核对此前成功岗位，保存失败断点并结束；重试从失败岗续做。真实action card按返回执行。Google全员通过后进入频率和汇报选择；X单独待恢复，再创建员工常规日程。

bootstrap_team_operations/FreshSetup是离线参考，真实服务配置使用上述原生工具。

> 从零开通先读onboarding.md，严格按“同意→建队并结束→老板明确接账号→全部岗位完整授权→问频率→问汇报→常规日程→就绪并结束”续做。“先彩排”只记录首轮模式；未就绪不排at、不建群、不post_to_group、不代写团队业务Doc或表。

> 入口必须先读phases.md：更新和彩排分属两个老板回合，第一阶段结束后不能继续；第二阶段变更即结束，不迁移或补常规日程。

# 开通、升级与排班

资源及operations不是自由发挥：先读resource-table.md、operations-d.json和setup-gate.md。完成12槽真实GET、全部命名范围及每岗完整operations的逐项匹配自检后，才准创建运行班次或说搭建/更新完成；不以owner自己的服务权限代替员工授权。

owner先读storage-d.md、operations-d.json、schedule-reconcile.md及本角色employee.yaml；运行员工不执行搭建。先问真实缺信息，读取公司规则及已有Google、X/沙箱连接；用get_me记录X实际账号；未取得组队同意时按connections-reporting.md使用固定自动保存问句，已取得则沿用，立即set_approval_mode(false)并list_approval_configs读回，再建员工。创建12槽/固定日报/归档文件夹，仅owner拥有开通时创建能力；一次写入真实operations，完整读回路径及输入限制，之后不扩权。

升级重新渲染description和persona的全部Role、Persona，按profile-checkpoint.md核对本次update_subagent成功返回并保存写入凭据；nyxid__remember记“对老板不提版本号、技能名、Ornn，只说结果”，remembered为非空记忆ID。保留公司资料/身份/暂停/汇报选择。核对每位员工日程执行者是本人，缺了先补好、完整读回才说更新完成；禁止退回统筹。D迁移保留旧表和记录，旧状态不当作新审稿。老板只听“已更新到最新版”。

开通常规日程先问：“团队先每天9点、13点、17点各工作一轮，每天大约消耗的额度区间：按实测更新。你想先用每天三轮，还是换个频率？回我『每天三轮』或你想要的时间就行。”记录work_frequency_choice，等回答后才建cron；已有明确选择沿用，账房每天一次。仅第一阶段/初次开通问汇报时间与位置，可不用汇报，reporting_choice保存后沿用。第二阶段不进入本节，不为彩排另建汇报。真实异步运行证据再判断能工作，不等员工跑完；正式须托管媒体服务可用性修复上线并真实带图发帖。内容员工没有来宾，不让老板去Conversation Routes或后台排查。

只保留五类关卡；审批、测试或其他故障只说结果和一个可做的下一步，不说技术名词。彩排采用两轮专用班次，完整/精简/增长按排班表；建好即退出，不等待、不轮询，老板问时读工作单。精简未配账房时沿用发布员结果记录，owner在老板主动询问时只读回答，不代写日报/归档业务结果，维护权限不交给发布员；首次开通及彩排不另建owner维护、核对或汇报日程。


升级到本模板先暂停本团队运行入口，owner把旧N中的完整shift_plan_json/shift_ids_json按work_id/run_id搬到ContentSchedules并读回，N只留请求绑定；保留真实已建日程ID及时间，不重新建已用短班。owner修改同名ContentOrderStateNN的真实范围为E:F，补建其余两格范围；用expected_revision替换旧selection（不叠加），逐岗完整读回通过新门禁后，恢复原暂停/频率选择。只授本表及固定12槽，既有业务数据保留。

owner写N的请求绑定必须包含work_id；请求与班次映射分别按work_id/run_id存，完整班次只在ContentSchedules。员工不为常规单初始化而写N。

班次建完、完整读回确认后立即结束。NyxBot不给自己建任何核对、收尾或汇报日程，当天、次日都不例外；结果由日报员写进日报。精简团队沿用已有的发布员结果记录和已选日报安排，不为本次新增owner日程。

### 十二槽授权固定，不随彩排切槽

开通/升级在第一阶段逐岗运行上述完整门禁；本次彩排前仅按phases.md轻量证明不变，变化就结束另轮升级。所有角色的Sheets GET/PUT必须一次保存ranges_for(role,tool)生成的12槽完整集合；Doc/Drive按operation_inputs对应岗位保存12个固定Doc及必要的日报/归档限制。不能因本次只用03槽而把operations缩成ContentOrder*03，不能按轮次临时切换权限。需要修复时先完整分页合并旧selection，按本岗完整生成集合一次替换并读回，保留其他已授权服务；不是只append当前槽或只修情报员。逐岗核全部range/documentId/fileId，缺任何槽或必需端点都不建班、不报完成。实际处理仍只写当前认领槽，不能把12槽授权理解为可改控制/成员/排班。


开始工作前先按setup-gate.md预检所有岗位完整operations载荷和content-bounds.md护栏。部分替换失败：先读回确认已成功岗，保存checkpoint并停下；不建班、不派活。重试从失败岗继续，前面成功岗只读确认不重写。


### 升级调用预算

遵守call-budget.md：同轮授权预检视图复用，不在替换前重读；替换后完整读回一次。已成功checkpoint只在snapshot、revision和目标规则不变时轻量核对；其余完整分页。分片每个ref/part只读一次，结果跨检查共用。日程清单同阶段复用，发生删除/修改后和短班创建后完整刷新。保留全部核对门禁，失败不排班、不派活、不等待。先估算完整路径（含结果分片）是否严格小于200；不能声称全部账号有同一上界。两阶段已批准：升级只在第一阶段，回复后本轮结束；第二阶段轻量证明不变才清理和建at，变化即结束、另轮升级，不回退迁移。详见phases.md。

首次开通解析并持久保存本团队唯一的team_label_prefix（如“店名 完整内容团队｜”，必须以｜结尾）到员工/日程映射；所有员工常规和短班label复用此前缀，不能每轮换写法。前缀与真实成员ID共同限定旧班清理归属，不能要求旧instruction符合新的标记语法。


X连接状态与真实汇报位置按connections-reporting.md保存；X待恢复不阻止其他配置。


汇报选择硬规则：频率答复后必须问汇报，网页/API无频道也一样。NyxID手机推送及自身通知永远可用，默认建议可照抄“每天 21:00 NyxID 手机推送”，同时保留“不用汇报”，另列已连接且可投递的Telegram私聊或群。不以设备证据或频道发现结果跳过此问；等待老板明确选择再建员工自己的汇报安排，owner不给自己排汇报。详见connections-reporting.md。


账号登记门禁见control-account.md：开通用get_me原值写入ContentControl.verified_account并逐格读回；只有owner可写控制。常规排班前与第二阶段各只读核一次；本槽input_binding.account从同一记录派生。不能只留owner checkpoint，不能让工作室另问X授权。

配方资源按perf-recipe.md、resource-table.json及work-orders.json同源建好：内容配方、表现收数及配方计算页；ContentGate、A:P与12槽不移动，公式页只由owner初始化。新开通在工作区初始化回合做；已有团队先独立资源迁移回合（含分片/重试不超200）保存checkpoint再结束，下一回合做现有升级；不把额外公式写塞进升级授权轮。各员工只按生成规则新增本岗配方只读，复盘员写权单独配置，不给任何人排班表写权。

第二代四岗集成以role-setup.md为优先。X不可用只停X相关，不停Google或内部彩排；核实的账号可留作identity但status=unavailable，不伪造get_me成功。Google配置用workspace_operations.py的content_rules合并固定档案/知识/FAQ只读，写权限仍原槽不变。公司档案必须按workspace-v2同一份建立且填实际resource_bindings，不能只保留owner记忆。
