# 第 3 步：接账号和渠道

第 3 步的结果：所选岗位要用到的账号和渠道，用户接好了的都**真的调通过一次**；没接的，用户明确说了"先跳过"，并写进开通记录。只发了链接、没验证的，不算接好。

**对客户只说步骤。** 发给客户的，只有下面「发给客户的步骤」里那几行：照着点、照着填，最后一步是让你能验证的动作。不解释为什么要这样设置，不提别的账号、别的应用、平台内部的情况，也不预先提醒"可能会出什么错"。出了问题，照「排错」查，只告诉客户下一步做什么。

## 先列清单（第 3 步的第一轮）

1. 把用户选的每个岗位 `roles/<岗位>/onboarding.yaml` 里的 `setup` 合在一起，同一个 `item` 只列一次。顺序按下面「接哪些」表的顺序。
2. 用 `nyx__list_connected_services` 和 `nyxid__list_channel_bots` 查用户已经有的，已有的标"已接，待验证"。
3. 回复用户一张短清单，每项一行：
   `<序号>. <名称> —— 给 <哪位员工> 用来 <干什么>；大约 <几> 分钟`
   最后只问一句："先从第 1 项开始，可以吗？有想先跳过的也可以说。"
4. 写开通记录：每项一行，结果"待接"。

## 一次只做一项

每一项都按下面的顺序做，做完这项再开始下一项：

1. **发步骤和链接**：把「发给客户的步骤」里这一项的几行原样发给他（`<…>` 换成实际值），带上 NyxID 的链接（按「接哪些」表调工具拿到）。key、token、Client Secret 一律在链接页面里填，**不在对话里收**；用户要往对话里贴，就说"请填在刚才那个页面里"。
2. **等他完成**：有 `connect_link_id` 的，用 `nyx__wait_for_connection` 等（每次最多 120 秒，等不到就请他好了回一句"好了"）；没有的，等他说"好了"。
3. **验证**：照「接哪些」表"怎么验证"那一列真的调一次。通过了才在开通记录里写"已接 · 已验证"和证据（账号名、服务器名、机器人名），回复用户一句"<名称>接好了"，接着下一项。
4. **没通过**：按「排错」找对应的情况，只把那一个下一步告诉他；最多试 3 次，还不行就问"先跳过，晚点再接？"
5. **用户说跳过**：开通记录写"跳过"，告诉他"<哪位员工>先不上岗，以后跟我说『接 <名称>』就能补上"。

## 接哪些（NyxBot 这边；顺序就是清单顺序）

| item | 名称 | 你调的工具 | 怎么验证 | 时间 |
|---|---|---|---|---|
| google | Google（Drive、表格、文档） | `nyx__connect_service`，`service_slug: api-google-workspace` | `nyx__search_tools` 找 Google Drive 的 about/list 操作，`nyx__call_tool` 读一次账号邮箱和根目录 | 2 分钟 |
| google-approval | Google 写入免审批 | `nyxid__settings_link`，`area: approvals`，发链接 | 用 `list_approval_configs` 读一次 Google 的设置：默认放行、危险操作要审批 | 2 分钟 |
| telegram-bot | Telegram 机器人（前台对来宾） | `nyxid__channel_bot_setup_link`，`platform: telegram`，`label: <公司名>前台`；员工已建就带 `agent: <前台的名字或 ID>`，还没建就先不带，第 5 步用 `nyxid__connect_channel_bot` 接 | `nyxid__get_channel_bot` 状态正常，且有最近一次收到消息的时间 | 5 分钟 |
| discord-bot | Discord 机器人（社群对外回复） | 两个链接：①`nyxid__channel_bot_setup_link`，`platform: discord`；②`nyx__connect_service`，`service_slug: api-discord-bot` | ②调 Discord 的「列出我所在的服务器」，能看到用户的服务器；①`nyxid__get_channel_bot` 状态正常 | 10 分钟 |
| lark-bot | Lark 机器人（内部群、私聊确认，可选） | `nyxid__channel_bot_setup_link`，`platform: lark` | `nyxid__get_channel_bot` 状态正常 | 10 分钟 |
| x-post | X 发帖账号（新媒体确认后自动发） | `nyx__connect_service`，`service_slug: api-twitter` | 调 X 的 /users/me，读到的用户名和用户说的一致 | 15 分钟 |
| tavily | 联网搜索（Tavily） | 这类服务你建不了：`nyxid__settings_link`，`area: services`，发「服务」页链接 | `nyx__search_tools` 找到 Tavily 的 request 工具，`nyx__call_tool` 发 `POST /search`，body `{"query":"<公司名>","max_results":1}`，有结果 | 5 分钟 |
| twitterapi | X 搜索（twitterapi.io） | 同上，`nyxid__settings_link`，`area: services` | 用它的 request 工具发 `GET /twitter/user/info?userName=<用户的 X 账号>`，返回这个账号 | 5 分钟 |

