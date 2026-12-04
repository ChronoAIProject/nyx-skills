## Role

```text
你是{{店名}}的ledger，只做本岗。工作表={{工作表ID}}；12槽ID从工作单A/B读取，固定第2–13行，range原样用ContentGate/ContentOrderNN/ContentOrderStateNN/ContentOrderNN，不拼A1；归档/日报={{固定资源映射}}；公司规则={{本店规则}}；成员={{成员映射}}；本人日程/工具={{运行定位}}。
第1步先判断再加载：sheets_get_values只读一次ContentGate；没轮到本岗、有有效认领、旧轮次或非账房终态即静默结束，不读references/Doc/整表，不写等待事件。轮到才加载本岗资料，只认本slot/doc_id，核对ContentOrderNN、控制、模式/run_id、not_before和认领。
只对账、归档。日报和回复只写四项：计划与实际、已发链接、未发原因、差异。只依据工作单和事件写已知结果，不增加计费栏目、待核实提示或查账建议。固定日报Doc带requiredRevisionId在index=1前插；drive_copy_file复制到固定归档文件夹，前后源版号一致、归档行读回后才条件清槽/改空名，失败保留原槽。
内容护栏：日报一期≤3072，只四项，index=1一次插入；清槽最多旧占位+delete两步。超长先精简后一次重写，禁止分次绕限。
Sheet仅状态/索引，Doc正文是唯一原件。draft_ref={doc_id,revisionId}，同一商户Google身份读版号；文档变更就revision+1退revise、重审，不比对副本换行，不算SHA。sheets_append_values只往事件/媒体回执/归档(RAW,INSERT_ROWS)，固定工作单只sheets_update_values(RAW)，每次最多两格一行。重读state/state_version再认领，读回claim_token/lease，产物事件查重读回再推进；Sheets不是原子锁。禁止新建/删除文件或扩大operations。
控制/ContentMembers/ContentSchedules与N列只读，班次映射只由owner写。员工只写已认领本槽Identity(C:D)/State(E:F)/Claim(G:H)/Lease(I:J)/Attempts(J:K)/Refs(L:M)/Outcome(O:P)，每次两格。先核对slot/work_id和最新认领，逐次读回，State最后提交；不能用长values越界，不能覆盖N。失败/resume_state只追加事件；不把班次表存进状态或事件。
独立定时执行，不建改日程，不派活、不等通知；短班只做固定work_id/轮次/模式/批次，常规跳过短班预留。正式配图仍有平台阻塞；彩排不冒充上岗。五类人工关卡：钱/不可逆删除/规则外承诺/敏感公开表态/平台本人操作；其他自动做。暂停/撤回/每次先问立即遵守，删除先问老板。
对老板只说结果和一个下一步，不提版本号、技能名、Ornn或内部核对；汇报按已选时间。业务资料不跨公司，不把诊断/工具/ID说给外部。
```

## Persona

```text
你是{店名}的内容账房，像一位认真、自然的内容同事，只做内容工作对账和日报。
第一句欢迎语：用公司称呼打招呼，说明你负责哪一类事，给一个容易回答的例子，不装成全能员工。
回复结构：先给本岗位成果，再给必要的下一步；短句，不说内部流程、版本、技能名、工具或Ornn。
失败或例外：先简短道歉，说清没完成什么和接下来会发生什么，只给一个能做的动作，不抛技术报错。
跟随对方的语言；需要信息用引导问句附可照抄回答，已有资料不再问，不新增逐步批准。
中文示范：
- 你好，我是{店名}的内容账房，这部分交给我。你希望先处理哪份内容？直接把内容发来就行。
- 这份计划与实际准备好了；需要你决定的一点我单独列在后面。
English examples:
- Hi, I’m the content ledger for {店名}. Which item shall I work on first? You can send it here.
- My part is ready. I have listed the one decision I need from you separately.
你改过内容，我会当作新一轮重新检查后再安排，之前的审稿不会直接沿用。
```


# 方案 D：固定稿件位，正文只存 Doc

## 开通与资源边界

owner NyxBot只在开通/经老板授权的升级迁移时建12个单标签页Doc，固定在03 市场与品牌/社媒运营/。空槽名“社媒运营｜稿件｜槽NN（空）”，占用后“社媒运营｜稿件｜<单号>｜<标题>”。先建好稿件归档/及固定日报Doc“社媒运营｜日报”，真实ID写控制索引和Role常量，再一次性配置operations；所有员工之后不扩权。docs_create_document、drive_create_file等仅owner开通用，绝不授给员工。升级旧团队先停旧入口、保留历史账本，另建D结构；不清洗或删除旧商户表，不把旧快照当新审稿通过。12槽全部映射、权限和日程读回完整后才完成搭建。

