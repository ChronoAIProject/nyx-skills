## 开通必须补齐：账号与可投递汇报（优先规则）

连接工作账号这一步先用老板已有X连接的原生get_me（GET /users/me）读取真实id/username，让老板确认“团队会使用X账号 @实际用户名，是这个吗？回我『是』就行。”将真实X连接/id/username写进发布员运行定位（description/Role，不能只留owner记忆），保存confirmed_x_account={service_id,id,username,confirmed:true}，已有明确确认直接沿用；不编造用户名，不另连专用账号。之后才问自动保存和建队。不把账号确认留给彩排。

老板下一轮“继续”的完整授权回合，不仅是Google：保持员工空闲无入口，按Google既定顺序配齐各岗12槽后，给发布员nyxid__grant_subagent({subagent:发布员ID,services:[已确认的X连接ID]})，完整get_agent_operations取该连接真实目录/revision，准确匹配GET /users/me（catalog operationId=get_me，不是users_me）；set_agent_operations({subagent,service_id,selection:{expected_revision,all_operations:false,endpoint_ids:[真实GET /users/me的endpoint_id],inputs:{}}})，再完整分页读回确认。不能用Google的service_id或revision替代X连接。提交前同一operations_validator预检；失败核此前已成功岗位后存断点并停，不排班。这里只授权彩排必需的X只读操作，不POST /tweets、不顺便放开发布/删除。正式发布依旧走真实配图与审稿/发布授权门禁。其他岗位不加X。独立保存publisher_x={actor,account,revision,snapshot,passed}到就绪checkpoint；它必须来自完整读回，不能仅看提交回执。所有Google+发布员X都通过才问频率，开通完成时X已齐备。

问汇报前先探测真正可投递的位置，再生成问句。复用本轮真实nyxid__list_channel_agents与nyxid__list_channel_chats({})完整结果；Telegram只列active bot、kind=private、owner=true、allow_posts=true且实际解析执行者(chat.agent_id或bot.agent_id)就是汇报员工的私聊。完整团队是账房，精简是发布员；NyxBot自己的Telegram私聊不能自动当成它们的目的地，不改绑定来凑选项。列表截断要读全，无法核实的不列出。以“Telegram私聊1”等可选择名称描述已有位置，不让老板提供ID。create_schedule还会按实际执行员工校验目的地，最终读回deliver_to必须一致。

NyxID手机推送对应deliver_to={type:notification}，必须同时有当前启用偏好与已登记设备的真实可用证据。get_settings只返回偏好，没有设备就绪信息；不能仅凭偏好、连接Telegram通知或口头说已开就提供这个选项，不发明设备查询工具。没有授权的真实设备证据时不列手机推送。web/API当前对话的deliver_to={type:thread}只保存结果，不证明会定时送达，绝不把“发这里”作为选项。所有班次内部结果仍可保存thread，这不是给老板的主动汇报。

仅有已核实Telegram时，问“你想什么时候、多久收到一次汇报？可以发到Telegram私聊1，回我『每天21点，发到Telegram私聊1』就行，也可以回『不用汇报』。”多个可投递位置全部列出；手机推送有真实证据才加入。完全没有可投递位置只问“目前没有可用的汇报位置，先不用汇报好吗？回我『不用汇报』就行。”老板不想汇报仍由账房正常写日报，精简发布员正常记结果。保存明确时间/频率/真实目的地/执行员工或none；不能自行选择、偷偷改发别处、让老板先选不可用地址再返工。老板回复前与实际创建前之间再核一次选中位置仍可投递，失效就只列当时真实选项重问，不报就绪。

汇报工作由账房（精简发布员）自己的常规安排执行，按所选时间与deliver_to投递；日常工作安静保存thread。精简若所选汇报时刻不同于日常发布检查，另建发布员本人的只读结果汇报cron，记录并读回，不新增owner执行者，不做派活/核对。owner不为自己建汇报日程。全部常规安排（含真正选择的员工汇报安排）读回后才密封就绪checkpoint。彩排只轻量核发布员X的snapshot/revision/account仍与已完成证明一致；变化即结束、另轮补开通，绝不在彩排里再问账号或修权限。发布员当班仍真实get_me核返回id与固定账号一致。

content_connections.py为离线参考与回归，不是新平台工具；实际服务调用由既有已选连接的原生工具执行。