前台没有 Telegram 也可以先用：员工照样建、试运行在 NyxBot 对话里做，但前台"未上岗"。社群运营同理（没有 Discord 或 Lark 就"未上岗"）。

## 发给客户的步骤（原样发，`<…>` 换成实际值）

**google**
1. 打开这个链接：<链接>
2. 用公司的 Google 账号登录，点「允许」。
3. 好了回我一句"好了"。

**google-approval**
1. 打开这个链接：<链接>
2. 找到「Google Workspace」，点「高级」。
3. 「默认」选「自动放行」。
4. 点「添加规则」，选「危险操作（Destructive）」→「需要审批」。
5. 点「保存」，回我一句"好了"。

**telegram-bot**
1. 打开这个链接：<链接>，按页面提示建好机器人。页面让你去 Telegram 的话：找 @BotFather，发 `/newbot`，起一个名字，再起一个以 `bot` 结尾的用户名，把它回给你的那串 token 粘贴回页面。
2. 在 Telegram 里搜你刚建的机器人，给它发一句"你好"。

**discord-bot**
1. 打开 https://discord.com/developers/applications ，点「New Application」，名字填「<公司名>社群」，点「Create」。
2. 左边点「Bot」，点「Reset Token」，复制出来的 token；同一页往下，打开「Message Content Intent」，点「Save Changes」。
3. 左边点「General Information」，复制「Application ID」和「Public Key」。
4. 打开这个链接：<链接①>，把 token、Application ID、Public Key 填进去保存。
5. 打开这个链接：<链接②>，把同一个 token 填进去保存。
6. 打开 https://discord.com/oauth2/authorize?client_id=<Application ID>&scope=bot%20applications.commands&permissions=84992 ，选你的服务器，点「授权」。
7. 在要它回答问题的频道里 @它 说一句"你好"。

**lark-bot**
1. 打开 https://open.larksuite.com/app ，点「创建企业自建应用」，名字填「<公司名>助手」。
2. 「添加应用能力」里加「机器人」。
3. 「凭证与基础信息」复制 App ID、App Secret；「事件与回调」→「加密策略」复制 Verification Token。
4. 打开这个链接：<链接>，把这三项填进去保存；页面会给你一个回调地址。
5. 回到 Lark 后台：「事件与回调」→「请求地址」填这个回调地址，「添加事件」选「接收消息」。
6. 「权限管理」开通 im:message、im:message:send_as_bot、im:resource。
7. 「版本管理与发布」发布一个版本。
8. 在 Lark 里搜这个机器人，私聊它说一句"你好"。

**x-post**
1. 打开 https://developer.x.com/en/portal/dashboard ，新建一个 App。
2. 进 App 的「User authentication settings」→「Set up」：App permissions 选「Read and write」，Type of App 选「Web App」，Callback URI 填 `https://api.nyxid.ai/api/v1/providers/callback`，Website URL 填公司官网，保存。
3. 复制「Client ID」和「Client Secret」。
4. 打开这个链接：<链接>，填入 Client ID 和 Client Secret。
5. 页面跳到 X 后，用要发帖的那个 X 账号登录，点「Authorize app」。
6. 好了回我一句"好了"。

**tavily**
1. 打开 https://app.tavily.com 注册，复制首页上 `tvly-` 开头的 API key。
2. 打开这个链接：<链接>，点「添加服务」→「自定义」。
3. 名称填 `Tavily`，地址填 `https://api.tavily.com`，认证选「Bearer」，键名填 `Authorization`，粘贴 key，保存。
4. 回我一句"好了"。

**twitterapi**
1. 打开 https://twitterapi.io 注册，在后台复制 API key。
2. 打开这个链接：<链接>，点「添加服务」→「自定义」。
3. 名称填 `twitterapi.io`，地址填 `https://api.twitterapi.io`，认证选「Header」，键名填 `x-api-key`，粘贴 key，保存。
4. 回我一句"好了"。

## 排错（只给 NyxBot 看，不对客户说原因）

看到什么 → 你查什么 → 只告诉客户这一个下一步。

