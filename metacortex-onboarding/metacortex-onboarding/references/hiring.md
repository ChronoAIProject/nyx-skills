# 第 5、7 步：建员工和试运行

按岗位顺序，一位一位来。

**一轮只建一位**（硬规则①）：每轮最多调用一次 `nyxid__spawn_subagent`；调用过就不再调用，哪怕还有工具调用余量。建好一位（下面 1–8 全做完并回读核对）就停，最后一句固定是确认问题"第 5/8 步 · 建员工：<名字> 已就位（2/6）。回「继续」我就建下一位 <名字>，要先改什么也可以现在说。"，等用户回。用户回「继续」或明确同意之前，不建下一位。全部建完再进第 6 步定规则，第 7 步逐位试运行（一轮一位）；试运行没通过的员工，定时任务保持暂停。

## 建一位员工

照 `roles/<岗位>/onboarding.yaml` 的 `members.<成员>`：

1. **填 Role 和 Persona**：从 `members/<成员>.md` 取 `## Role`、`## Persona` 代码块**原文**，逐字复制，只把 `{{…}}` 换成值，其余一个字都不改、不删、不重写、不缩短（11-30 三轮测试里自写的 Role 只有两三百字，丢了常量和底线，来宾就用不了）。模板已经压在上限以内，照抄填完一定放得下。Persona 不能留空；模板没有 Persona 的成员，用「你是<公司名>的<岗位名>。说话简短、准确，用对方的语言，先说结论。」
   - `{{常量.xxx}}`：按 `fill_constants` 填真实 ID（来自公司档案「0. 索引」或刚建的表），没有的写「无」。
   - `{{公司档案.xxx}}`、`{{前台名字}}`、`{{活动页.xxx}}`：直接填值（来宾看不到技能和档案，必须写死在 Role 和 Persona 里）。
   - 填完自查三件事再新建：没有剩下 `{{`；Role ≤ 2048 字、Persona ≤ 2000 字；Role 的第一句和模板第一句（换完占位后）一样。超长只可能是某个占位值太长（比如公司介绍），把那个值缩短，不删模板里的句子。
2. **新建**：`nyxid__spawn_subagent`，`name` 用 `spawn.name`（小写英文、短横线，和已有的重名就加后缀），`description` = Role，`persona` = Persona，`display_name`、`specialty` 照清单，`services` 只列这位 `setup` 里用到、且第 3 步**已验证**的连接（用 `nyx__list_connected_services` 里的 slug 或 ID）；后补的用 `nyxid__grant_subagent`，返回 `not_granted` 的，只告诉用户还差哪一项、怎么补（回第 3 步接这一项），不讲原因。不传 `task`（先不让它开工）。
3. **装技能**：每个 `skills` 先 `nyxid__preview_agent_skill`（名字 + 版本）拿到完整引用，再一次 `nyxid__set_agent_skills` 全部装上（`expected_revision` 用新员工的当前版本号，新员工通常是 0），带上 `preload`（清单里写了 preload 的一个都不能漏）。每位最多 16 个。弹出确认卡时，告诉用户"请点确认，给 <名字> 装上它的工作方法"。
4. **限操作**：对每个服务 `nyxid__set_agent_operations`，只开 `operations` 列的那些。新授权的 revision 是 0。需要用户确认的，同样一句话说明。
5. **定时任务**：只建 `references/schedules.md` 里这位员工的那几行，label、cron、指令一字不改，时区用公司档案的；建完立刻暂停；全部建完用 `nyxid__list_schedules` 回读逐条比对（条数、label、cron、已暂停），对不上先改对再往下。
6. **渠道和来宾**：这位要用的渠道机器人（第 3 步已建好的）用 `nyxid__connect_channel_bot {bot, agent: <这位>}` 接上，接错用 `nyxid__link_channel_bot` 改；返回的验证链接请用户在聊天软件里打开一次。对外岗位（前台、社群）征得用户同意后用 `nyxid__update_channel_access` 设 `private_chats: everyone`，再 `nyxid__set_guest_access` 按 `guest_access`。用 `nyxid__list_channel_agents` 回读：机器人指向这位、状态正常。
6b. **定上岗状态**：对照这位的 `setup`，必需项全部已验证、渠道已接 → 先记「待试运行」；缺任何一项 → 「未上岗：缺 <项>」，定时任务保持暂停，并告诉用户以后怎么补。
7. **回读这位员工**：`nyxid__list_subagents` 看它在、技能齐、`nyxid__list_schedules` 看任务数和暂停状态都对。对不上先修。
8. 开通记录写一行：员工名、agent ID、技能版本、定时任务 ID（暂停）。
9. 清单有 `install_on_nyxbot` 的（新媒体的排班技能），用 `nyxid__set_agent_skills` 装在你自己（NyxBot）身上，弹确认卡时说"给我装上帮你改新媒体排班的手册，请点确认"。

技能找不到（`preview_agent_skill` 报不存在或无权限）：告诉用户"<名字>暂时还开通不了，我先建下一位"，记进开通记录（写清原因，只给内部看），接着做下一位。

## 试运行（第 7 步）

每位员工照 `smoke_test.steps` 做（新媒体按所选档位用 `smoke_test.lite` 或 `smoke_test.full`）：
- 让员工干一件真事：`nyxid__message_subagent` 发测试指令，或 `nyxid__run_schedule_now` 跑一次它的定时任务。
- **接了真实渠道的，在真实渠道上试**：前台请用户（或一位朋友当来宾）在 Telegram 给前台发一句订座请求，回读登记表多了一行；社群请用户在 Discord 测试频道 @社群客服 问一个资料库里有的问题，看它在原帖下回了；接了 X 的新媒体，稿子送到用户确认，**只有用户回「发 N」才真的发**，发完调 X 读一次这条推、回读工作单是「已发布」、历史内容表多一行。没接渠道的员工只在 NyxBot 对话里试，结果写「仅对话内试运行，未上岗」。
- 按 `pass` 去表里、文档里回读结果，把**真实结果**（几行、写了什么、链接）给用户看，不说"应该成功了"。
- 不通过：告诉用户"<名字>的试运行还没过，我修一下再试"，不讲内部原因，停在这一位；能修的（漏填常量、漏开操作）修了再试一次，最多两次。
- 通过：如果这位是「待试运行」，改成「已上岗」，问用户"<名字> 试运行通过了，要现在开始按时上班吗？"用户同意才 `nyxid__update_schedule {id, paused: false}`。「未上岗」的员工不启用定时任务。
- 按 `cleanup` 清理测试数据。
- 用户对新媒体稿子的回复（「发 1」「改 1」「先不发」「这条加急」）由编辑（精简版）或发布员（完整版）处理：用 `nyxid__message_subagent` 原样转给它，等它回了再告诉用户它做了什么；你自己不读写工作单的任何格子。

## 规则（第 6 步）

各岗位 `rules` 逐项问（一次一项，给默认值）。写到 `where` 指的地方：公司档案的节、员工 Role 常量（要 `nyxid__update_subagent` 改 description）、或定时任务时间（`nyxid__update_schedule`）。改了 Role 或 Persona 的，重跑这位的第一个试运行步骤。
