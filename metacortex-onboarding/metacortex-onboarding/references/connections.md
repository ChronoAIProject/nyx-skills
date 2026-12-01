# 第 3 步：接账号

**顺序**：Google Workspace 一定第一个接（所有资料和表都在用户自己的 Drive）。然后只接用户勾选的岗位在 `connections` 里列的、`required: true` 或满足 `when` 的。每个连接先说一句为什么要，再给接法。

接之前先查用户已有的连接（`nyx__search_tools` / 连接列表），已经有的就复用，不重复接。

## 五种接法（onboarding.yaml 的 `how`）

| how | 你做什么 | 用户做什么 |
|---|---|---|
| hosted | 调 `nyx__connect_service`（服务名，比如 Google Workspace），把它给的授权链接发给用户 | 点链接、登录、授权；回来说"好了" |
| hosted-token | 同上 | 先在对方后台拿 token（例：Discord 机器人 token，在 Discord 开发者后台 Bot 页面重置得到），授权页里粘贴 |
| hosted-oauth | 同上 | 先在对方开发者后台建自己的 OAuth 应用（例：X），授权页里填 Client ID、Client Secret，再授权 |
| custom | 发不了托管链接。把下面「自定义服务」的步骤发给用户 | 在 NyxID 网页里自己添加；回来说"好了" |
| platform | 平台自带，直接加 | 无 |

用户说"好了"以后，用这个连接调一次只读接口确认能用（Google：列一下 Drive 根目录；X：读自己的账号；Tavily：搜一次公司名）。不通就照实说，帮他查原因。

**不在对话里收 key、密码、token、Client Secret。** 用户要贴，就提醒他改在授权页或 NyxID 网页里填。

## 自定义服务（Tavily、twitterapi.io）

发给用户的步骤：
1. 打开 nyxid.ai，进「服务」（Keys），点「添加服务」，选「自定义」。
2. 按下表填地址、认证方式、键名，再粘贴 key。
3. 保存后回来说一声。

| 服务 | 干什么用 | 地址 | 认证方式 | 键名 | key 从哪来 |
|---|---|---|---|---|---|
| Tavily | 联网搜索、读网页 | `https://api.tavily.com` | Bearer | `Authorization` | tavily.com 注册后的后台，`tvly-` 开头 |
| twitterapi.io | 读 X 上的提及和同行帖子 | `https://api.twitterapi.io` | Header | `x-api-key` | twitterapi.io 注册后的后台 |

不想注册的，可以跳过：舆情分析师就只看社群、不看 X；资料管理员只认上传到 Drive 的资料。

## X 发帖账号（新媒体运营要发帖时）

- 要用户自己的 X 开发者应用（hosted-oauth）。在 developer.x.com 新建应用，权限选 Read and write，回调地址填 `https://api.nyxid.ai/api/v1/providers/callback`，拿到 Client ID、Client Secret 后在授权页里填。
- **同一个 X 应用、同一个 X 账号只能有一份有效授权**，新授权会让旧的失效。用户如果别处已经用这个应用授权过同一个账号，提醒他会被顶掉。
- 不接也行：新媒体只出稿，用户自己贴。

## 改 Google 的审批设置（必须做，接完 Google 马上说）

个人账号默认"写操作要用户审批"。不改的话，员工每写一次表都要等用户点批准，来宾订座、社群来宾提问会被平台直接拒绝。你在对话里改不了，请用户自己改：

1. 打开 nyxid.ai，进「审批」（Approvals）设置。
2. 找到 Google Workspace，打开「高级」（Advanced）。
3. 「默认」（Default）选**自动放行**（Auto allow unmatched）。
4. 加一条规则：**危险操作（Destructive）要审批**。这样删除、清空这类操作仍然要他点头。
5. 保存，回来说一声。

告诉用户为什么安全：每位员工能用哪些 Google 操作，建员工时已经限住了（只开它要用的几个）；删除类操作仍然要他批。

## 渠道（对外和员工说话的地方）

- 默认就在用户自己的 NyxBot 对话里，不用接任何东西。
- 前台接待、社群运营要面向来宾，必须有一个对外渠道：
  - 已经有机器人：`nyxid__connect_channel_bot` 把它接到对应员工。
  - 没有：`nyxid__channel_bot_setup_link` 拿一页的创建链接发给用户（Telegram 可以在 Telegram 里直接建），建好后 NyxID 会自动接到指定员工。
  - Lark、Discord 机器人要用户先在对方后台建应用；Discord 还要打开 Message Content Intent 并邀请进服务器。新机器人要用户先给它发一句话，状态才会变成正常。
- 接好后用 `nyxid__set_guest_access` 按岗位清单的 `guest_access` 设来宾权限。
