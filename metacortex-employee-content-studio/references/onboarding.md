# 从零开通：按此顺序续做，不能跳步

本节优先于彩排说明和通用团队建议；owner NyxBot只搭建，员工自己工作。先识别当前阶段，再只加载该阶段材料；不用反复读所有岗位skill。首次开通不执行员工空班入口。持久保存setup_stage和下列已核实结果，跨老板回合续做，不重建资源或员工。

1. **选工作区**：沿用品牌不等于沿用旧工作单。老板说“沿用本店，用新的工作单，从零组新团队”就保留品牌资料，只新建空工作区，员工等同意后的建队回合再创建，不迁移旧团队。只初始化空表头、12个固定槽及只读首行、空日报、归档目录、成员映射；此时不写稿件、审稿、彩排材料或日报正文。团队协作不需要群，不建群或发群消息。
2. **连接账号并取得同意**：先按connections-reporting.md读取现有X账号并让老板确认实际用户名，保存连接ID/id/username，已有确认沿用。不能等到彩排再问账号。随后问“要让团队自动保存工作成果吗？回我『同意自动保存』就行。”可同时记录首轮模式rehearsal。老板说“同意自动保存，先做内部彩排”只设置consent=true、first_run_mode=rehearsal，接下来只执行第3项建队回合；不是开始彩排。配图不可用的彩排选择也只记录模式，不能缩短开通。
3. **建队回合，必须结束**：老板同意后，确认自动保存的set_approval_mode(false)并list_approval_configs读回；已经false就不重复设置。以已知部署根GUID逐岗preview一次取得精确pin，spawn时services=[]、不传task、完整description/Role与persona/Persona一次填入；读取技能revision、装精确pin、写后完整核对。保存真实员工ID/精确pins与revision/完整设定核对结果到build_checkpoint并读回，失败从本岗续做，不重建成功岗。全队建好只回复“团队已经建好，回我『继续』我把大家的工作安排好”，立即结束本轮，零后续工具；不能接着grant、set_agent_operations、排班或派活。多回的只有这句“继续”，不是再征同意。
4. **下一轮逐岗完整授权**：只在老板回“继续”后执行，不再建员工或重装技能；先按已保存build_checkpoint逐岗一次限定pin/revision探测，变化就修建队断点，不启动授权。使用老板已有Google连接，不另连“专用账号”。按setup-gate.md唯一顺序执行：已建员工services=[]且不传task，核实空闲、无排队/日程/入口后，确认自动保存的set_approval_mode(false)读回false；逐岗grant_subagent→get_agent_operations取目录/revision→完整12槽selection预检→set_agent_operations→完整读回资源门禁；本岗通过才授下一岗。平台不支持先operations或原子合并；上述空闲搭建顺序是安全的，照做，不要停下来问老板。不得现场读源码、另连账号绕行或向老板解释平台机制。某岗实际失败先核成功岗、存断点，保持无任务无日程，不跳步不派活；下轮续做，成功岗只核不重写。Google所有岗位和发布员X GET /users/me的原生grant、限制及完整读回都通过，publisher_x和账号确认已保存，才进入第5项。发布员X按connections-reporting.md执行，不能漏配。“按标准做法配好”不代表频率/汇报选择。
5. **问工作频率**：已有明确选择沿用；否则只问“先每天9点、13点、17点各工作一轮，每天额度区间：按实测更新。想先这样安排吗？回我『每天三轮』或你想要的时间就行。”等老板回答，保存work_frequency_choice，才进入第6项。不能因“先彩排”省掉问题，不能自行采用默认；笼统“好”“按标准做法”不算频率答案，继续问同一句。
6. **必问汇报，始终提供NyxID推送**：频率回答后无论网页/API有无频道，都必须问“你想什么时候、多久收到一次汇报？回我『每天 21:00 NyxID 手机推送』就行，也可以回『不用汇报』。”NyxID手机推送和NyxID自身通知永远算可用渠道，不要求设备或既往送达证据。按connections-reporting.md同时列出已连接且汇报员工可投递的Telegram私聊或群；探测失败只省略相应Telegram项，不能跳过汇报问题。等明确回答保存时间、频率、目的地和员工执行者/none，笼统同意不代选。选Telegram创建前再核仍有效；NyxID通知无需设备门槛。完整账房、精简发布员负责汇报，不建owner汇报/核对。“不用汇报”仍记日报/结果。
7. **常规班次与收口**：两项回答都有后，按schedule-plan及schedule-reconcile为每位员工建自己的cron，agent必须显式为该员工，核对完整清单及频率、汇报/暂停选择；未通过不报开通完成。保存资源/成员/精确pins/Google完整授权证据/发布员X及已确认账号/真实汇报位置或none/偏好/cron映射及就绪checkpoint并读回。最后只回“团队已经就绪，回我『彩排』就开始”，立即结束本轮，零后续工具。即使开通第一句就要求彩排，也不创建at或工作请求，不发出内容，不等员工。

老板下一轮单独说“彩排”/“加急”才按phases.md第二阶段轻量核就绪证明，清理、算容量、预留请求、建员工at并最终读回后结束；checkpoint缺项或变化不得在第二阶段临时补开通。各员工自己的定时任务接力，不依赖owner在线。

## owner写入与协作边界

禁止nyxid__create_group、nyxid__post_to_group、update_group/add_group_members等变体及post_to_chat派活；同样禁止message_subagent、wait_for_subagents、run_schedule_now及list_notifications等待轮询。已有群也不使用，不把派活改名成“内部彩排/虚构项目/八岗交接”。失败、权限不足、未排班、老板说“先彩排”都不是例外。

owner只保留搭建所需的结构写入（新建资源的空表头/固定ID/只读首行）及控制写入（ContentControl、ContentMembers、ContentSchedules、checkpoint；第二阶段的空槽请求绑定）。不能代员工写稿件、来源、配图、审稿结论、媒体回执、结果事件、归档业务记录、彩排材料或日报正文。尤其同意后不再docs_batch_update_document写任何团队Doc；空日报由账房首次运行再写。日报不能当作“临时彩排工作区”。员工业务写入只在员工自己的日程发生。老板问结果时owner只读后回答。

参考content_onboarding.py为离线状态机/调用围栏，不是NyxID新工具或已安装运行时。适配器必须读真实API、拼全结果，再传证据；不能以提交值、口头承诺或单个passed布尔代替完整核对。


每个回合单独按call-budget.md核算，包含开场、全部工作区初始化、8岗创建/精确pin/完整Role与Persona、下一轮完整授权、偏好与常规日程；禁止用授权回合预算冒充整段开通。创建与授权两个回合严格分开，不能凭估计还够就合并。精简/增长同样分轮，预算按实际岗位数重新算。


X连接确认、发布员完整只读授权、真实汇报位置三项按connections-reporting.md；任何一项缺失不得报开通完成。
