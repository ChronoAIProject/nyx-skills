> 开通先执行setup-policy.md：选题只登记、只建模板空资源；逐岗提交完整载荷并读回核对；建队成功只回固定接账号句。

> 第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。按connections-reporting.md记录实际账号、工作区及consent_evidence。

# 两阶段：不同老板回合，不能合并

完整、精简、增长与兼容入口只执行setup-sequence.md的同一套开通和彩排步骤；不得另写精简分支或从通用搭建建议跳步。入口正文由content_setup_contract.py生成。发布员X与Google在开通同轮配齐，缺publisher_x不进入频率、汇报或就绪；同意记录按当前setup_stage沿用。

本节优先于通用开通/升级说明。适用完整、精简、增长及兼容入口；员工日程仍独立执行，不做owner搭建。预算发布门禁见call-budget.md。

## 从零开通优先入口

先读onboarding-replies.md及onboarding.md；第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。同意后本轮只建员工、装技能、写完整设定并按profile-checkpoint.md核对本次写入返回，回复“团队已经建好了，回我『把账号接给团队』，大家就开始干活。”后结束；下一轮“把账号接给团队”按setup-gate.md逐岗grant_subagent→set_agent_operations完整载荷→完整读回核对→下一岗，全部通过才问频率，等回答再问汇报，再建/核员工常规cron。保存setup_stage跨回合续做。“同意自动保存，先做内部彩排”不能触发第二阶段；不得绕过频率/汇报问题，不建群、不post_to_group，不代员工写业务Doc/表。最后只说“团队已经就绪，回我『彩排』就开始”，结束；老板下一句“彩排”才建at。完整顺序与写入边界以onboarding.md为准。

## 第一阶段：首次开通或升级，然后结束本轮

从模板入口首次开通：按onboarding.md分回合建资源，随后建员工/技能/完整设定并结束，老板回“把账号接给团队”才完整授权，最后安排每位自己的常规日程，保存同样的完整checkpoint。没有旧员工/记忆不影响开通；不创建任何owner核对日程。首次开通与第一次彩排分属两个老板回合；首次开通全部通过后，无论是否已选彩排，整条回复必须且只能是“团队已经就绪，回我『彩排』就开始”，立即结束。不能只说已完成排班，也不附配置过程。onboarding_phase使用同一执行者/结束围栏。下一轮首次彩排直接进入第二阶段，不能回开通步骤。

老板同时说更新和彩排/加急：先保存意图，当前轮只升级。不预约at班次、不建立彩排工作、不触发员工、不等待。老板只说更新时也只升级，回复不得提彩排。

保留公司事实、真实员工ID、时区/频率/暂停和汇报选择；核精确pin、按profile-checkpoint.md保存的description/Role和persona/Persona写入成功凭据、完整12槽operations、所有固定资源与命名范围、每人自己的常规cron。按setup-gate与schedule-reconcile执行，缺常规入口在本阶段修好；有限失败核前面成功岗后保存断点并结束，重试从失败岗续做。完整授权预检视图复用、set后完整核对；已成功且原生snapshot/revision/目标不变的岗位只探测一次；同ref分片不重读。

五项门禁都通过后，将可信upgrade checkpoint写入owner控制记录并读回：团队/表/12Doc/成员映射、目标精确pins与技能revision、operations完整证明、常规schedule规格和ID、每岗实际提交全文与创建/更新成功返回的profile_write凭据及pin绑定。只存解码后的证据，不跨轮保存ref。程序指纹仅权限契约用途，不算稿件哈希。对老板不讲checkpoint。

同时要求彩排：只回“已经升级好了，回我『彩排』就开始”；同时要求加急：只回“已经升级好了，回我『加急』就开始”。只要求更新：只回“已经升级好了”。以上回复后必须结束本轮；即使最初请求已经写了“彩排”，也不能自行执行第二阶段。content_phases.upgrade_phase阻断at/派活，返回end_turn=True。

## 第二阶段：只排班，不重做升级

老板下一轮说彩排/加急，才进入本阶段。先按profile-checkpoint.md核对同团队可信checkpoint内每岗写入凭据及pin绑定，无需重读设定全文；再读取最新精确pins，用get_agent_skills(agent=员工ID,skill_id=根GUID)的完整限定结果逐岗核pin/技能revision；用get_agent_operations(subagent,service_id,limit=1)的原生全视图snapshot和revision对照此前完整证明，不能只核revision或部分页内容。团队/资源/目标映射也必须一致。snapshot绑定caller/key/thread；换对话或身份导致不一致就重新升级，不能硬转移证明。read_subagent只读最近消息，不是完整员工资料工具。

