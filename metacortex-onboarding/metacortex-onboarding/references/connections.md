# 第 3 步：接账号和渠道

第 3 步的结果：所选岗位要用到的账号和渠道，用户接好了的都**真的调通过一次**；没接的，用户明确说了"先跳过"，并写进开通记录。只发了链接、没验证的，不算接好。

## 先列清单（第 3 步的第一轮）

1. 把用户选的每个岗位 `roles/<岗位>/onboarding.yaml` 里的 `setup` 合在一起，同一个 `item` 只列一次。顺序按下面「接哪些」表的顺序。
2. 用 `nyx__list_connected_services` 和 `nyxid__list_channel_bots` 查用户已经有的，已有的标"已接，待验证"。
3. 回复用户一张短清单，每项一行：
   `<序号>. <名称> —— 给 <哪位员工> 用来 <干什么>；不接的话 <会怎样>；大约 <几> 分钟`
   最后只问一句："先从第 1 项开始，可以吗？有想先跳过的也可以说。"
4. 写开通记录：每项一行，结果"待接"。

## 一次只做一项

每一项都按下面的顺序做，做完这项再开始下一项：

1. **说清要他做什么**：把「接哪些」表里这一项的"用户要做的"照着发给他，带上链接。外部网站的步骤一步一行，不超过 6 行。
2. **发 NyxID 的链接**：按"NyxID 这边"那一列调工具，把返回的链接发给他。key、token、Client Secret 一律在链接打开的页面里填，**不在对话里收**；用户要往对话里贴，就提醒他改在页面里填。
3. **等他完成**：有 `connect_link_id` 的，用 `nyx__wait_for_connection` 等（每次最多 120 秒，等不到就请他好了回一句"好了"）；没有的，等他说"好了"。
4. **验证**：照"怎么验证"那一列真的调一次。通过了才在开通记录里写"已接 · 已验证"和证据（账号名、服务器名、机器人名）。没通过，照实说看到了什么，按「常见问题」帮他查，最多试 3 次；还不行就问他"先跳过，晚点再接？"
5. 用户说跳过：开通记录写"跳过"和原因，告诉他哪位员工会因此"未上岗"、以后怎么补（"跟我说『接 X』就行"）。

## 接哪些（顺序就是清单顺序）

| item | 名称 | NyxID 这边（你调的工具） | 用户要做的 | 怎么验证 | 时间 |
|---|---|---|---|---|---|
| google | Google（Drive、表格、文档） | `nyx__connect_service`，`service_slug: api-google-workspace` | 打开链接，用公司 Google 账号登录授权 | `nyx__search_tools` 找 Google Drive 的 about/list 操作，`nyx__call_tool` 读一次账号邮箱和根目录 | 2 分钟 |
| google-approval | Google 写入免审批 | 优先：`nyxid__settings_link`，`area: approvals`，发链接；用户点了不方便，再说可以由你用 `set_approval_mode` 把 Google 的审批关掉（会连删除也不再审批，要用户明确同意） | 在审批页找到 Google Workspace →「高级」→ 默认选「自动放行」→ 加一条「危险操作（Destructive）要审批」→ 保存 | 用 `list_approval_configs` 读一次 Google 的设置 | 2 分钟 |
| telegram-bot | Telegram 机器人（前台对来宾） | `nyxid__channel_bot_setup_link`，`platform: telegram`，`label: <公司名>前台`；员工已建就带 `agent: <前台的名字或 ID>`，还没建就先不带，第 5 步用 `nyxid__connect_channel_bot` 接 | 打开链接。页面能直接在 Telegram 里建就照页面点；不能的话：Telegram 里找 @BotFather → 发 `/newbot` → 起名字 → 起一个以 `bot` 结尾的用户名 → 把给的 token 粘贴到链接页 | `nyxid__list_channel_bots` 看到这个机器人；请用户在 Telegram 给它发"你好"，再用 `nyxid__get_channel_bot` 看到状态正常、有最近一次收到消息的时间 | 5 分钟 |
| discord-bot | Discord 机器人（社群对外回复） | 两部分都要：①`nyxid__channel_bot_setup_link`，`platform: discord`（收发消息）；②`nyx__connect_service`，`service_slug: api-discord-bot`（读频道、回帖，同一个 token） | discord.com/developers/applications → New Application → 左边 Bot → Reset Token 复制 token；同页打开 **Message Content Intent** 并保存；General Information 里复制 Application ID 和 Public Key；两个链接页里分别粘贴；再打开邀请链接 `https://discord.com/oauth2/authorize?client_id=<Application ID>&scope=bot%20applications.commands&permissions=84992`，选自己的服务器授权；在要回答问题的频道里给它开"查看频道、发送消息、读取消息历史" | ②调 Discord 的「列出我所在的服务器」，能看到用户的服务器；①请用户在频道里 @它 说一句，`nyxid__get_channel_bot` 状态正常 | 10 分钟 |
| lark-bot | Lark 机器人（内部群、私聊确认，可选） | `nyxid__channel_bot_setup_link`，`platform: lark` | open.larksuite.com 建自建应用 → 开机器人能力 → 复制 App ID、App Secret →「事件与回调」复制 Verification Token → 粘贴到链接页；页面给出回调地址后，填进「事件与回调 → 请求地址」，订阅「接收消息」（im.message.receive_v1）；权限开 im:message、im:message:send_as_bot、im:resource；发布一个版本；在 Lark 里私聊机器人说一句 | `nyxid__get_channel_bot` 状态从"等待回调"变成正常（要先收到一条消息才会变） | 10 分钟 |
| x-post | X 发帖账号（新媒体确认后自动发） | `nyx__connect_service`，`service_slug: api-twitter` | 先建 X 开发者应用：developer.x.com → Projects & Apps → 新建 App → User authentication settings：权限 **Read and write**，类型 **Web App**，Callback URI 填 `https://api.nyxid.ai/api/v1/providers/callback`，Website 填公司官网 → 复制 Client ID、Client Secret → 在链接页填入 → 用**要发帖的那个 X 账号**登录授权 | 调 X 的「读我自己的账号」（/users/me），读到的用户名和用户说的一致 | 15 分钟 |
| tavily | 联网搜索（Tavily） | 你建不了这类服务：`nyxid__settings_link`，`area: services`，发「服务」页链接 | tavily.com 注册 → 后台复制 `tvly-` 开头的 key → 在 NyxID「服务」页点「添加服务」→「自定义」：名称 Tavily，地址 `https://api.tavily.com`，认证 Bearer，键名 `Authorization`，粘贴 key → 保存 | `nyx__search_tools` 找到 Tavily 的 request 工具，用 `nyx__call_tool` 发 `POST /search`，body `{"query":"<公司名>","max_results":1}`，有结果 | 5 分钟 |
| twitterapi | X 搜索（twitterapi.io） | 同上，`nyxid__settings_link`，`area: services` | twitterapi.io 注册 → 后台复制 key → NyxID「服务」页「自定义」：名称 twitterapi.io，地址 `https://api.twitterapi.io`，认证 Header，键名 `x-api-key`，粘贴 key → 保存 | 用它的 request 工具发 `GET /twitter/user/info?userName=<用户的 X 账号>`，返回这个账号 | 5 分钟 |

