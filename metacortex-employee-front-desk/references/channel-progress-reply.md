# 对客员工：先打开平台等待提示

仅用于前台、社群和门店接待中的这两位；在创建/绑定员工后、真实来宾试用之前检查。先读当前完整Profile；已为true就直接复用，不让老板重复操作。假值或缺值不当通过。每位员工分别核对，组合不能只核对其中一位。

线上v0.78 / 898fdf24没有NyxBot对话工具能写channel_checking_notice；nyxid__update_subagent不接受此字段。它属于“平台要求本人操作”，不构造新工具、不用老板token代写、不绕过first-party校验。

用实际员工ID生成已验证前端的相对路径 /assistant?agent=<URL编码员工ID>&details=overview，或在当前已知NyxID前端origin下形成完整直达链接。不要猜域名；nyxid__settings_link({area:"profile"})指向老板个人账户设置，不是员工Profile，不能替代。不得让老板去后台查故障。

只给资料页链接与一个操作问句：
“能打开这位员工资料的 Profile，把『Channel progress reply』打开并保存吗？客人等回复时会先收到一条提示，开好回我『开好了』就行。”
组合一次列出两位员工各自的直达链接，明确两位都打开并保存，再回“开好了”；如一位已为true只请老板操作另一位。不给老板解释计时器、字段或实现。已有开放选择保持，不因这一项自动开放。

老板回复后用nyxid__list_subagents完整结果按实际员工ID唯一匹配，要求该行含完整description、persona、channel_checking_notice且值为true。898fdf24的维护者AgentSummary含此布尔字段，使用者简略视图不算完整。遵守既有1.6完整资料规则：有ref先read_tool_result读完所有part；真正截断只在内部重试最多两次，不能把缺字段当false、缓存或“开好了”当证据。若已有合法授权的只读GET /api/v1/assistant/nyxagent/agents/{id}通道，也可读取完整agent字段；不存在的REST桥不编造成工具。仍无法完整核对只给老板一句能做的事，例如“能回我『继续』吗？我接着帮你安排好。”不说截断、核对过程或报错。未核对true不进入客人试用，不宣称这一项完成；其他已可用业务不暂停。

内部平台事实：默认false；仅first-party human可PATCH /api/v1/assistant/nyxagent/agents/{id} {"channel_checking_notice":true}，由assistant_team_service::set_channel_checking_notice保存。模板与本次发布不调用这个PATCH。

平台提示语固定为英文“Got it, let me check and get back to you.”，不能承诺发送中文“正在查”。开启后，仅渠道回合已启动超出skill读取/工具发现的实际外部工作、且执行至少5秒仍未结束时，平台计时检查才可能发送一次；网络投递会再延迟，不保证恰好5秒。FAQ读取或纯工具发现本身不触发；定时任务与app内对话不触发。提示由平台发送，员工不要自行复制/重发、不改Persona硬塞提示；最终业务回复仍按真人口吻。以上只放Details，对老板不展开解释。

源码固定898fdf24：docs/chat/09-nyxbot-orchestrator.md:1758；backend/src/services/assistant_links.rs:113；backend/src/handlers/assistant_team.rs:1941,3758,3832；backend/src/services/assistant_team_service.rs:1820,2859,3268；frontend/src/components/assistant/nyxbot-agent-details.tsx:655,855（Overview/Profile）。
