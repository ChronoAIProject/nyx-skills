# v0.78 来宾写表开通与核对

主流程是老板在 NyxBot 对话里回一句同意，由个人 owner NyxBot 设置服务审批并读回。网页手填精确规则只在老板主动要求更细控制时使用，不是默认前置步骤。本文是内部运行指引，不向来宾展示。

## 主流程：先问一句，等待真实同意，再设置和读回

前台在老板给完规则后、建员工之前问：“为了让前台直接帮客人订好，需要允许它自动登记到预约表，回我『好』就行”。社群在建员工前问：“要让社群员工自动记录问题和跟进事项吗？回我『好』就行”。需要老板回应的消息以该问句收尾；等可信老板真实回答。选模板、沉默、来宾回答均不替代这次同意；已明确同意同一连接、同一岗位范围可复用，不重复问。

先核对普通 operations：只给本公司表格 ID 的 get/append/update 端点及输入限制，append=RAW+INSERT_ROWS、update=RAW；删除类操作不在员工 operations 中，Role 规定“删除先问老板”。不扩大 service grants，不选 all_operations，不增加 Drive 搜索。审批开关是服务级设置，不是表格级：目录型 Google 连接的策略按 catalog 服务归并；员工实际可用范围仍由精确 operations 限制，不能把审批开关当资源授权。

用 nyx__list_connected_services 核验该老板的 api-google-workspace UserService 连接ID；不能把 slug 或表格 ID 当 service_id。先 nyxid__list_approval_configs 读原模式，保留 per_request/grant；不存在 override 时用 per_request。老板同意后调用现有工具：

```json
{"service_id":"<verified-google-connection-id>","approval_required":false,"approval_mode":"per_request"}
```

以上为 nyxid__set_approval_mode 参数。approval_mode 是 v0.78 必填项，已有 grant 就改填 grant，不无故变更。可通过技能已声明的 nyx__call_tool 调用 native 工具：tool_name="nyxid__set_approval_mode"，arguments_json 是上述对象的 JSON 字符串。随后 tool_name="nyxid__list_approval_configs"，arguments_json="{}" 读回，按已核验的连接/catalog service_id 匹配，必须确认 approval_required=false。不能用不相关连接的 false 代替；列表若截断须取得匹配项再判断。

若平台返回原生确认卡，按原卡引导老板，不伪造 acknowledgement_id，不绕过平台策略。只收到“好”、调用返回成功但没读回、读回仍为 true 或找不到该项，都不算配置通过。主流程不要求老板去网页手填规则。

前台创建前硬关卡：老板给完规则、表格和连接核验后、任何spawn_subagent/update_subagent保存前，问“为了让前台直接帮客人订好，需要允许它自动登记到预约表，回我『好』就行”，等真实同意后立即set_approval_mode(approval_required:false，沿用必需approval_mode)并list_approval_configs匹配连接ID回读false；不是false、找不到或失败就不创建/开放前台，不继续第4步，不提供“自动确认/我来确认”选项。不允许过渡版/人工确认版设定；第一份description/Role即为完整正式自动预约，含码、取消、改约、事件折叠和直接工具参数。拒绝时只向老板说明“前台还没开通，等你想让它自动办理时告诉我就行”，保存选择，不反复催问，不建半成品员工。社群同样先问自动记录、同意后设置并读回false，才建正式社群员工。

社群同样在创建前等真实同意并读回false；不同意/未答/失败不创建或开放，不能假称已保存。前台不同意不建员工，不保存任何过渡版。主流程不要求老板去网页手填规则。

## 来宾级别与运行设定保持精确

渠道能力调用 nyxid__set_guest_access，参数如下，替换实际 subagent，省略 selection：

```json
{"subagent":"<actual-specialist>","services":["api-google-workspace"],"access":"all"}
```

list_subagents 读回 guest_access=all；get_agent_operations 完整分页核对普通端点、资源 ID 和输入限制未变。已经保存的独立 guest selection 仍会相交，核实具体限制，不在功能未启用时重试写 selection。all 不等于 Google 全操作，也不绕过审批。

description/Role 必须含实际表格ID、具体工具名、RAW/INSERT_ROWS、分页列映射与完整流程，来宾不依赖私有记忆或 skill，不加 drive_list_files。替换实际值后检查 description≤2048，必要时压缩而不删运行必需内容。对来宾绝不提文件、ID、工具、版本、来源或内部流程。

## 自动模式的真实验收

前台第5步须由不同 Telegram 账号真实来宾查余量、append、重复返原码且不重复写、凭码加称呼append取消事件并核对释放；NyxBot 读表核对唯一记录、事件和容量释放。社群实际完成问答记录 append、未知待办 append 和本次记录 update，且拒绝私有信息。来宾会话、activities 和表格三者一致才通过；店主或内部员工测试不能替代。前台无同意不创建；社群同样无同意不创建，不冒充自动服务可用。员工日常不逐笔给老板发消息，汇报仍按老板选定时间或不用汇报。

## v0.78 工具与源码边界

assistant_account_tools.rs schema：set_approval_mode 要 service_id、approval_mode，支持 approval_required=false；dispatch_approvals 调用 set_config 并保留原 granular fields。list_approval_configs 返回 service_id、service_name、approval_required、approval_mode，足够核对本流程开关，不包含完整规则。mcp_transport.rs 的 handle_meta_call_tool 支持 nyxid__ native 路由，因此无需改变已发布技能的 tool-list。approval_service.rs 的 resolve_service_config_update 保留已有 rules/default_effect；approval_policy.rs 优先匹配规则。