缺证明、pin过期、授权/目录/revision变化或任一证据不完整：不继续分页、不set、不修权限，不清理班次、不新建工作、不建at、不派活；只说“需要先更新好团队，再安排这次彩排；回我『更新』就行”，加急同理，然后结束。不能在第二阶段调用migrate_team_operations兜底。content_resources.verify_team_checkpoint是只读且无完整迁移回退的门禁。

再用完整不带过滤的list_schedules按当前真实映射轻量核每人常规日程。缺失、规格变化或执行者不对则结束；已选暂停保持不变，彩排允许匹配checkpoint的disabled常规日程，正式加急遇暂停则结束，另轮更新，不在本阶段补建cron。全部门禁通过后才按one-shot-shifts清理本团队确已完成旧at、核100总容量、预留固定槽、建立两轮员工at、完整读回与工作单映射。完整16班、精简8班（增长按部署表）均只归员工；不为owner安排任何核对/收尾/汇报。第二阶段不能包含升级动作。

### 第二阶段最后一步：最终读回，然后结束

这是本阶段的唯一收口，优先于主skill后续开通/安排日常/汇报步骤。全部create与工作单映射写入完成后，最后完整分页list_schedules，核员工班次全部正确且本轮新增项没有owner执行者。本轮误建的owner核对at按one-shot-shifts归属证据删除并再读回，无关日程不动；没有清理/最终证据不能报安排完成。

最终清单通过后，只回“彩排已经安排好，团队会接着做，结果会写进日报”（加急同理），立即结束本轮。此后零工具调用，不remember、不新建或修改任何日程，不回到任何安排日常与汇报的步骤，不“安排核对”。所有create/update的agent必须显式为本团队员工，不能省略（默认是owner），不能为nyxbot别名或owner真实ID。不派活、不等待、不轮询通知。结果由日报员写日报，老板主动问时另轮读工作单。

## 离线状态

每阶段估算含结果分片与有限重试，必须严格小于平台单次执行上限200。旧班按原证据规则全部清完；容量不足零创建。真实中断沿用checkpoint续做，不加其他比例门槛或部分清理机制。详见call-budget.md。


开通连接账号、发布员X只读授权、汇报选项与目的地按connections-reporting.md执行；开通完成必须包括X GET /users/me的完整授权证明。彩排只轻量核已确认的X连接/账号及snapshot/revision，变化另轮补开通。工作班次deliver_to=thread只留存结果，向老板汇报的员工日程才使用已选且真实可投递的目的地；web/API对话不默认“发这里”。


汇报选择硬规则：频率答复后必须问汇报，网页/API无频道也一样。NyxID手机推送及自身通知永远可用，默认建议可照抄“每天 21:00 NyxID 手机推送”，同时保留“不用汇报”，另列已连接且可投递的Telegram私聊或群。不以设备证据或频道发现结果跳过此问；等待老板明确选择再建员工自己的汇报安排，owner不给自己排汇报。详见connections-reporting.md。


账号登记门禁见control-account.md：开通用get_me原值写入ContentControl.verified_account并逐格读回；只有owner可写控制。常规排班前与第二阶段各只读核一次；本槽input_binding.account从同一记录派生。不能只留owner checkpoint，不能让工作室另问X授权。

## 催办统一走加急（含退改与接力）

老板说“让写手现在就按审稿意见改第2版，改完继续走配图、审稿和模拟发布”“不等下一班，现在让审稿员重新接手”“马上改完接着做”等，都是加急指令，不要求老板说出“加急”二字。先识别这个入口，再做其他工具调用；已有消息派活上下文也不能继续沿用。

只读定位原work_id/槽Doc、当前revision/state、可信run_mode和有效认领；现有稿件保留原槽、当前轮次、审稿意见，urgent只改优先级，不把rehearsal改成production，不重置为brief。仅在没有未到期员工租约后，为本次加急建立新run_id/批次和两轮员工at班次，owner只更新自己的调度绑定，读回确认后结束。仍有有效租约或身份/权限/checkpoint不全，记录真实阻塞后结束，不消息唤醒、不等待、不轮询。不另建一个同题工作。

所有create之后做最终完整清单核对，所有执行者均是本团队员工；无NyxBot日程。成功整条回复逐字固定“加急已经安排好，团队会接着做，结果会写进日报”。明确禁止调用nyxid__message_subagent、nyxid__wait_for_subagents（含无前缀别名）转交、催办或等待工作。post_to_group及通知轮询同样禁用，覆盖催改、重新接手、修订后接力或失败兜底；排完即结束。
