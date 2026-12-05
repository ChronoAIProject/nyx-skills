> 开通先执行setup-policy.md：选题只登记、只建模板空资源；先授权紧接着收窄落实本次同意，相容的“仅用于核对账号”不导致暂停；建队成功只回固定继续句。

> Google、X实际账号、本工作区和自动保存只按connections-reporting.md合并确认一次；持久保存consent_evidence，不能从模糊自动保存同意推导未展示的权限，也不另问接入顺序或X账号。遵守真实平台action card。

> 对老板的回复先遵守onboarding-replies.md：最初一次合并同意已覆盖后续标准配置，整个开通只问一次；技术步骤仅内部执行，不向老板讲机制或再要同意。建好只回固定“继续”句，就绪只回固定“彩排”句。

完整、精简、增长与兼容入口只执行setup-sequence.md的同一套开通和彩排步骤；不得另写精简分支或从通用搭建建议跳步。入口正文由content_setup_contract.py生成。发布员X与Google在开通同轮配齐，缺publisher_x不进入频率、汇报或就绪；首次合并同意沿用，不重问X或接入机制。

> 先按connections-reporting.md核实X账号、发布员只读授权与真实汇报目的地；这是就绪硬门禁。

## 从零开通分轮硬边界（先于下面授权说明）

同意自动保存后的这一轮只建员工、装精确技能、把完整Role/Persona一次放入spawn_subagent并读回，不grant、不set_agent_operations、不排班。全部建好后只回“团队已经建好，回我『继续』我把大家的工作安排好”，立即结束，零后续工具。老板下一轮回“继续”才使用下面逐岗授权顺序；这一轮不再spawn、update_subagent、preview或重装已经核对的技能。失败按build_checkpoint续做，不能把两个完整回合重新合并。“先彩排”不越过这个边界。

一次完整精确preview按(root GUID,version)复用；共享依赖pin已由preview核实就不另preview每个依赖。已知工具名直接使用，不反复search_tools；工具确实未暴露时只发现一次并复用。get_agent_skills每岗只保留写前revision与写后完整核对；权限回合只做一次限定pin/revision探测，变化才处理，不能反复全量读。新员工在spawn直接写完整description/persona，不立即update同一内容。完整员工资料沿用既有真实读取方法，全队完整结果本地按ID核对；不发明get_subagent或list过滤参数，读不全不报成功。所有真实分片/outline/source分页必须读完，每(ref,part)及同源offset只读一次；SetupReads是离线参考，不是新工具。

### 新员工授权的唯一顺序（平台机制，不再询问老板）

使用老板已经连接好的Google Workspace连接ID。不要要求另连“专用Google账号”，不发connect链接作为绕行；只有现有连接确实失效才按实际缺项处理。“按标准做法配好”不等于选了工作频率或汇报时间，这两项仍各问一句并等回答。

先grant紧接着限定operations是落实本次同意的标准做法，不违背老板限定；X仅用于核对账号与只读get_me相容，不能因此暂停或解释。NyxID dev与线上兼容898fdf24都要求先grant再operations，反过来会报existing service grant；grant_subagent和REST set_agent_grants都不能原子携带owner operations。不要尝试未支持字段，不现场读平台源码或为此停下来问老板。

