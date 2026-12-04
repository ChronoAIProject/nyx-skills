# Operations完整载荷校验：固定NyxID dev

依据dev提交`8d9eead0`，源码摘要和行号见gallery/research/operations-validation-1.18.json。只镜像现有实现，不新增平台能力。工具叫nyxid__set_agent_operations，输入字符串上限字段是max_length，不是max_chars。

## 静态规则清单

1. 工具参数封闭，仅subagent/service_id/selection/acknowledgement_id；标识字符串1–64字符。selection仅expected_revision、all_operations、endpoint_ids、rules、inputs、contract_digest；revision必须非负i64，保存还需能+1；端点ID1–64字符，digest/ack1–64，不凭空要求UUID/hex格式。endpoint_ids与rules合计≤256；all_operations不能混端点、rules或非空inputs。所有JSON类型严格区分bool/int、i64/usize，未知键拒绝。inputs每个key必须是已选端点ID，一个端点只有一个inputs；重复ID会去重。端点存在时禁止显式rules，不能拆成无约束规则绕上限。
2. endpoint须在该连接或其catalog service目录中且active，method规范化后仅GET/HEAD/OPTIONS/POST/PUT/PATCH/DELETE；path_template≤2048 UTF-8字节、以/开头，无空格/查询/fragment/反斜线/%/控制字符/重复斜线/尾斜线/点段。变量是整段{ASCII字母数字或下划线}，可带:字母数字verb；无通配/[]()/|。参数级path约束只限path参数，名称须存在于模板，不重复，类型仅multi_segment/sheets_a1_range。显式scope rule不能指定target或参数语法；本项目始终选真实端点ID。
3. inputs仅path/query/body。path≤16项，key必须是模板变量；只接受exact/one_of字面字符串，one_of1–100；值禁止/、点段、空值、非canonical ASCII或超过2047字节。query≤32项；key非空≤128字节，只能ASCII字母数字_-.，拒绝_nyxid前缀和access_token/oauth_token/key/callback/uploadtype/upload_protocol/httpmethod/method/_method；每项仅required布尔（默认false）和rule。exact/one_of必须string，one_of1–100；query还能用max_integer/max_length，工具要求非负i64；alt只允许json。query为闭集。
4. GET/HEAD禁止body规则。JsonShape是原生tagged type封闭词汇，不能使用JSON Schema/max_chars替代：object≤64属性、键非空≤256 UTF-8字节、required只能指已定义键；array.max_items为usize且≤1000；string.max_length为usize且≤65536；integer的minimum/maximum是i64且min≤max；number另外max_fraction_digits≤12；boolean、exact、one_of（1–100任意JSON值）。最大深度12、最多512个schema节点；nullable或额外字段不得自行添加。实编交叉检查确认serde的unit Boolean变体会忽略额外字段；离线原生层保留此行为，项目层额外拒绝无用字段，当前生成载荷不受影响。
5. 下游调用另限JSON body≤65536 UTF-8字节、query原始编码≤8192字节；body须application/json、非空且符合closed shape；重复JSON键/重复query键/非法转义拒绝。string实际按Unicode字符数；最坏body按每字符6字节JSON转义计算，不能用max_length冒充字节限额。
6. 管理工具的JSON-RPC请求不是Google写入：MCP由proxy_max_body_size限制，dev默认100MiB，可由PROXY_MAX_BODY_SIZE修改。REST operations是first-party human的Axum Json入口，工具schema和真人REST入口不要混用。本项目额外将完整MCP envelope限制为256KiB，并对每条规则one_of保留10值余量（≤90），每个max_length必须有精确路径/数值/用途推导依据，每条body最坏≤64KiB。

## 离线和现场门禁

operations_validator.py校验完整工具参数；operations_preflight.py生成完整8岗+精简reviewer九个Google selection的开通/升级载荷（实际目录端点ID，独立的12槽资源fixture，不使用私密资料）。operations-limits.json与content_limits.py给出逐字段依据，content-bounds.md给出超长内容处理；samples不是线上授权证明。开通/升级必须把真实资源/员工/服务ID及完整分页目录代入build_payload再次运行，新增其他服务selection同样预检；已有其他服务不重写。unknown endpoint/错service/inactive、缺槽、过宽写、截断或revision冲突均不调set。不能用目录可选端点冒充已授。

动态检查不能离线伪造：feature enabled、agent存活及owner/org维护资格、连接grant、当前revision/端点契约、widening确认、一次性ack exact retry_arguments、contract_digest匹配、每员工≤256 scoped services、BSON编码/数据库事务及线程权限同步。离线报告明确列pendingLiveChecks；这些继续由NyxID处理，并完整分页读回确认实际保存。

完整团队迁移使用migrate_team_operations：全部完整载荷先预检；成功岗保存checkpoint，任何一岗失败先读回确认前面成功的岗位，然后停、不排班、不消息派活、不报告完成。重试成功岗只读不重写，从失败岗续做；未知结果先读回，已经等于目标不重复写。全部verify_setup通过才恢复入口。对老板只说业务结果和一个下一步，内部诊断不外泄。


### 升级调用预算

遵守call-budget.md：同轮授权预检视图复用，不在替换前重读；替换后完整读回一次。已成功checkpoint只在snapshot、revision和目标规则不变时轻量核对；其余完整分页。分片每个ref/part只读一次，结果跨检查共用。日程清单同阶段复用，发生删除/修改后和短班创建后完整刷新。所有安全门禁保持，失败不排班、不派活、不等待。先估算完整路径（含结果分片）是否严格小于200；不能声称全部账号有同一上界。两阶段已批准，按phases.md分两个回合，不在第二阶段升级。
