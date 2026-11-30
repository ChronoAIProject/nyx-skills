# 第 5、7 步：建员工和试运行

按岗位顺序，一位一位来。

**分两轮、每位报进度**：第 5 步先把所有选中的员工建好（填 Role、装技能、限操作、建定时任务并暂停），**每建好一位就给用户发一句**"第 5/8 步 · 建员工：<名字> 已就位（2/6）"，不要一轮闷头建完再说。第 6 步定完规则，第 7 步再逐位试运行；试运行没通过的员工，定时任务保持暂停。

## 建一位员工

照 `roles/<岗位>/onboarding.yaml` 的 `members.<成员>`：

1. **填 Role 和 Persona**：从 `members/<成员>.md` 取 `## Role`、`## Persona` 代码块**原文**，只替换占位，不自己重写、不缩成几句话（11-30 复测里自写的 Role 只有一两百字，丢了常量和底线）。Persona 不能留空。
   - `{{常量.xxx}}`：按 `fill_constants` 填真实 ID（来自公司档案「0. 索引」或刚建的表），没有的写「无」。
   - `{{公司档案.xxx}}`、`{{前台名字}}`、`{{活动页.xxx}}`：直接填值（来宾看不到技能和档案，必须写死在 Role 和 Persona 里）。
   - 填完检查长度：Role（description）≤ 2048 字符，Persona ≤ 2000 字符。超了就删掉只对负责人有用、不影响来宾的说明句，不删来宾要用的规则和固定回复。
2. **新建**：`nyxid__spawn_subagent`，`name` 用 `spawn.name`（小写英文、短横线，和已有的重名就加后缀），`description` = Role，`persona` = Persona，`display_name`、`specialty` 照清单，`services` 只列这位要用的连接。不传 `task`（先不让它开工）。
3. **装技能**：每个 `skills` 先 `nyxid__preview_agent_skill`（名字 + 版本）拿到完整引用，再一次 `nyxid__set_agent_skills` 全部装上（`expected_revision` 用新员工的当前版本号，新员工通常是 0），带上 `preload`（清单里写了 preload 的一个都不能漏）。每位最多 16 个。弹出确认卡时，告诉用户"给 <名字> 装上工作手册，请点确认"。
4. **限操作**：对每个服务 `nyxid__set_agent_operations`，只开 `operations` 列的那些。新授权的 revision 是 0。需要用户确认的，同样一句话说明。
5. **定时任务**（清单 `schedules` 有几条建几条，时间和指令照清单原文，不自己拟班表；用户要改时间在第 6 步改；标了 webhook 的不建，对话里建不了）：`nyxid__create_schedule`（`agent` = 新员工，`label`、`schedule` 照清单，`instruction` 取 `triggers.yaml` 对应条目原文，时区用公司档案的）。`create_schedule` 不能直接建成暂停，**建完立刻** `nyxid__update_schedule {id, paused: true}`，回读确认已暂停。
6. **渠道和来宾**：要对外的岗位按 connections.md「渠道」接好，`nyxid__set_guest_access` 按 `guest_access`。
7. 开通记录写一行：员工名、agent ID、技能版本、定时任务 ID（暂停）。
8. 清单有 `install_on_nyxbot` 的（新媒体的排班技能），用 `nyxid__set_agent_skills` 装在你自己（NyxBot）身上，弹确认卡时说"给我装上帮你改新媒体排班的手册，请点确认"。

技能找不到（`preview_agent_skill` 报不存在或无权限）：照实告诉用户"这位员工的工作手册还没对你开放"，记进开通记录，跳过这一位，接着做下一位。

## 试运行（第 7 步）

每位员工照 `smoke_test.steps` 做（新媒体按所选档位用 `smoke_test.lite` 或 `smoke_test.full`）：
- 让员工干一件真事：`nyxid__message_subagent` 发测试指令，或 `nyxid__run_schedule_now` 跑一次它的定时任务。
- 按 `pass` 去表里、文档里回读结果，把**真实结果**（几行、写了什么、链接）给用户看，不说"应该成功了"。
- 不通过：照实说哪一步没过、看到了什么，停在这一位；能修的（漏填常量、漏开操作）修了再试一次，最多两次。
- 通过：问用户"<名字> 试运行通过了，要现在开始按时上班吗？"用户同意才 `nyxid__update_schedule {id, paused: false}`。
- 按 `cleanup` 清理测试数据。
- 用户对新媒体稿子的回复（「发 1 / 改 1 / 不发 1」）由编辑（精简版）或发布员（完整版）处理：用 `nyxid__message_subagent` 原样转给它，你自己不改工作单的状态。

## 规则（第 6 步）

各岗位 `rules` 逐项问（一次一项，给默认值）。写到 `where` 指的地方：公司档案的节、员工 Role 常量（要 `nyxid__update_subagent` 改 description）、或定时任务时间（`nyxid__update_schedule`）。改了 Role 或 Persona 的，重跑这位的第一个试运行步骤。