前台没有 Telegram 也可以先用：员工照样建、试运行在 NyxBot 对话里做，但前台"未上岗"（来宾找不到它）。社群运营同理（没有 Discord 或 Lark 就"未上岗"）。

## 常见问题（照这个帮用户查）

- **同一个 X 应用、同一个 X 账号只能有一份有效授权**：再授权一次，前一份就失效。用户在别处（别的工具、别的 NyxID 连接）用同一个应用授权过同一个账号，要么换一个 X 应用，要么接受那边会断。一个连接用一个 X 应用最稳。
- **X 授权页报错**：多半是 Callback URI 不对或权限不是 Read and write。改完要重新生成 Client Secret 再填。
- **Lark 机器人一直"等待回调"**：收到第一条消息前都是这样。请用户在 Lark 私聊它说一句。还不行就检查请求地址、事件订阅、是否发布了版本。
- **Discord 机器人收不到消息**：Message Content Intent 没打开（最常见），或频道没给它"查看频道"权限。
- **Telegram 来宾说话没反应**：机器人还没接到员工，或来宾权限没开（第 5 步做）。
- **Google 写表一直弹审批**：google-approval 这项没做。

## 第 5 步建员工时要做的（见 hiring.md）

- **给连接**：`spawn_subagent` 的 `services` 只列这位员工 `setup` 里用到、且**已验证**的连接；建完再补的，用 `nyxid__grant_subagent`。`not_granted` 里有的，照实告诉用户原因。
- **接渠道**：机器人还没接到人的，用 `nyxid__connect_channel_bot {bot, agent}`；接错了用 `nyxid__link_channel_bot` 改。返回的"验证链接"请用户在聊天软件里打开一次。
- **来宾**：对外的岗位（前台、社群）按清单用 `nyxid__update_channel_access` 设 `private_chats: everyone`（用户同意后），并用 `nyxid__set_guest_access` 开来宾能用的服务。

## 员工状态：已上岗 / 未上岗

每位员工建好后，对照它的 `setup` 判断：

- **已上岗**：它 `required` 的项全部"已接 · 已验证"，渠道接好，试运行通过。
- **未上岗**：缺任何一项必需的。开通记录写"未上岗：缺 <项>，补法：<一句>"，它的定时任务保持暂停。

交付时逐位写状态。**只要有一位未上岗，就不能说"全部上岗""团队已就绪"**，要写"<n> 位已上岗，<m> 位还差：……"。

## 已核对的平台能力（NyxID v0.78 源码，2026-12-01）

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
