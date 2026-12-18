> 开通先执行setup-policy.md：选题只登记、只建模板空资源；逐岗提交完整载荷并读回核对；建队成功只回固定接账号句。

> 开通对老板的文字按onboarding-replies.md使用本阶段固定句；同意记录跨回合沿用。

完整、精简、增长与兼容入口只执行setup-sequence.md的同一套开通和彩排步骤；不得另写精简分支或从通用搭建建议跳步。入口正文由content_setup_contract.py生成。先完成全部Google并保存独立checkpoint，再补发布员X；X失效不撤销或阻塞其他岗位Google，X只停本服务步骤，Google及其他配置继续；同意记录按当前setup_stage沿用。

## 开通必须补齐：账号与可投递汇报（优先规则）

连接工作账号先用已有X连接的GET /users/me读取真实id/username，保存get_me原始返回值及连接ID。组队与自动保存只问固定一句：“要开始组队、让团队把成果自动保存到这个工作区吗？回我『同意，开始组队』”。使用老板已有个人连接。

保存consent_evidence={context:{resources,google_services,x_account:{service_id,id,username}},question,owner_reply}及get_me核实的账号。第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。对“同意自动保存”“同意，开始组队”“同意，先彩排”记录原话并续做。“是/继续”、沉默或明确拒绝不是本阶段的组队同意。工作区、连接、账号发生真实变化时核对配置记录；频率和汇报各自保存老板选择，真实action card按返回执行。


老板下一轮“把账号接给团队”时，先完成全部Google；本轮get_me实时重核放在Google checkpoint保存之后。X连接失效只记录发布员X待办，不阻止全员Google。完整授权回合：保持员工空闲无入口，按Google既定顺序配齐各岗12槽后，给发布员nyxid__grant_subagent({subagent:发布员ID,services:[已确认的X连接ID]})，完整get_agent_operations取该连接真实目录/revision，准确匹配GET /users/me（catalog operationId=get_me，不是users_me）；set_agent_operations({subagent,service_id,selection:{expected_revision,all_operations:false,endpoint_ids:[真实GET /users/me的endpoint_id],inputs:{}}})，再完整分页读回确认。不能用Google的service_id或revision替代X连接。提交前同一operations_validator预检；失败核此前已成功岗位后存断点并停，不排班。这里只授权彩排必需的X只读操作，不POST /tweets、不顺便放开发布/删除。正式发布依旧走真实配图与审稿/发布授权门禁。其他岗位不加X。独立保存publisher_x={actor,account,revision,snapshot,passed}到就绪checkpoint；它必须来自完整读回，不能仅看提交回执。先保存全部Google已完成的checkpoint，再试发布员X。X连接失效保留Google成功集合，只有发布员X待补；重试轻量核Google成功记录，只续X，不重新配置Google。Google通过后问频率和汇报；X按实际状态记录，真人承诺恢复时到X步骤等待。

**频率回答后必须问汇报，无论是网页、API还是频道对话。NyxID手机推送及NyxID自身通知能力永远算可用渠道**，对应现有deliver_to={type:notification}。不以设备登记、偏好开关、既往送达或连接频道为前提，不查设备来决定是否列出，不增加人工关卡。不能说“没有可用汇报渠道”后跳过问题，也不能自行替老板选默认时间或“不用汇报”。

固定提供一句可照抄答案：“你想什么时候、多久收到一次汇报？回我『每天 21:00 NyxID 手机推送』就行，也可以回『不用汇报』。”这是建议，等老板明确回答才安排。网页/API没有任何频道时也必须原样问，选推送就由汇报员工自己的日程deliver_to={type:notification}使用NyxID通知能力；不把当前网页/API线程当成主动投递位置。普通工作结果仍保存thread。

同时用本轮真实nyxid__list_channel_agents与nyxid__list_channel_chats({})完整结果列出已连接Telegram私聊或群，如“Telegram私聊1”“Telegram群1”，不排除群。active bot、allow_posts=true且解析执行者(chat.agent_id或bot.agent_id)是汇报员工；私聊须owner=true，群不要求owner=true。完整团队账房、精简发布员负责汇报；不借用NyxBot身份或改绑定来凑渠道。列表截断拼全，无法核实只省略对应Telegram选项，仍必问NyxID推送和“不用汇报”。不让老板提供ID。选Telegram创建前再核该地址与执行员工的投递权限，原生create_schedule也校验ACL；若失效则重问现有选项，NyxID推送始终保留。最终读回deliver_to与老板选择一致，不能偷偷换位置。

保存老板明确的时间、频率、目的地和执行员工/none；笼统同意不代选。老板说“不用汇报”仍由账房正常记日报、精简发布员正常记结果。汇报这一问不可跳过，无频道也不能默认不用汇报。

汇报工作由账房（精简发布员）自己的常规安排执行，按所选时间与deliver_to投递；日常工作安静保存thread。精简若所选汇报时刻不同于日常发布检查，另建发布员本人的只读结果汇报cron，记录并读回，不新增owner执行者，不做派活/核对。owner不为自己建汇报日程。全部常规安排（含真正选择的员工汇报安排）读回后才密封就绪checkpoint。彩排只轻量核发布员X的snapshot/revision/account仍与已完成证明一致；变化即结束、另轮补开通。发布员当班仍真实get_me核返回id与固定账号一致。

content_connections.py为离线参考与回归，不是新平台工具；实际服务调用由既有已选连接的原生工具执行。



## 手机推送开通提醒

老板选NyxID手机推送后，仍按选择安排员工汇报。用已有nyxid__get_settings（若当前目录可用）只读notifications.push.automation_result；这是消息种类偏好，不含全局push_enabled或设备登记状态。旧目录没有该工具时跳过这一次读取，不搜索源码、不换账号、不新增平台接口。通过nyxid__settings_link({area:"notifications"})取得账号手机通知设置页；已核实路径/approvals/settings。若种类偏好关闭，或尚没有全局手机开关/设备已开启的真实证据，在开通这轮、最终就绪句之前提醒一句：“要在手机上收到日报，请在[NyxID 通知设置](工具返回url)打开手机推送，并允许手机接收 NyxID 通知。”不要把未知说成已关闭，不承诺送达，不替老板改设置，不等回复，不省略或取消NyxID推送选项。需要开启种类偏好时同时给get_settings返回的notifications设置页；不以页面打开作为开通门禁。提醒后常规安排及就绪门禁照做，最后一句保持固定READY。

开通必须执行control-account.md：get_me原始账号保存至ContentControl.verified_account并读回，各岗共用。仅存consent_evidence或publisher_x还不算账号已登记。

第二代四岗集成以role-setup.md为优先。X不可用只停X相关，不停Google或内部彩排；核实的账号可留作identity但status=unavailable，不伪造get_me成功。Google配置用workspace_operations.py的content_rules合并固定档案/知识/FAQ只读，写权限仍原槽不变。公司档案必须按workspace-v2同一份建立且填实际resource_bindings，不能只保留owner记忆。