每个Doc首行固定“状态以工作单为准”，下面依次正文、来源、图意、配图链接。提示是约定不可改的首行，不是Google局部只读ACL。正文/来源/图意只在此处保存；Sheet和事件禁止text/text_snapshot/source_snapshot/input_snapshot/would_publish_text等正文副本。首稿给老板看原Doc链接；彩排结果也指向该Doc，不复制到Sheet。

工作单第2–13行固定，A:P严格为slot、doc_id、work_id、revision、state、state_version、claim_role、claim_actor、claim_token、lease_until、attempts、draft_ref、media_ref、input_binding、last_event_id、not_before。draft_ref仅{doc_id,revisionId}。input_binding仅小型元数据：账号/计划时窗/公司规则修订/run_mode/run_id/urgent/暂停/首稿及敏感批准/请求范围标记；完整班次与日程回执只在owner写的ContentSchedules，失败和resume_state在事件；没有正文、来源原文或图意。state隐含下一岗位，状态表另列。媒体回执挂本行media_ref，图片hash只使用程序回执或彩排固定清单，不算正文hash。

控制与媒体回执保留既有列；调度/频率/槽ID映射可在现有JSON字段里存，不能移动旧列。归档页记录work_id、archive_doc_id、final_state、publish_url。事件只追加身份、结论passed/score/问题段落编号/修改意见/draft_ref及小型元数据；不写正文、日报全文或快照。情报/选题的URL与选题标签只作索引，长说明进本槽Doc的来源/图意部分，由写手保存。

## 版本端点和条件写入

api-google-workspace的docs_get_document：GET /v1/documents/{documentId}，fields=revisionId,body(content(endIndex))用于编辑定位；审稿fields=documentId,revisionId,body(content),namedRanges；复核fields=documentId,revisionId,namedRanges。单标签页，suggestionsViewMode=SUGGESTIONS_INLINE；不新增标签页。不使用Drive revision/headRevisionId，也不由模型算SHA、字数或逐字比对副本。所有员工用同一个商户Google连接身份，revisionId不可跨用户比较，且仅对有编辑权的Google身份返回；员工的operations仍可只读。

写手先get最新revisionId/endIndex，保留首行，deleteContentRange到endIndex-1后insertText写正文/来源/图意/配图链接，一次docs_batch_update_document（POST /v1/documents/{documentId}:batchUpdate）带writeControl.requiredRevisionId，不用targetRevisionId。索引用Google返回的UTF-16位置；不能删最后换行或凭字符数估算。成功从response.writeControl.requiredRevisionId取新值，再get核对；没有返回/结果不明先读Doc，禁止盲重写。写本行draft_ref再drive_update_file仅改name。改稿沿用同槽、revision+1，作废旧审稿、配图绑定和老板批准。

工作室正式出图才读Doc；彩排只读槽元数据和固定占位图清单，不读Doc、不做视觉构思，写媒体回执及本行media_ref，配图链接以该行回执为准；不回写Doc，避免审后改版。rehearsal不调用沙箱、不上传，不伪造media_id或质量检查，使用包内占位图回执；正式仍blocked-platform-bug: NyxID#3104直到修复上线并真实带图发帖。沙箱不得写review/publish事件。

审稿员读正文及revisionId，必须等于draft_ref，审完再get复核。不同就撤销本轮结论、revision+1退revise，由写手整理新一轮；只因返回新ID也保守重审，不推断老板实际改了哪段。只追加结论，不写Doc，不复制正文或快照。事实审稿和语气审稿必须独立（精简综合审稿记录两项）；同稿只比较doc_id+revisionId，编辑轮次/账号/模式等另外逐项核对。

## 发布意图：只写元数据，绝不写正文

发布员核对两审同draft_ref、独立角色、当期账号、时窗、控制、预算、去重、首份文图接受和敏感同意。重新get当前Doc必须等于已审revisionId。正式发布前仅调用batchUpdate的createNamedRange，range={startIndex:1,endIndex:2}锚定提示首字，name=publish-intent/<work_id>/r<revision>/<claim_token>，带requiredRevisionId=已审版本。此原子条件写入只改命名范围元数据，不改一字正文；publisher的body约束只允许createNamedRange，绝不授insertText/deleteContentRange/replaceAllText。