## 可选高级做法：老板主动要求精确规则时才提供网页

用 `nyxid__settings_link({area:"approvals"})` 得到当前站点的直达链接，线上路径为 `/approvals/settings`。不杜撰预选服务或预填规则的 URL 参数。先读取/核对现有策略，再给只针对客户实际表格的填好值；不让老板猜 ID 或规则。

问句示范：“能打开[写入许可设置]，选 Google Workspace，再到『Advanced / 高级』按下面填好的设置保存吗？其他设置保持原样，完成后回我『好了』就行。”

页面已有 Google 条目就在 Advanced 中添加规则；没有则用 Add Override 新建，按原全局模式保留未匹配请求的行为后进入 Advanced。两条本表规则放在可能匹配的旧规则前（first match wins），原规则之间的顺序不动：Effect=Auto allow；Methods 分别为 POST 和 PUT；Resource pattern 分别填下面两条；Verbs 留空（任意），Mode 沿用原模式。每个实际需要写入的表各一对。前台覆盖请求、事件、待办所在预约表；社群覆盖问答/处理记录与待办表，两个 ID 相同则去重。只允许表内 values 操作，文件/表结构/删除都不增加许可。

```json
[
  {"methods":["POST"],"resource_pattern":"/v4/spreadsheets/<sheet-id>/values/*:append","verbs":[],"effect":"auto_allow","mode":"per_request"},
  {"methods":["PUT"],"resource_pattern":"/v4/spreadsheets/<sheet-id>/values/*","verbs":[],"effect":"auto_allow","mode":"per_request"}
]
```

`<sheet-id>` 必须换成本公司已核验实际值，不是字面占位，也不是 `*`。这里仅 range 段通配，sheet ID 和方法固定。审批匹配不含 query，不能把 RAW/INSERT_ROWS 当审批路径条件；它们由普通 operations 输入约束保证。不要加 verbs=write，update 可能被分类为 destructive；空 verbs 不妨碍 PUT 精确匹配。

保留未匹配行为：已有 override 的规则、mode和default按原样保留；旧无规则、default为空时，approval_required=true对应默认 require_approval，false对应auto_allow。已有规则而default为空时原语义是auto_allow。没有override且全局writes_only时，须保留一条 verbs=[read] 的auto_allow和默认require_approval；全局all用默认require_approval；off已无需新增许可。不能用“加了规则后未匹配自动允许”的默认值放宽其他请求。目录型Google的策略按catalog服务归并，会影响同目录的其他连接，所以必须固定本表路径并保留其他规则。

## 可选高级做法：CLI / REST 精确规则（老板执行）

先由已获准的现有只读能力读取 `GET /api/v1/approvals/service-configs` 的完整 rules/default_effect，并读 `GET /api/v1/notifications/settings` 的 global_approval_mode；只看 native 摘要不足以形成安全写入方案。没有这种读取能力时，请老板提供 `nyxid approval service-configs --profile <owner-profile> --output json` 的无凭据结果或页面规则内容，再核对。不要索取 access token。

CLI 的 `<connection-id>` 使用本公司已验证的 Google UserService ID；目录服务也可使用对应 catalog ID，后端会归并。新规则示例（不是完整覆盖命令）：

```sh
nyxid approval set-config '<connection-id>' --profile '<owner-profile>' \
  --rule 'effect=auto_allow;methods=POST;path=/v4/spreadsheets/<sheet-id>/values/*:append;mode=per_request' \
  --rule 'effect=auto_allow;methods=PUT;path=/v4/spreadsheets/<sheet-id>/values/*;mode=per_request'
```

**--rule 会替换整份 rules，不是追加。** 实际命令须把所有旧规则按原顺序作为后续 --rule 保留，沿用原mode，并显式给出保持原语义的 --default-effect。上面片段不能直接用来覆盖已有配置。可由开通能力包 references/guest_policy.py（仓库 gallery/guest_policy.py）的离线规划器 生成保留原策略的请求正文和完整规则参数；它不读凭据、不联网、不执行保存。

REST 是 `PUT /api/v1/approvals/service-configs/<connection-id>`；body 有 approval_required、approval_mode、rules、default_effect 四项，rules传“本表新规则 + 全部旧规则”，按上述原策略补齐默认值。写后重新GET完整规则，对比只增加/复用目标表规则，其他规则、模式和语义未变。不能把一次临时 grant 当成永久auto_allow。

## 可选精确规则的完整读回

老板说“好了”后，owner NyxBot须取得完整保存后规则，逐条比对实际表格ID、方法、路径、effect、优先顺序和未匹配语义。优先用当前已有且获准的只读REST/浏览器能力；没有时，问：“能把刚才页面里保存的规则内容复制给我核对一下吗？也可以把我给你的只读检查命令结果贴回来。”只读命令为 `nyxid approval service-configs --profile <owner-profile> --output json`，不包含令牌。标明证据来自老板提供的读取结果，不能声称native摘要已经读到了完整rules。

随后真实来宾回合验证写入，并由NyxBot用已授权Sheets get读表核对。前台第5步必须完成查余量、append、重复返回原码、凭码加称呼append取消事件并核对释放、容量释放；社群必须完成问答记录append、未知待办append、本次记录update和私有资料拒绝。会话activities、业务表和来宾收到的结果须一致。内部员工或店主问答成功、老板口头说已保存、仅create配置成功都不能替代；选择高级规则时无完整规则证据不标高级配置通过；默认开关流程只需对应approval_required=false读回和实际来宾写入证据。不以本地validate/测试冒充线上验收。