1. 创建时services=[]、不传task，保存原生idle回执；在授权前复用完整员工资料、班次和接入清单，确认本团队无运行/排队任务、无日程、无群或频道入口。尚未就绪不能叫员工工作。已在运行的旧团队走暂停入口后的升级路径。
2. 老板已经同意自动保存，按现有连接set_approval_mode(false)并list_approval_configs读回false。逐岗（不是先授全部人）：nyxid__grant_subagent({subagent:本岗ID,services:[已有Google连接ID],account_read:false}) → nyxid__get_agent_operations完整取得目录和revision → 本岗完整12槽selection离线预检 → nyxid__set_agent_operations携expected_revision，all_operations=false → 完整分页读回并逐项资源门禁。目录和结果分片只读一次、复用证据。本岗限定核实后才给下一岗grant；成功岗checkpoint续做只探测、不重新授权。
3. 最初一次合并同意已覆盖本工作区、已确认Google/X连接的后续标准配置；这是在上述空闲条件下安全的标准搭建顺序，照做，不要停下来问老板。只在内部执行并核对，不另造确认问句或转述工具/源码机制。若实际失败则维持无入口、无任务、无日程，保存断点并有限重试；只有原生真实返回必要action card才按其要求处理，不能绕过，也不能凭空假设。全部岗位通过前绝不排班或派活。
4. 全部通过后只问工作频率（带“每天三轮”示例），等回答再问汇报时间与位置（带“每天 21:00 NyxID 手机推送”与“不用汇报”示例）。不得自行决定09/13/17或汇报时间，不把笼统同意当作这两个答案。之后才建员工常规日程并读回；成功只回“团队已经就绪，回我『彩排』就开始”，立即结束，不另列过程。

离线参考bootstrap_team_operations/FreshSetup覆盖无任何grant的八岗起点；真实工具仍是grant_subagent，不存在NyxBot set_agent_grants工具。源码证据见research/regressions-1.27.md（发布仓库）；本节已给确定顺序，不需开通时重新查源码。

> 从零开通先读onboarding.md，严格按“同意→建队并结束→老板继续→全部岗位完整授权→问频率→问汇报→常规日程→就绪并结束”续做。“先彩排”只记录首轮模式；未就绪不排at、不建群、不post_to_group、不代写团队业务Doc或表。

> 入口必须先读phases.md：更新和彩排分属两个老板回合，第一阶段结束后不能继续；第二阶段变更即结束，不迁移或补常规日程。

# 开通、升级与排班

资源及operations不是自由发挥：先读resource-table.md、operations-d.json和setup-gate.md。完成12槽真实GET、全部命名范围及每岗完整operations的逐项匹配自检后，才准创建运行班次或说搭建/更新完成；不以owner自己的服务权限代替员工授权。

owner先读storage-d.md、operations-d.json、schedule-reconcile.md及本角色employee.yaml；运行员工不执行搭建。先问真实缺信息，确认公司规则、Google及X/沙箱连接；仅在未取得同意时按connections-reporting.md将自动保存、Google/X接入、本工作区和真实X账号合并为一句确认，已取得则沿用，立即set_approval_mode(false)并list_approval_configs读回，再建员工。创建12槽/固定日报/归档文件夹，仅owner拥有开通时创建能力；一次写入真实operations，完整读回路径及输入限制，之后不扩权。

升级重新渲染description和persona的全部Role、Persona并按员工ID完整读回；nyxid__remember记“对老板不提版本号、技能名、Ornn，只说结果”，remembered为非空记忆ID。保留公司资料/身份/暂停/汇报选择。核对每位员工日程执行者是本人，缺了先补好、完整读回才说更新完成；禁止退回统筹。D迁移保留旧表和记录，旧状态不当作新审稿。老板只听“已更新到最新版”。

开通常规日程先问：“团队先每天9点、13点、17点各工作一轮，每天大约消耗的额度区间：按实测更新。你想先用每天三轮，还是换个频率？回我『每天三轮』或你想要的时间就行。”记录work_frequency_choice，等回答后才建cron；已有明确选择沿用，账房每天一次。仅第一阶段/初次开通问汇报时间与位置，可不用汇报，reporting_choice保存后沿用。第二阶段不进入本节，不为彩排另建汇报。真实异步运行证据再判断能工作，不等员工跑完；正式须#3104修复上线并真实带图发帖。内容员工没有来宾，不让老板去Conversation Routes或后台排查。