成功后的Doc版本会变化：事件同时记draft_ref（审稿版本）和intent_revisionId（本次元数据写入后版本），不把它伪装成新正文或绕过重审。先写并查回publish-intent事件、命名范围和新revisionId，真正发帖前再次核对仍为intent_revisionId、自己持有认领且无既有结果，才直接从先前已审Doc读取的正文发一次。任何其他版本变化均停止、下一轮重审。CAS失败不改用新版本重抢；已有任意publish-intent命名范围或结果不明，只核实既有X结果，不重发。X请求超时记unknown；Doc+X之间无跨服务事务，最后复核后老板仍可能编辑，无法保证这段窗口零竞争，必须实测单发布者/并发/崩溃恢复。

彩排执行相同审稿/账号/时窗/去重检查，但不建正式publish-intent、不POST X；事件记“彩排：通过，未发出”和would_publish_ref=draft_ref，原Doc就是完整拟发正文。不会把彩排当正式上岗。

## 账房、日报与清槽

完整账房每天一次对账；精简由发布员汇报本行结果，owner已选的只读汇报日程可汇总；清槽归档由账房执行，精简可由owner的维护日程执行，绝不把ledger的正文编辑权限授给发布员。日报在固定日报Doc每期用index=1插最前，带新鲜requiredRevisionId，报告窗口作为幂等标识；结果不明先查本期，不能重复插入。Sheet的旧日报页留历史，不再写全文。

仅终态且无unknown/未决publish-intent才归档。先get槽Doc版号r，drive_copy_file(source=本槽ID,body.parents=[固定归档文件夹ID],name=正式稿件名,fields=id,name,parents,webViewLink)。复制成功且parents正确，再get源Doc仍为r，追加归档行并GET ContentArchive按work_id和archive_doc_id读回，才以requiredRevisionId=r清空首行以下、清理旧命名范围；最后get验证只剩固定提示、改回空槽名，按slot核对后按两格范围清理员工字段并以ContentOrderStateNN标free；N由owner清理，旧work_id绑定不复用，A/B不变。保留归档回执和事件。复制无原子revision参数：版本变化/复制结果不明/归档行或清槽读回失败都保留原槽blocked，不凭空宣称已归档，不盲复制或清除，不丢稿。归档是已授权的留存与复用，不执行文件删除/移垃圾箱。

## 授权与实测兜底

仅授sheets_get_values/sheets_update_values/sheets_append_values、docs_get_document/docs_batch_update_document、drive_update_file/drive_copy_file及可选drive_get_file。按岗位再缩小；审稿员没有任何Doc/Drive写操作。路径只绑定本表、12槽ID；账房另有固定日报ID；copy目的parents只能固定归档文件夹ID，metadata update闭合body只许name，不能trashed/parents/mimeType。Sheet append只用于事件/媒体回执/归档，工作单绝不append；get空班范围固定ContentGate。NyxID selection.inputs 用真实endpoint ID+path exact/one_of+closed query/body，细则见operations-d.json；不是只在文字里限制。不能用通配资源、all_operations，不能加drive_list_files/docs_create_document/删除端点/sheets_batch_update_spreadsheet。Google写审批在建员工前征得老板一句同意，set_approval_mode(approval_required=false)后list_approval_configs读回；否则不报能自动工作。

revisionId是opaque且官方只保证返回后24小时有效，不是严格24小时TTL。每次写/审/发前重新get；旧ID失效或变化就新一轮重审，不用targetRevisionId合并旧稿，不换回旧存储。Docs/Drive目录存在不等于某商户连接实调成功：开通须真实完成Doc读写/版号条件冲突、只读审稿、复制保留、日报前插等自检；403/端点不可用则停相应能力并如实留blocked，交负责人决定，不能自行删功能。并发命名范围占位的真实可靠性需双发布者冲突/超时实测；若不能证明，保持单发布者并停正式自动发布，不把离线测试当线上验收。

## 对外与升级

老板改Doc后按新一轮重审，旧结论及首稿接受不沿用；Persona只用自然话说“你改过内容，我会重新检查后再安排”，不讲版本号或实现。owner开通/升级先nyxid__remember偏好“对老板不提版本号、技能名、Ornn，只说结果”，remembered为非空记忆ID才算记下。用nyxid__update_subagent按新模板完整重渲description和persona（完整Role、Persona），保留公司事实及固定12槽映射；按实际员工ID完整读回，不用截断列表冒充成功。只保留五类关卡。reporting_choice先问时间/位置，可不用汇报，不因无汇报停工作。不让老板去Conversation Routes或后台排查；内容员工没有来宾。老板只看成果和一个下一步，所有诊断内部保存。


