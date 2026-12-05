> 开通先执行setup-policy.md：选题只登记、只建模板空资源；先授权紧接着收窄落实本次同意，相容的“仅用于核对账号”不导致暂停；建队成功只回固定继续句。

> 同稿门禁统一以revision-binding.md为准：跨岗位只比较draft_ref.drive_version；Docs revisionId仅当次条件写，不能用令牌不同判改稿。全部岗位获得固定槽Drive只读元数据端点，彩排发布不写Doc。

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

# 开通完成前：只读门禁自检

必须先完成本节，才能建运行班次或报告搭建完成；适用于从零开通、升级、迁移和补建。不能把彩排单只用槽01当作授权只要槽01。

1. owner建齐12个固定槽、日报Doc及归档目录。按resource-table.json生成全部命名范围（115个），用owner的sheets_batch_update_spreadsheet开通时一次addNamedRange；此端点不授员工。已有同名先核对真实GridRange，不新建重复或猜测别名，不覆盖旧商户资料。固定工作单A/B读回必须12行、12个不同Doc ID。逐个docs_get_document(fields=documentId,title,revisionId)确认12个都存在且可读；核对固定日报与归档目录身份和位置。缺一个都不能完成。
2. 用operations-d.json中本岗位rulesByRole及已解析真实资源，按目录实际endpoint ID构造set_agent_operations.selection；不是只写文字operation_intent。写手必须有12槽Docs读写及Drive改名；发布员必须有12槽Docs读及仅createNamedRange条件写；账房必须有12槽及日报Doc读写、12槽Drive改名/复制、本表状态写/事件归档追加。审稿员没有Doc写权限。全部resourceId和query/body限制保持精确，不用all_operations或通配符修复。
3. 898fdf24没有“用指定员工身份试调任意服务”的NyxBot工具；get_agent_operations只是读授权，不能冒充执行。采用用户批准的回读模拟路径：nyxid__get_agent_operations({subagent:该员工真实ID,service_id:实际连接ID,limit:50})，按next_cursor翻页到complete=true，收集endpoint_ids/inputs/operations和revision；scope变化重头读，缺页/截断不算完整。将已选endpoint ID映射成操作名；不能把operations目录里的所有可选端点当已授。按content_resources.check_coverage遍历runtime_calls的每个range/documentId/fileId及query/body，确认均被真实保存的规则匹配且规则与生成值一致。原生query形状必须正确。故意把ContentGate改成ContentGate!A2:K13应失败；漏槽12、漏Drive、漏发布占位均失败。
4. owner只读sheets_get_spreadsheet元数据，核对115个命名范围的名称、分页、列边界和槽行完全一致。ContentEvents/ContentMedia/ContentArchive三处日志可省略endRowIndex，也可返回对应分页当前gridProperties.rowCount；后一种必须与同一次元数据读回的rowCount相等，不能是少一行的固定截断。允许省略零起点。不要反复updateNamedRange要求Google省略行尾，不改保护规则、不删除重建旧范围；再用ContentGate实际GET一次，核对12槽；把共享的真实Doc GET结果、migrate_team_operations返回的operationsEvidence[员工ID].rules及命名范围传content_resources.verify_setup；只接受本次完整验证或live snapshot一致后输出的证据，不直接拿提交值当已授，verify_setup为纯本地匹配不再调工具，所有岗位passed后内部保存setup-gate结果。owner自己的读取只证明资源存在，employeeAuthorizationMode记operations-readback-simulation，不伪造员工已成功调工具或写入。任何一岗失败，禁止运行日程/短班并不报开通或更新完成，修好后重检；只对老板说结果及一件可做的下一步。不要让老板去后台排查。

本节只读核对不能代替Doc条件写、并发发布占位和归档的实际运行验收。权限不全不删功能、不降成单稿/只读团队，保留blocked交负责人决定。使用resource-table.md及operations-d.json，不手写另一组命名范围或参数。

5. 负向门禁：每岗PUT/POST必须拒绝ContentControl、ContentMembers、ContentSchedules、任意A1别名及旧C:P跨度。可写命名范围真实坐标不得触及控制页、A/B、N；PUT body至多一行两格。readback必须等于生成规则。班次映射只在owner可写ContentSchedules，员工Role及日程写明只读。升级撤掉旧宽规则再读回，不叠加。

### 十二槽授权固定，不随彩排切槽

开通/升级在第一阶段逐岗运行上述完整门禁；本次彩排前仅按phases.md轻量证明不变，变化就结束另轮升级。所有角色的Sheets GET/PUT必须一次保存ranges_for(role,tool)生成的12槽完整集合；Doc/Drive按operation_inputs对应岗位保存12个固定Doc及必要的日报/归档限制。不能因本次只用03槽而把operations缩成ContentOrder*03，不能按轮次临时切换权限。需要修复时先完整分页合并旧selection，按本岗完整生成集合一次替换并读回，保留其他已授权服务；不是只append当前槽或只修情报员。逐岗核全部range/documentId/fileId，缺任何槽或必需端点都不建班、不报完成。实际处理仍只写当前认领槽，不能把12槽授权理解为可改控制/成员/排班。

### 范围预算与完整迁移