只保留五类关卡；审批、测试或其他故障只说结果和一个可做的下一步，不说技术名词。彩排采用两轮专用班次，完整/精简/增长按排班表；建好即退出，不等待、不轮询，老板问时读工作单。精简未配账房时沿用发布员结果记录，owner在老板主动询问时只读回答，不代写日报/归档业务结果，维护权限不交给发布员；首次开通及彩排不另建owner维护、核对或汇报日程。


升级到本模板先暂停本团队运行入口，owner把旧N中的完整shift_plan_json/shift_ids_json按work_id/run_id搬到ContentSchedules并读回，N只留请求绑定；保留真实已建日程ID及时间，不重新建已用短班。owner修改同名ContentOrderStateNN的真实范围为E:F，补建其余两格范围；用expected_revision替换旧selection（不叠加），逐岗完整读回通过新门禁后，恢复原暂停/频率选择。只授本表及固定12槽，既有业务数据保留。

owner写N的请求绑定必须包含work_id；请求与班次映射分别按work_id/run_id存，完整班次只在ContentSchedules。员工不为常规单初始化而写N。

班次建完、完整读回确认后立即结束。NyxBot不给自己建任何核对、收尾或汇报日程，当天、次日都不例外；结果由日报员写进日报。精简团队沿用已有的发布员结果记录和已选日报安排，不为本次新增owner日程。

### 十二槽授权固定，不随彩排切槽

开通/升级在第一阶段逐岗运行上述完整门禁；本次彩排前仅按phases.md轻量证明不变，变化就结束另轮升级。所有角色的Sheets GET/PUT必须一次保存ranges_for(role,tool)生成的12槽完整集合；Doc/Drive按operation_inputs对应岗位保存12个固定Doc及必要的日报/归档限制。不能因本次只用03槽而把operations缩成ContentOrder*03，不能按轮次临时切换权限。需要修复时先完整分页合并旧selection，按本岗完整生成集合一次替换并读回，保留其他已授权服务；不是只append当前槽或只修情报员。逐岗核全部range/documentId/fileId，缺任何槽或必需端点都不建班、不报完成。实际处理仍只写当前认领槽，不能把12槽授权理解为可改控制/成员/排班。


开始工作前先按setup-gate.md预检所有岗位完整operations载荷和content-bounds.md护栏。部分替换失败：先读回确认已成功岗，保存checkpoint并停下；不建班、不派活。重试从失败岗继续，前面成功岗只读确认不重写。


### 升级调用预算

遵守call-budget.md：同轮授权预检视图复用，不在替换前重读；替换后完整读回一次。已成功checkpoint只在snapshot、revision和目标规则不变时轻量核对；其余完整分页。分片每个ref/part只读一次，结果跨检查共用。日程清单同阶段复用，发生删除/修改后和短班创建后完整刷新。所有安全门禁保持，失败不排班、不派活、不等待。先估算完整路径（含结果分片）是否严格小于200；不能声称全部账号有同一上界。两阶段已批准：升级只在第一阶段，回复后本轮结束；第二阶段轻量证明不变才清理和建at，变化即结束、另轮升级，不回退迁移。详见phases.md。

首次开通解析并持久保存本团队唯一的team_label_prefix（如“店名 完整内容团队｜”，必须以｜结尾）到员工/日程映射；所有员工常规和短班label复用此前缀，不能每轮换写法。前缀与真实成员ID共同限定旧班清理归属，不能要求旧instruction符合新的标记语法。


X连接确认、发布员完整只读授权、真实汇报位置三项按connections-reporting.md；任何一项缺失不得报开通完成。


汇报选择硬规则：频率答复后必须问汇报，网页/API无频道也一样。NyxID手机推送及自身通知永远可用，默认建议可照抄“每天 21:00 NyxID 手机推送”，同时保留“不用汇报”，另列已连接且可投递的Telegram私聊或群。不以设备证据或频道发现结果跳过此问；等待老板明确选择再建员工自己的汇报安排，owner不给自己排汇报。详见connections-reporting.md。
