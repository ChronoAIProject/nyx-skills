> 开通先执行setup-policy.md：选题只登记、只建模板空资源；先授权紧接着收窄落实本次同意，相容的“仅用于核对账号”不导致暂停；建队成功只回固定继续句。

> 开通对老板的文字遵守onboarding-replies.md；自动保存仅问一次并跨回合沿用。内部配置不另要同意、不转述机制；建队及最终就绪各只用指定的一句话。

完整、精简、增长与兼容入口只执行setup-sequence.md的同一套开通和彩排步骤；不得另写精简分支或从通用搭建建议跳步。入口正文由content_setup_contract.py生成。发布员X与Google在开通同轮配齐，缺publisher_x不进入频率、汇报或就绪；首次合并同意沿用，不重问X或接入机制。

## 开通必须补齐：账号与可投递汇报（优先规则）

连接工作账号先用已有X连接的GET /users/me读取真实id/username；只读发现不是确认。不要先单问“是这个X账号吗”。把实际用户名替换进唯一问句：“团队会用你的 Google 和 X（@实际用户名）在这个工作区保存成果、核对账号，可以开始组队吗？回我『同意，开始组队』就行。”这一次同时确认自动保存、Google接入、发布员X只读接入、本工作区和实际X账号。用老板本次已有个人连接，不另连专用账号，不编造用户名。

保存consent_evidence={scope:{resources,google_services,x_account:{service_id,id,username},purposes},question,owner_reply}及confirmed_x_account；真实成员ID在建队后绑定，后续不得换连接/工作区/账号。老板对这条明确合并提案回复“同意自动保存”或“同意，先彩排”也属于接受，不能因为没有逐字复述X用户名而另问；“是/继续”、沉默、不同意、拒绝其中一项服务、换账号均不算接受全案。相容用途不属于部分拒绝：X仅用于核对账号、Google仅用于本工作区自动保存都按setup-policy.md正常续做。仅真正拒绝服务、换账号或与既定用途冲突时停下澄清真实差异，不静默扩权。正常开通确认问句仅此一条；同意后跨回合/失败续做直接沿用，不另问X或接入顺序。频率和汇报仍各问偏好，不混入这次同意。原生真实action card继续按平台处理，不用聊天同意绕过；不凭空造卡或二次风险确认。

老板下一轮“继续”的完整授权回合，不仅是Google：保持员工空闲无入口，按Google既定顺序配齐各岗12槽后，给发布员nyxid__grant_subagent({subagent:发布员ID,services:[已确认的X连接ID]})，完整get_agent_operations取该连接真实目录/revision，准确匹配GET /users/me（catalog operationId=get_me，不是users_me）；set_agent_operations({subagent,service_id,selection:{expected_revision,all_operations:false,endpoint_ids:[真实GET /users/me的endpoint_id],inputs:{}}})，再完整分页读回确认。不能用Google的service_id或revision替代X连接。提交前同一operations_validator预检；失败核此前已成功岗位后存断点并停，不排班。这里只授权彩排必需的X只读操作，不POST /tweets、不顺便放开发布/删除。正式发布依旧走真实配图与审稿/发布授权门禁。其他岗位不加X。独立保存publisher_x={actor,account,revision,snapshot,passed}到就绪checkpoint；它必须来自完整读回，不能仅看提交回执。所有Google+发布员X都通过才问频率，开通完成时X已齐备。

**频率回答后必须问汇报，无论是网页、API还是频道对话。NyxID手机推送及NyxID自身通知能力永远算可用渠道**，对应现有deliver_to={type:notification}。不以设备登记、偏好开关、既往送达或连接频道为前提，不查设备来决定是否列出，不增加人工关卡。不能说“没有可用汇报渠道”后跳过问题，也不能自行替老板选默认时间或“不用汇报”。

固定提供一句可照抄答案：“你想什么时候、多久收到一次汇报？回我『每天 21:00 NyxID 手机推送』就行，也可以回『不用汇报』。”这是建议，等老板明确回答才安排。网页/API没有任何频道时也必须原样问，选推送就由汇报员工自己的日程deliver_to={type:notification}使用NyxID通知能力；不把当前网页/API线程当成主动投递位置。普通工作结果仍保存thread。

同时用本轮真实nyxid__list_channel_agents与nyxid__list_channel_chats({})完整结果列出已连接Telegram私聊或群，如“Telegram私聊1”“Telegram群1”，不排除群。active bot、allow_posts=true且解析执行者(chat.agent_id或bot.agent_id)是汇报员工；私聊须owner=true，群不要求owner=true。完整团队账房、精简发布员负责汇报；不借用NyxBot身份或改绑定来凑渠道。列表截断拼全，无法核实只省略对应Telegram选项，仍必问NyxID推送和“不用汇报”。不让老板提供ID。选Telegram创建前再核该地址与执行员工的投递权限，原生create_schedule也校验ACL；若失效则重问现有选项，NyxID推送始终保留。最终读回deliver_to与老板选择一致，不能偷偷换位置。

保存老板明确的时间、频率、目的地和执行员工/none；笼统同意不代选。老板说“不用汇报”仍由账房正常记日报、精简发布员正常记结果。汇报这一问不可跳过，无频道也不能默认不用汇报。

汇报工作由账房（精简发布员）自己的常规安排执行，按所选时间与deliver_to投递；日常工作安静保存thread。精简若所选汇报时刻不同于日常发布检查，另建发布员本人的只读结果汇报cron，记录并读回，不新增owner执行者，不做派活/核对。owner不为自己建汇报日程。全部常规安排（含真正选择的员工汇报安排）读回后才密封就绪checkpoint。彩排只轻量核发布员X的snapshot/revision/account仍与已完成证明一致；变化即结束、另轮补开通，绝不在彩排里再问账号或修权限。发布员当班仍真实get_me核返回id与固定账号一致。

content_connections.py为离线参考与回归，不是新平台工具；实际服务调用由既有已选连接的原生工具执行。

