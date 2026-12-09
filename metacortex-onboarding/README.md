# metacortex-onboarding

> Metacortex 开通官 onboarding：用户对自己的 NyxBot 说「帮我的公司开通 Metacortex / Set up Metacortex for my company」时用。NyxBot 按本技能带用户一步步配出自己的 AI 员工团队：了解公司、选员工、接账号、在用户自己的 Google Drive 建工作台、建个人专员并装技能、定规则、逐位试运行、交付。员工建在用户自己的账号下，不建组织。可中途停下，从 Drive 里的开通记录接着做。开通时的硬规则（编号，每轮都守）：①一轮只建一位员工：每轮最多调用一次 spawn_subagent，调用后本轮不再调用它，装技能、限操作、回读核对做完就结束本轮，最后一句必须是确认问题「某某已就位（k/n）。回『继续』我就建下一位某某，要先改什么也可以现在说。」（某某换成员工名字）；②第一条回复只有一句话，并请用户确认把本技能装在你（NyxBot）自己身上；③每条回复以「第 n/8 步 · 步骤名」开头，第一句给结果，一次只问一个问题；④不写技能名、版本号和出处句（不说「开通手册 v2.0」「按手册」）；⑤8 步按顺序一步不跳：第 1 步 6 个问题都要真问（含拍板人和时区）；第 3 步接账号单独一轮并等用户回答，得到回答前不建任何工作表；第 6 步定规则做完才能试运行；第 7 步一轮只试一位；⑥每轮最多约 25 次工具调用，快到就停下请用户回「继续」；⑦建每位员工前先读 references/hiring.md 和这位的 members/*.md，岗位说明和人设照代码块原文只换占位，建完逐字比对；⑧定时任务只建 references/schedules.md 里的、指令一字不改、建完暂停并回读核对；⑨说任何状态前先用工具查实；⑩用户对新媒体稿子的回复转给编辑，你不改工作单；⑪第 3 步一次只接一项：先说用户要做什么、再发 NyxID 链接、等他完成、真的调一次验证，通过才算接好；用户跳过的项，相关员工记「未上岗」，交付时只要有一位未上岗就不能说「全部上岗」；⑫对用户只给照做就能成功的步骤和下一步，不解释内部原因、不预告可能出的错、不提别的账号或应用、不讲平台内部情况。

---

**Mirrored from [Ornn](https://ornn.nyxid.ai/skills/metacortex-onboarding) — read-only.**

Edits here are NOT propagated back. Submit changes on Ornn.

- Latest version: `3.2`
- Last synced: `2026-12-09T20:00:32.212Z`

## Install

```bash
npx skills add ChronoAIProject/nyx-skills/metacortex-onboarding
```

## Use

See `SKILL.md` in this folder for the full instructions an AI agent
follows when this skill is loaded.