只用content_resources.ranges_for生成：GET读取ContentGate、必要控制/日志和12个ContentOrderNN整槽；不再GET Tail/Identity/State/Claim/Lease/Attempts/Refs/Outcome分段名。所有写后核对、租约/认领核对都GET ContentOrderNN整槽，并保留input_binding，PUT仍分两格、State最后提交，不合并宽写。GET每岗18值（账房19），PUT84，append按岗位1–2；每个exact是单个值，每个one_of最多90（NyxID原生100，预留10），documentId/fileId等所有规则也递归核对。不可重复endpoint或拆成无输入限制的显式rules绕过上限。

升级先暂停本团队运行入口，按call-budget.md读取或轻量核对各员工本Google连接的完整旧selection和revision，复用本轮证据。用migrate_operations按rulesByRole生成12槽完整集合，一次set_agent_operations(selection.expected_revision=刚读revision,all_operations=false,endpoint_ids=本岗全部必需端点,rules=[],inputs=完整生成值)替换；不与旧值取并集，不按当前03槽修补，不只修情报员。其他服务不动，旧Doc和业务记录不动。完整分页读回必须逐项等于生成值，包括全部range/documentId/fileId/query/body，并核对新revision；缺端点先补齐目录发现再整组提交，截断、冲突、部分保存或缺槽均不建班、不报完成。所有员工通过verify_setup后才恢复入口和安排班次。已记录的自动保存同意直接沿用，不再请求授权同意。

日志门禁只读同一次sheets_get_spreadsheet的namedRanges及sheets.properties(sheetId,title,gridProperties(rowCount))，将标题→rowCount传verify_setup.sheet_row_counts。三处日志仅限本表对应分页A:R/A:O/A:D，追加仍RAW+INSERT_ROWS一行，追加后用同名范围GET按事件ID核对；不把返回updatedRange改作员工调用路径。已有有限行尾只要等于当前整页就是合法，不为表示差异写Google；短于整页、错页、错列或重复名必须拒绝，不以保护规则或网络问题猜测通过。


### 完整载荷离线预检与失败续做（必须）

先读operations-validation.md、operations-limits.json和content-bounds.md。不是只看one_of值数：开通和升级时，逐岗用operations_validator.build_payload把实际员工ID、连接ID、当前revision、完整目录endpoint ID、12槽/日报/归档真实ID填成完整nyxid__set_agent_operations参数。以全部path/query/body和逐字段依据运行validate_payload；9岗模板（完整8岗+精简reviewer）的开通/升级离线样本均须通过。新增其他服务的selection也须用同一校验器检查；已有其他服务不重写。当前真实grant/维护权/服务可用性/contract_digest与owner确认仍由NyxID核实，离线通过不冒充已授权。

已有服务grant的升级使用content_resources.migrate_team_operations：先为全部成员预检完整载荷，再按序逐岗替换；从零开通按本节最前的bootstrap顺序逐岗grant后立即限定。每岗需要替换时成功后完整分页读回一次，逐项核对并保存内部checkpoint；无需替换时复用本次完整核对。某岗拒绝、冲突、结果不明或读回失败，先按call-budget.md核对前面已经成功岗位的snapshot/revision；变化才完整读回，然后停下，保持入口暂停，不排任何班次、不派活、不等待员工、不报告更新完成。重试先只读确认checkpoint的成功岗位，不重复set；从失败那一岗继续。失败岗若实际已经保存但响应丢失，重读等于目标就视为已完成，不盲目再写；所有人通过verify_setup才能继续。对老板只说结果和一个能做的动作，不讲规则、字符上限或内部错误。


### 调用预算与证据复用

升级先读call-budget.md。全部旧载荷完整预检一次，替换复用它并携带expected_revision；替换后完整读回一次；同份结果直接用于所有门禁，不逐检查重读。已成功checkpoint必须含完整核对后保存的snapshot/revision/目标规则程序指纹；三者不变才用limit=1轻量核对，旧passed-only或任何变化必须完整分页。共享已解码结果；read_tool_result每个ref/part只读一次，不重取首片、不重放源写入。profile/Persona和精确pin仍完整核对，不因预算跳过。预算只按平台单次执行上限，估算须严格小于200，实际页/片/清理数量必须计入；两阶段已批准：升级只在第一阶段，回复后本轮结束；第二阶段轻量证明不变才清理和建at，变化即结束、另轮升级，不回退迁移。详见phases.md。


X连接确认、发布员完整只读授权、真实汇报位置三项按connections-reporting.md；任何一项缺失不得报开通完成。


汇报选择硬规则：频率答复后必须问汇报，网页/API无频道也一样。NyxID手机推送及自身通知永远可用，默认建议可照抄“每天 21:00 NyxID 手机推送”，同时保留“不用汇报”，另列已连接且可投递的Telegram私聊或群。不以设备证据或频道发现结果跳过此问；等待老板明确选择再建员工自己的汇报安排，owner不给自己排汇报。详见connections-reporting.md。


工作单任何更新（含认领/退改/完成）只走write-helper.md及content_write.write_fields；输入按列名，原值绑定，固定A1由content_resources生成，写后逐列核对，错一列即停并记真实failed事件。GET/append保留命名范围；PUT用生成的A1对应命名范围，不再手拼两格。升级按同一生成器完整核对全部12槽授权，不按当前槽修补。
