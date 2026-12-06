> 同稿门禁统一以revision-binding.md为准：跨岗位只比较draft_ref.modifiedTime；Docs revisionId仅当次条件写，不能用令牌不同判改稿。全部岗位获得固定槽Drive只读元数据端点，彩排发布不写Doc。

# 方案 D：固定稿件位，正文只存 Doc

## 开通与资源边界

owner NyxBot只在开通/经老板授权的升级迁移时建12个单标签页Doc，固定在03 市场与品牌/社媒运营/。空槽名“社媒运营｜稿件｜槽NN（空）”，占用后“社媒运营｜稿件｜<单号>｜<标题>”。先建好稿件归档/及固定日报Doc“社媒运营｜日报”，真实ID写控制索引和Role常量，再一次性配置operations；所有员工之后不扩权。docs_create_document、drive_create_file等仅owner开通用，绝不授给员工。升级旧团队先停旧入口、保留历史账本，另建D结构；不清洗或删除旧商户表，不把旧快照当新审稿通过。12槽全部映射、权限和日程读回完整后才完成搭建。

每个Doc首行固定“状态以工作单为准”，下面依次正文、来源、图意、配图链接。提示是约定不可改的首行，不是Google局部只读ACL。正文/来源/图意只在此处保存；Sheet和事件禁止text/text_snapshot/source_snapshot/input_snapshot/would_publish_text等正文副本。首稿给老板看原Doc链接；彩排结果也指向该Doc，不复制到Sheet。

工作单第2–13行固定，A:P严格为slot、doc_id、work_id、revision、state、state_version、claim_role、claim_actor、claim_token、lease_until、attempts、draft_ref、media_ref、input_binding、last_event_id、not_before。draft_ref仅{doc_id,revisionId,modifiedTime}。input_binding仅小型元数据：账号/计划时窗/公司规则修订/run_mode/run_id/urgent/暂停/首稿及敏感批准/请求范围标记；完整班次与日程回执只在owner写的ContentSchedules，失败和resume_state在事件；没有正文、来源原文或图意。state隐含下一岗位，状态表另列。媒体回执挂本行media_ref，图片hash只使用程序回执或彩排固定清单，不算正文hash。

控制与媒体回执保留既有列；调度/频率/槽ID映射可在现有JSON字段里存，不能移动旧列。归档页记录work_id、archive_doc_id、final_state、publish_url。事件只追加身份、结论passed/score/问题段落编号/修改意见/draft_ref及小型元数据；不写正文、日报全文或快照。情报/选题的URL与选题标签只作索引，长说明进本槽Doc的来源/图意部分，由写手保存。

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

仅授sheets_get_values/sheets_update_values/sheets_append_values、docs_get_document/docs_batch_update_document、drive_update_file/drive_copy_file及可选drive_get_file。按岗位再缩小；审稿员没有任何Doc/Drive写操作。路径只绑定本表、12槽ID；账房另有固定日报ID；copy目的parents只能固定归档文件夹ID，metadata update闭合body只许name，不能trashed/parents/mimeType。Sheet append只用于事件/媒体回执/归档，工作单绝不append；get空班范围固定ContentGate。NyxID selection.inputs 用真实endpoint ID+path exact/one_of+closed query/body，细则见operations-d.json；不是只在文字里限制。不能用通配资源、all_operations，不能加drive_list_files/docs_create_document/删除端点/sheets_batch_update_spreadsheet。Google写审批在建员工前征得老板一句同意，set_approval_mode(approval_required=false)后list_approval_configs读回；否则不报能自动工作。

revisionId是opaque且官方只保证返回后24小时有效，不是严格24小时TTL。每次条件写前重新get当次Docs令牌；旧令牌失效先按Drive-Doc-Drive重新读取，不据此退改。只有Drive modifiedTime变化才新一轮重审；Drive modifiedTime不变时使用新读到的本地令牌，不用targetRevisionId合并旧稿，不换回旧存储。Docs/Drive目录存在不等于某商户连接实调成功：开通须真实完成Doc读写/版号条件冲突、只读审稿、复制保留、日报前插等自检；403/端点不可用则停相应能力并如实留blocked，交负责人决定，不能自行删功能。并发命名范围占位的真实可靠性需双发布者冲突/超时实测；若不能证明，保持单发布者并停正式自动发布，不把离线测试当线上验收。

