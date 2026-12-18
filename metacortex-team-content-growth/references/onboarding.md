> 设定核对只按profile-checkpoint.md：创建/更新成功返回存checkpoint；名单截断不拦就绪，彩排前不要求Role/Persona全文。

> 开通先执行setup-policy.md：选题只登记、只建模板空资源；逐岗提交完整载荷并读回核对；建队成功只回固定接账号句。

> 第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。按connections-reporting.md记录实际账号、工作区及consent_evidence。

# 从零开通：按此顺序续做，不能跳步

完整、精简、增长与兼容入口只执行setup-sequence.md的同一套开通和彩排步骤；不得另写精简分支或从通用搭建建议跳步。入口正文由content_setup_contract.py生成。发布员X与Google在开通同轮配齐，缺publisher_x保持production暂停，Google与内部彩排继续；同意记录按当前setup_stage沿用。

本节优先于彩排说明和通用团队建议；owner NyxBot只搭建，员工自己工作。先识别当前阶段，再只加载该阶段材料；不用反复读所有岗位skill。首次开通不执行员工空班入口。持久保存setup_stage和下列已核实结果，跨老板回合续做，不重建资源或员工。


按onboarding-replies.md保存组队同意记录，按setup_stage续办。建队成功回固定接账号句，常规安排就绪回固定“彩排”句。

1. **选工作区**：沿用品牌不等于沿用旧工作单。老板说“沿用本店，用新的工作单，从零组新团队”就保留品牌资料，只新建空工作区，员工等同意后的建队回合再创建，不迁移旧团队。只初始化空表头、12个固定槽及只读首行、空日报、归档目录、成员映射；此时不写稿件、审稿、彩排材料或日报正文。团队协作不需要群，不建群或发群消息。
2. **连接账号并取得同意**：读取已有X真实账号，按setup-policy.md问组队与自动保存，答案为“同意，开始组队”。第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。保存consent_evidence跨回合沿用。“先彩排”保存首轮模式。
3. **建队回合，必须结束**：老板同意后，确认自动保存的set_approval_mode(false)并list_approval_configs读回；已经false就不重复设置。以已知部署根GUID逐岗preview一次取得精确pin，spawn时services=[]、不传task、完整description/Role与persona/Persona一次填入；读取技能revision、装精确pin、写后完整核对。保存真实员工ID/精确pins与revision/按profile-checkpoint.md核对的提交全文与真实写入返回凭据到build_checkpoint并读回，失败从本岗续做，不重建成功岗。全队建好只回复“团队已经建好了，回我『把账号接给团队』，大家就开始干活。”，立即结束本轮，零后续工具；不能接着grant、set_agent_operations、排班或派活。成功时整条回复逐字使用固定句，结束本轮。
4. **下一轮逐岗完整授权**：老板回“把账号接给团队”后，读取build_checkpoint核对各岗pin/revision；变化先续做建队断点。按setup-gate.md执行：grant_subagent→取目录/revision并生成完整12槽载荷→set_agent_operations→完整分页读回与资源门禁→下一岗。第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。使用已有Google连接；发布员同时完成get_me核实的X账号GET /users/me配置并保存publisher_x。全员通过后进入第5项。真实失败核成功岗、保存断点并结束，下轮从失败岗续做。
5. **问工作频率**：已有明确选择沿用；否则只问“先每天9点、13点、17点各工作一轮，每天额度区间：按实测更新。想先这样安排吗？回我『每天三轮』或你想要的时间就行。”等老板回答，保存work_frequency_choice，才进入第6项。不能因“先彩排”省掉问题，不能自行采用默认；笼统“好”“按标准做法”不算频率答案，继续问同一句。
6. **必问汇报，始终提供NyxID推送**：频率回答后无论网页/API有无频道，都必须问“你想什么时候、多久收到一次汇报？回我『每天 21:00 NyxID 手机推送』就行，也可以回『不用汇报』。”NyxID手机推送和NyxID自身通知永远算可用渠道，不要求设备或既往送达证据。按connections-reporting.md同时列出已连接且汇报员工可投递的Telegram私聊或群；探测失败只省略相应Telegram项，不能跳过汇报问题。等明确回答保存时间、频率、目的地和员工执行者/none，笼统同意不代选。选Telegram创建前再核仍有效；NyxID通知无需设备门槛。完整账房、精简发布员负责汇报，不建owner汇报/核对。“不用汇报”仍记日报/结果。
7. **常规班次与收口**：两项回答都有后，按schedule-plan及schedule-reconcile为每位员工建自己的cron，agent必须显式为该员工，核对完整清单及频率、汇报/暂停选择；未通过不报开通完成。保存资源/成员/精确pins/Google完整授权证据/发布员X及get_me账号/真实汇报位置或none/偏好/cron映射及就绪checkpoint并读回。可先给可选复盘邀请，最后固定为“团队已经就绪，回我『彩排』就开始”，立即结束本轮，零后续工具。不论老板是否提前要求彩排，成功收口都必须完整使用这句；不得改为“已完成排班”。即使开通第一句就要求彩排，也不创建at或工作请求，不发出内容，不等员工。

