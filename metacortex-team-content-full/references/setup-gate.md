> Role/Persona采用profile-checkpoint.md的写入凭据门禁；内容团队不沿用通用完整名单核对。彩排只核pin、operations、日程及checkpoint，名单截断不拦就绪。

> 开通先执行setup-policy.md：选题只登记、只建模板空资源；逐岗提交完整载荷并读回核对；建队成功只回固定接账号句。

> 同稿门禁统一以revision-binding.md为准：跨岗位只比较draft_ref.modifiedTime；Docs revisionId仅当次条件写，不能用令牌不同判改稿。全部岗位获得固定槽Drive只读元数据端点，彩排发布不写Doc。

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

只用content_resources.ranges_for生成：GET读取ContentGate、必要控制/日志和12个ContentOrderNN整槽；不再GET Tail/Identity/State/Claim/Lease/Attempts/Refs/Outcome分段名。所有写后核对、租约/认领核对都GET ContentOrderNN整槽，并保留input_binding，PUT仍分两格、State最后提交，不合并宽写。GET每岗18值（账房19），PUT84，append按岗位1–2；每个exact是单个值，每个one_of最多100（NyxID原生上限），documentId/fileId等所有规则也递归核对。不可重复endpoint或拆成无输入限制的显式rules绕过上限。

升级先暂停本团队运行入口，按call-budget.md读取或轻量核对各员工本Google连接的完整旧selection和revision，复用本轮证据。用migrate_operations按rulesByRole生成12槽完整集合，一次set_agent_operations(selection.expected_revision=刚读revision,all_operations=false,endpoint_ids=本岗全部必需端点,rules=[],inputs=完整生成值)替换；不与旧值取并集，不按当前03槽修补，不只修情报员。其他服务不动，旧Doc和业务记录不动。完整分页读回必须逐项等于生成值，包括全部range/documentId/fileId/query/body，并核对新revision；缺端点先补齐目录发现再整组提交，截断、冲突、部分保存或缺槽均不建班、不报完成。所有员工通过verify_setup后才恢复入口和安排班次。按已保存consent_evidence继续本阶段配置。

日志门禁只读同一次sheets_get_spreadsheet的namedRanges及sheets.properties(sheetId,title,gridProperties(rowCount))，将标题→rowCount传verify_setup.sheet_row_counts。三处日志仅限本表对应分页A:R/A:O/A:D，追加仍RAW+INSERT_ROWS一行，追加后用同名范围GET按事件ID核对；不把返回updatedRange改作员工调用路径。已有有限行尾只要等于当前整页就是合法，不为表示差异写Google；短于整页、错页、错列或重复名必须拒绝，不以保护规则或网络问题猜测通过。


### 完整载荷离线预检与失败续做（必须）

先读operations-validation.md、operations-limits.json和content-bounds.md。不是只看one_of值数：开通和升级时，逐岗用operations_validator.build_payload把实际员工ID、连接ID、当前revision、完整目录endpoint ID、12槽/日报/归档真实ID填成完整nyxid__set_agent_operations参数。以全部path/query/body和逐字段依据运行validate_payload；9岗模板（完整8岗+精简reviewer）的开通/升级离线样本均须通过。新增其他服务的selection也须用同一校验器检查；已有其他服务不重写。当前真实grant/维护权/服务可用性/contract_digest与owner确认仍由NyxID核实，离线通过不冒充已授权。

已有服务grant的升级使用content_resources.migrate_team_operations：先为全部成员预检完整载荷，再按序逐岗替换；从零开通按本节最前的bootstrap顺序逐岗grant后立即限定。每岗需要替换时成功后完整分页读回一次，逐项核对并保存内部checkpoint；无需替换时复用本次完整核对。某岗拒绝、冲突、结果不明或读回失败，先按call-budget.md核对前面已经成功岗位的snapshot/revision；变化才完整读回，然后停下，保持入口暂停，不排任何班次、不派活、不等待员工、不报告更新完成。重试先只读确认checkpoint的成功岗位，不重复set；从失败那一岗继续。失败岗若实际已经保存但响应丢失，重读等于目标就视为已完成，不盲目再写；所有人通过verify_setup才能继续。对老板只说结果和一个能做的动作，不讲规则、字符上限或内部错误。


### 调用预算与证据复用

升级先读call-budget.md。全部旧载荷完整预检一次，替换复用它并携带expected_revision；替换后完整读回一次；同份结果直接用于所有门禁，不逐检查重读。已成功checkpoint必须含完整核对后保存的snapshot/revision/目标规则程序指纹；三者不变才用limit=1轻量核对，旧passed-only或任何变化必须完整分页。共享已解码结果；read_tool_result每个ref/part只读一次，不重取首片、不重放源写入。Role/Persona按profile-checkpoint.md核对写入成功凭据，精确pin仍真实读回，不因预算跳过。预算只按平台单次执行上限，估算须严格小于200，实际页/片/清理数量必须计入；两阶段已批准：升级只在第一阶段，回复后本轮结束；第二阶段轻量证明不变才清理和建at，变化即结束、另轮升级，不回退迁移。详见phases.md。


X连接状态与真实汇报位置按connections-reporting.md保存；X待恢复不阻止其他配置。


汇报选择硬规则：频率答复后必须问汇报，网页/API无频道也一样。NyxID手机推送及自身通知永远可用，默认建议可照抄“每天 21:00 NyxID 手机推送”，同时保留“不用汇报”，另列已连接且可投递的Telegram私聊或群。不以设备证据或频道发现结果跳过此问；等待老板明确选择再建员工自己的汇报安排，owner不给自己排汇报。详见connections-reporting.md。


工作单任何更新（含认领/退改/完成）只走write-helper.md及content_write.write_fields；输入按列名，原值绑定，固定A1由content_resources生成，写后逐列核对，错一列即停并记真实failed事件。GET/append保留命名范围；PUT用生成的A1对应命名范围，不再手拼两格。升级按同一生成器完整核对全部12槽授权，不按当前槽修补。


账号登记门禁见control-account.md：开通用get_me原值写入ContentControl.verified_account并逐格读回；只有owner可写控制。常规排班前与第二阶段各只读核一次；本槽input_binding.account从同一记录派生。不能只留owner checkpoint，不能让工作室另问X授权。

配方资源按perf-recipe.md、resource-table.json及work-orders.json同源建好：内容配方、表现收数及配方计算页；ContentGate、A:P与12槽不移动，公式页只由owner初始化。新开通在工作区初始化回合做；已有团队先独立资源迁移回合（含分片/重试不超200）保存checkpoint再结束，下一回合做现有升级；不把额外公式写塞进升级授权轮。各员工只按生成规则新增本岗配方只读，复盘员写权单独配置，不给任何人排班表写权。

第二代四岗集成以role-setup.md为优先。X不可用只停X相关，不停Google或内部彩排；核实的账号可留作identity但status=unavailable，不伪造get_me成功。Google配置用workspace_operations.py的content_rules合并固定档案/知识/FAQ只读，写权限仍原槽不变。公司档案必须按workspace-v2同一份建立且填实际resource_bindings，不能只保留owner记忆。