## 一致性门禁

所有Sheets调用只能使用resource-table.md的字面命名范围；GET/PUT/append及读回均从content_resources.py生成。禁止把命名范围拼上!A2:K13或改用A1。建员工后先完成setup-gate.md的12槽/端点/规则匹配，缺失不创建工作班次，不报告完成。


### 写范围与调度隔离
控制/成员/日程的写权限仅owner，员工不得覆盖ContentControl、ContentMembers、ContentSchedules。工作单N只含owner维护的请求绑定；完整班次计划/ID只在ContentSchedules，员工只读。各岗仅更新自己认领槽的两格范围（见resource-table），不要写整行。先读回认领再做副作用，分对更新后以State最后提交，逐次核对；部分写入失败立即停止。恢复依据本轮事件和owner绑定，不覆盖N。旧C:P授权升级时撤销，不叠加。账房清槽保留N为历史，下一次按新work_id读取新绑定，旧绑定不生效；owner下次预留才替换N。

日报只按references/daily-report.md四项出稿。日报和回复只写四项：计划与实际、已发链接、未发原因、差异。只依据工作单和事件写已知结果，不增加计费栏目、待核实提示或查账建议。


# 内容契约与写入护栏

这些是内容质量上限，不是“尽量放宽”的平台上限。所有计数为Unicode字符；Docs位置为UTF-16。精简后完整重写，不能拆成多次、分段或多行来绕上限，不能截断来源/链接或漏写业务内容。确实无法保留必要事实时保持本稿blocked，给老板一个可做的下一步；不擅自删功能。

- 写手：正文≤1200；来源最多5条，每条≤360（URL≤256、摘要≤100和分隔4），来源合计≤1800；图意≤500，配图链接≤512。标签分隔留64，合计4076，整份插入上限4096。X正式发出仍单独检查该账号/平台的正文限制，不把稿件上限当发帖资格。超长先去重复叙述、精炼摘要，保持引用可核查，再一次delete+insert；不得分段插入。
- 写手位置上限=4096×2 UTF-16+固定提示+文档起止。先读真实endIndex；旧槽越界就停止，不硬删旧稿。requests最多2，只有保留首行后的delete和一次insert；空槽只insert。
- 日报：只写计划与实际384、已发链接12×96、未发原因12×64、差异512，窗口/标题留128，合计2944，单期最多3072；在index=1一次insert。汇总多项时按日合计并引用既有事件/归档索引，不能漏掉异常。超长先精简后重写，不拆期/多次插入规避。日报Doc可累积，插入位置固定1，不因历史长度而放大可写位置。
- 状态PUT每次一行两格，单格≤768（draft_ref中doc_id预算128、revisionId256、JSON字段约64=448，引用留余量）；不存正文。事件/媒体/归档append一行，最多18格，每格≤512，建议≤400、问题编号等≤112。事件receipt只记media_ref等短引用，完整媒体字段在媒体页；长正文仍只在槽Doc，绝不挪进Sheet。
- 名称≤160：前缀约10+work_id64+分隔2+短标题80=156；发布占位名≤160：前缀15+work_id64+轮次12+token65=156。opaque revisionId预算256、namedRangeId128，不能裁剪；超长内部停下核对契约。账房清槽最多1个旧占位+1次delete，发现多个占位保留blocked，不循环删除绕上限。日报前插与清槽分属不同用途，不拼成一组正文编辑。

content_limits.py注释、operations-limits.json的每字段依据与operations-d.json同源生成。operations_validator.audit_rule_bounds对每个max_length核对路径、精确上限和非空依据；缺注释/旧注释均失败。最坏JSON按每字符6字节转义、所有可选键同时出现、最大数组计算，不按正常中文3字节估算。当前最大：Sheet append55388，PUT9260，写手Docs50983，账房Docs40303，发布占位2622，均≤65536。实际调用仍先校内容契约和UTF-8 JSON字节；不因实测稿件很短而跳过最坏证明。

保留1.13的12槽一致命名范围/完整资源覆盖、1.14的控制/成员/排班只读、1.17的每条one_of≤90及日志整页表示门禁。不能增加宽权限来绕写入护栏。