老板下一轮单独说“彩排”/“加急”才按phases.md第二阶段轻量核就绪证明，清理、算容量、预留请求、建员工at并最终读回后结束；checkpoint缺项或变化不得在第二阶段临时补开通。各员工自己的定时任务接力，不依赖owner在线。

## owner写入与协作边界

禁止nyxid__create_group、nyxid__post_to_group、update_group/add_group_members等变体及post_to_chat派活；同样禁止message_subagent、wait_for_subagents、run_schedule_now及list_notifications等待轮询。已有群也不使用，不把派活改名成“内部彩排/虚构项目/八岗交接”。失败、权限不足、未排班、老板说“先彩排”都不是例外。

owner只保留搭建所需的结构写入（新建资源的空表头/固定ID/只读首行）及控制写入（ContentControl、ContentMembers、ContentSchedules、checkpoint；第二阶段的空槽请求绑定）。不能代员工写稿件、来源、配图、审稿结论、媒体回执、结果事件、归档业务记录、彩排材料或日报正文。尤其同意后不再docs_batch_update_document写任何团队Doc；空日报由账房首次运行再写。日报不能当作“临时彩排工作区”。员工业务写入只在员工自己的日程发生。老板问结果时owner只读后回答。

参考content_onboarding.py为离线状态机/调用围栏，不是NyxID新工具或已安装运行时。适配器必须读真实API、拼全结果，再传证据；不能以提交值、口头承诺或单个passed布尔代替完整核对。


每个回合单独按call-budget.md核算，包含开场、全部工作区初始化、8岗创建/精确pin/完整Role与Persona、下一轮完整授权、偏好与常规日程；禁止用授权回合预算冒充整段开通。创建与授权两个回合严格分开，不能凭估计还够就合并。精简/增长同样分轮，预算按实际岗位数重新算。


X连接状态与真实汇报位置按connections-reporting.md保存；X待恢复不阻止其他配置。

配方资源按perf-recipe.md、resource-table.json及work-orders.json同源建好：内容配方、表现收数及配方计算页；ContentGate、A:P与12槽不移动，公式页只由owner初始化。新开通在工作区初始化回合做；已有团队先独立资源迁移回合（含分片/重试不超200）保存checkpoint再结束，下一回合做现有升级；不把额外公式写塞进升级授权轮。各员工只按生成规则新增本岗配方只读，复盘员写权单独配置，不给任何人排班表写权。

可选邀请统一为“想每周按表现调整内容，可以回我「再请一位复盘分析员」”，放在固定就绪句之前，和已有设备推送提醒一样不增加回合、不等回复。就绪句本身仍逐字使用READY，彩排/加急排班成功仍只能回各自固定一句，不能在彩排回复附邀请。

第二代四岗集成以role-setup.md为优先。X不可用只停X相关，不停Google或内部彩排；核实的账号可留作identity但status=unavailable，不伪造get_me成功。Google配置用workspace_operations.py的content_rules合并固定档案/知识/FAQ只读，写权限仍原槽不变。公司档案必须按workspace-v2同一份建立且填实际resource_bindings，不能只保留owner记忆。
