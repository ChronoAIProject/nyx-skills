# 彩排：独立员工，固定槽，真实检查但不发出

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。同一规则适用于完整8岗和精简4岗（含综合审稿、发布检查与对账），不得因ContentControl=paused跳过彩排。先核对本槽受信绑定的run_mode/run_id及班次，不能靠口头“彩排”绕过其他门禁；未知模式不放行。

仅在onboarding.md全部完成且上一老板回合已经结束、有完整就绪checkpoint后，老板本轮单独说“彩排”才进入。开通时“先彩排”只是首轮模式，不运行本节。按phases.md第二阶段证明未变后，owner先按COLUMNS唯一来源把完整的 `input_binding` 写入空槽 N 列：至少包含 `work_id、slot、doc_id、revision、run_id、run_mode`，其中 `input_binding.work_id` 必须逐字等于 C 列工单号；写后逐列读回。只有该绑定完整且一致，才预建两轮kind=at班次，按岗位预估错开（工作室30分钟、其他10分钟），最终读回班次与绑定后立即退出。缺绑定、缺常规日程或完整授权就结束，另轮补开通；本阶段不补cron、不群聊/私信派活、不轮询通知，也不写日报或其他业务产物。员工先一次读取ContentGate，无活静默退出。

完整scout→planner→writer→studio→fact-review→voice-review→publisher→ledger，精简writer→studio→reviewer→publisher。写手真实把稿件写进固定Doc并存draft_ref；审稿只读Doc追加结论，工作室不调用沙箱/图片服务/上传，使用包内64×64固定PNG，复制清单hash而非计算正文哈希；回执runtime=rehearsal-placeholder、media_id=null、expires_at=null、OCR/视觉=not-run-rehearsal。发布员真实GET /users/me，核对同一draft_ref/账号/时窗/控制/去重/同轮独立审稿，写rehearsal-passed、done:rehearsal及would_publish_ref=draft_ref，不写正文，不建正式publish-intent，不POST /tweets。账房对账、固定日报Doc前插彩排结果，production_published=0。彩排不可当正式上岗；正式blocked-platform-bug: 平台能力限制直到修复上线并真实带图发帖。内容没有发出，老板问时只读工作单结果和原Doc后回答。


工作室在彩排只运行studio-rehearsal.md：不读原稿Doc，不做图意/素材/视觉构思或全文核对；只复制固定清单的占位回执、绑定media_ref并推进checked。后续审稿仍读原Doc。回执标not-run-rehearsal，不能当真图。不会保存或修班次映射。


开通连接账号、发布员X只读授权、汇报选项与目的地按connections-reporting.md执行；开通完成必须包括X GET /users/me的完整授权证明。彩排只轻量核已确认的X连接/账号及snapshot/revision，变化另轮补开通。工作班次deliver_to=thread只留存结果，向老板汇报的员工日程才使用已选且真实可投递的目的地；web/API对话不默认“发这里”。


汇报选择硬规则：频率答复后必须问汇报，网页/API无频道也一样。NyxID手机推送及自身通知永远可用，默认建议可照抄“每天 21:00 NyxID 手机推送”，同时保留“不用汇报”，另列已连接且可投递的Telegram私聊或群。不以设备证据或频道发现结果跳过此问；等待老板明确选择再建员工自己的汇报安排，owner不给自己排汇报。详见connections-reporting.md。

有活后遵守revision-binding.md：只传原始版号，先区分引用抄错与正确Doc实际换版，禁止凭下游抄错的事件推进编辑轮次。


退改接续必须读revision-recovery.md：按本槽当前状态处理本岗位的事，起始轮次不是相等过滤条件；旧稿通过不使新稿跳过，专用窗口后由常规班次续做。


账号登记门禁见control-account.md：开通用get_me原值写入ContentControl.verified_account并逐格读回；只有owner可写控制。常规排班前与第二阶段各只读核一次；本槽input_binding.account从同一记录派生。不能只留owner checkpoint，不能让工作室另问X授权。

第二代四岗集成以role-setup.md为优先。X不可用只停X相关，不停Google或内部彩排；核实的账号可留作identity但status=unavailable，不伪造get_me成功。Google配置用workspace_operations.py的content_rules合并固定档案/知识/FAQ只读，写权限仍原槽不变。公司档案必须按workspace-v2同一份建立且填实际resource_bindings，不能只保留owner记忆。