## 对外与升级

老板改Doc后按新一轮重审，旧结论及首稿接受不沿用；Persona只用自然话说“你改过内容，我会重新检查后再安排”，不讲版本号或实现。owner开通/升级先nyxid__remember偏好“对老板不提版本号、技能名、Ornn，只说结果”，remembered为非空记忆ID才算记下。用nyxid__update_subagent按新模板完整重渲description和persona（完整Role、Persona），保留公司事实及固定12槽映射；按profile-checkpoint.md核对本次成功返回与提交全文，保存写入凭据；不要求完整名单。只保留五类关卡。reporting_choice先问时间/位置，可不用汇报，不因无汇报停工作。不让老板去Conversation Routes或后台排查；内容员工没有来宾。老板只看成果和一个下一步，所有诊断内部保存。


## 一致性门禁

GET/append使用resource-table.md的字面命名范围；工作单PUT只能用write-helper.json生成的A1对应命名范围（逐字匹配operations），禁止自行拼列/行或把命名范围接!A1。列名/坐标/授权均从content_resources.py生成。建员工后先完成setup-gate.md的12槽/端点/规则匹配，缺失不创建工作班次，不报告完成。


### 写范围与调度隔离
控制/成员/日程的写权限仅owner，员工不得覆盖ContentControl、ContentMembers、ContentSchedules。工作单N只含owner维护的请求绑定；完整班次计划/ID只在ContentSchedules，员工只读。各岗仅更新自己认领槽的两格范围（见resource-table），不要写整行。先读回认领再做副作用，分对更新后以State最后提交，逐次核对；部分写入失败立即停止。恢复依据本轮事件和owner绑定，不覆盖N。旧C:P授权升级时撤销，不叠加。账房清槽保留N为历史，下一次按新work_id读取新绑定，旧绑定不生效；owner下次预留才替换N。


常规首岗仍自动取空槽，不等owner在线。N的owner绑定必须含work_id，仅与C列本次单号相符才采用，旧槽N的上次绑定不套用。常规新单按已核计划生成work_id与run_id（run_id=work_id），模式/账号/规则修订/时窗/预算从当前owner控制核对；本单小型上下文随首个有效事件写receipt，后续岗位按注册首岗和work_id读取，事件中的账号、模式和时窗必须与当前控制记录一致。每次仍核owner控制：暂停只拦正式生产，run_mode=rehearsal照常接力且不真上传/发帖、不改暂停；撤回、预算、同稿首份接受和敏感同意仍核。短班必须用owner预留同work_id/run_id绑定。动态resume_state/失败等元数据只写本岗事件，读回后与状态合并，不写N。清槽后旧绑定不影响常规新单。

日报和回复只写四项：计划与实际、已发链接、未发原因、差异。只依据工作单和事件写已知结果，不增加计费栏目、待核实提示或查账建议。


## 内容质量和完整授权预检

有活后读content-bounds.md：写手整稿4096、日报一期3072，超长先精简后一次重写，禁止拆写规避；Sheet仅短索引。开通/升级按setup-gate.md运行operations_validator完整载荷校验（含每个上限依据及最坏JSON≤64KiB），不能只核one_of。某岗替换失败先完整读回确认已成功岗位，保存checkpoint后停下、不排班；重试只读确认前面成功岗，从失败岗续做，不重复写。

有活后遵守revision-binding.md：只传原始版号，先区分引用抄错与正确Doc实际换版，禁止凭下游抄错的事件推进编辑轮次。


工作单任何更新（含认领/退改/完成）只走write-helper.md及content_write.write_fields；输入按列名，原值绑定，固定A1由content_resources生成，写后逐列核对，错一列即停并记真实failed事件。GET/append保留命名范围；PUT用生成的A1对应命名范围，不再手拼两格。升级按同一生成器完整核对全部12槽授权，不按当前槽修补。


退改接续必须读revision-recovery.md：按本槽当前状态处理本岗位的事，起始轮次不是相等过滤条件；旧稿通过不使新稿跳过，专用窗口后由常规班次续做。


同稿限制：modifiedTime不是正文指纹，元数据改动也会让它变化，最坏情况多重审一轮，不会把已变化的稿件直接放行。登记后禁止工作室/审稿改名或写Doc，员工无设置modifiedTime的权限；时间变化或缺失不追认旧审稿。
