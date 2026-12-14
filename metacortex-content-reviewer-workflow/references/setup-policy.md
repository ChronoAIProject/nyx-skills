# 开通硬规则：先登记、只搭建

完整、精简、增长和兼容入口共用。先读当前setup_stage，只做本阶段；本节和setup-sequence.md为同源开通策略。

## 两次同意记录

要开始组队、让团队把成果自动保存到这个工作区吗？回我「同意，开始组队」

第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。保存固定建队问句、老板原话、工作区、Google连接，以及get_me返回的X连接/id/username，并按当前阶段续做。可照抄答案为“同意，开始组队”。明确拒绝或更换账号、工作区时按实际变化处理。

### 新员工服务配置步骤

第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。

1. 核对已保存的建队同意及账号接入同意。读取已有Google连接、已保存的X账号记录及build_checkpoint。核对员工services=[]、idle、无排队任务、无日程和频道入口；保存真实员工ID与精确pin。已有运行团队走升级入口。
2. 按现有连接set_approval_mode(false)，用list_approval_configs核对false。按部署表逐岗执行以下顺序，本岗通过后处理下一岗。
3. nyxid__grant_subagent({subagent:本岗ID,services:[已有Google连接ID],account_read:false})。随后get_agent_operations取完整目录/revision；用operations-d.json的rulesByRole填入真实员工、连接、12槽/日报/归档ID及目录endpoint ID，运行完整载荷预检。
4. nyxid__set_agent_operations({subagent:本岗ID,service_id:已有Google连接ID,selection:{expected_revision:刚读revision,all_operations:false,endpoint_ids:本岗完整端点集合,rules:[],inputs:本岗完整生成规则}})。
5. 完整分页读回到complete=true，逐项比较全部endpoint_ids、inputs、range、documentId、fileId、query/body和新revision；运行check_coverage及verify_setup，保存原生证据和本岗checkpoint，再处理下一岗。每个结果页/分片读一次并共享。
6. **Google 完成屏障**：先完成全部岗位的 Google grant、完整 operations 载荷、分页读回和 checkpoint；保存完整 Google 成功集合后，才能进入下一步。Google 已通过的岗位不因后面的 X 步骤失败而撤销或重做。
7. Google 屏障通过后，才用get_me实时核验已记录X账号；连接失效保留Google成功集合并停在发布员X待办。核验通过再按connections-reporting.md配置X连接：grant_subagent→GET /users/me的完整selection→set_agent_operations→完整读回，核对账号并保存publisher_x。用content_control.persist_x_account将get_me原始service_id/id/username写入ContentControl的verified_account，按CONTROL_COLUMNS生成位置并读回；各岗从同一记录派生账号。X失败时保留Google checkpoint，停在当前岗位；重试只从X步骤继续，不重做Google。
8. 真实拒绝、revision冲突、缺项、结果不明或读回失败：核对此前成功岗位，保存失败断点并结束；重试从失败岗续做。真实action card按返回执行。全员通过后进入频率和汇报选择，再创建员工常规日程。

bootstrap_team_operations/FreshSetup是离线参考，真实服务配置使用上述原生工具。

## 资源与选题职责

选题只原样登记在owner控制/开通checkpoint，交员工日程处理。即使标题写“用AI整理项目进度，先给团队看摘要”、老板说“先彩排/先给内部看”，也只是内容需求。开通按storage-d及work-orders建空目录、空工作单/表头/固定ID、12个空稿件槽（仅固定提示首行）、空日报和归档目录；复用资源须读回校验。员工自己的日程生产正文、摘要、配图、审稿和日报；owner只登记需求和搭建资源，不另建内容Doc、预览、样例或团队群。

## 按阶段收口

同意这轮完成员工/精确skill/完整设定，按profile-checkpoint.md核对本次成功返回和提交全文，保存写入凭据到build_checkpoint。全部成功后整条回复为“团队已经建好了，回我「把账号接给团队」，大家就开始干活。”，立即结束。下一轮老板说“把账号接给团队”或同义表达后执行服务配置步骤；全员通过后问频率/汇报，再建常规日程。全部通过先回“团队已经就绪，回我「彩排」就开始”，可另附“想每周按表现调整内容，可以回我「再请一位复盘分析员」”；不增加同意或必需步骤。彩排再下一轮，排完只回“彩排已经安排好，团队会接着做，结果会写进日报”，结束。

content_onboarding.py的围栏和对话回放是离线参考；实际调用以完整原生结果核对。