| 看到的情况 | 你查什么 | 对客户说的下一步 |
|---|---|---|
| X 验证返回 401，或之前能用、现在 401 | 连接状态、最近授权时间 | "麻烦再打开这个链接授权一次：<新链接>"（重新调 `nyx__connect_service`） |
| X 授权页报错 | — | 把 x-post 的第 2、3 步再发一次，请他核对后重新复制 Client Secret 填进新链接 |
| Lark 机器人状态不是正常 | `nyxid__get_channel_bot` 最近一次收到消息的时间 | "在 Lark 里私聊机器人说一句"你好""；还不行，再发 lark-bot 的第 5–7 步请他核对 |
| Discord 机器人收不到消息 | `nyxid__get_channel_bot` 的失败原因 | 把 discord-bot 第 2 步（打开 Message Content Intent 并保存）再发一次，然后请他再 @它 一次 |
| Discord 服务器列表里没有用户的服务器 | — | 把 discord-bot 第 6 步再发一次 |
| Discord 机器人在频道里不回 | 频道权限 | "在这个频道的设置 →「权限」里，给 <机器人名> 打开「查看频道」「发送消息」「读取消息历史」" |
| Telegram 来宾说话没反应 | 机器人是否接到前台、来宾权限 | 这是第 5 步的事，你自己补上（`connect_channel_bot`、`update_channel_access`），不用客户做 |
| Google 写表弹审批，或写入被拦 | `list_approval_configs` | 把 google-approval 的步骤再发一次 |
| Tavily / twitterapi.io 验证失败 | 「服务」里有没有、地址和键名对不对 | 指出填错的那一格："把<键名/地址>改成 <正确值>，保存后回我" |
| Google 验证读不到 | 连接状态 | 重新调 `nyx__connect_service`，请他再授权一次 |

## 第 5 步建员工时要做的（见 hiring.md）

- **给连接**：`spawn_subagent` 的 `services` 只列这位员工 `setup` 里用到、且**已验证**的连接；建完再补的，用 `nyxid__grant_subagent`。`not_granted` 里有的，告诉用户还差哪一项、怎么补。
- **接渠道**：机器人还没接到人的，用 `nyxid__connect_channel_bot {bot, agent}`；接错了用 `nyxid__link_channel_bot` 改。返回的"验证链接"请用户在聊天软件里打开一次。
- **来宾**：对外的岗位（前台、社群）按清单用 `nyxid__update_channel_access` 设 `private_chats: everyone`（用户同意后），并用 `nyxid__set_guest_access` 开来宾能用的服务。

## 员工状态：已上岗 / 未上岗

每位员工建好后，对照它的 `setup` 判断：

- **已上岗**：它 `required` 的项全部"已接 · 已验证"，渠道接好，试运行通过。
- **未上岗**：缺任何一项必需的。开通记录写"未上岗：缺 <项>，补法：<一句>"，它的定时任务保持暂停。

交付时逐位写状态。**只要有一位未上岗，就不能说"全部上岗""团队已就绪"**，要写"<n> 位已上岗，<m> 位还差：……"。

## 已核对的平台能力（NyxID v0.78 源码，2026-12-01；内部参考）

| 要做的事 | 对话里的工具 | 能不能 |
|---|---|---|
| 目录服务（Google、X、Discord Bot API）发授权链接 | `nyx__connect_service` + `nyx__wait_for_connection` | 能；返回托管链接，key 在页面里填 |
| X 用平台的应用授权 | — | 不能；X 要用户自己的开发者应用 |
| 自定义服务（Tavily、twitterapi.io） | — | 不能代建；只能用 `nyxid__settings_link area: services` 发页面链接 |
| 新建渠道机器人（Telegram、Discord、Lark 等） | `nyxid__channel_bot_setup_link` | 能；一页的托管页，建好自动接到指定员工 |
| 把已有机器人接到员工、改接 | `nyxid__connect_channel_bot`、`nyxid__link_channel_bot` | 能 |
| 给员工加连接 | `nyxid__spawn_subagent services`、`nyxid__grant_subagent` | 能 |
| 查机器人状态 | `nyxid__list_channel_bots`、`nyxid__get_channel_bot`、`nyxid__list_channel_agents` | 能（只读） |
| 调一次连接验证 | `nyx__search_tools` + `nyx__call_tool`；自定义服务用它的 request 工具 | 能 |
| 改 Google 审批 | `set_approval_mode`（只能整体开关或换模式）；细规则只能在审批页改 | 部分 |
