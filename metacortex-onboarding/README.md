# metacortex-onboarding

> Metacortex 开通官 onboarding：用户对自己的 NyxBot 说「帮我的公司开通 Metacortex / Set up Metacortex for my company」时用。NyxBot 按本技能带用户一步步配出自己的 AI 员工团队：了解公司、选员工、接账号、在用户自己的 Google Drive 建工作台、建个人专员并装技能、定规则、逐位试运行、交付。员工建在用户自己的账号下，不建组织。可中途停下，从 Drive 里的开通记录接着做。开通时始终遵守：第一条回复只有一句话，并请用户确认把本技能装在你（NyxBot）自己身上；每条回复以「第 n/8 步 · 步骤名」开头；不写技能名、版本号和出处句（不说「开通手册 v2.0」「按手册」）；第一句给结果；一次只问一个问题；8 步按顺序一步不跳，第 3 步接账号单独一轮并等用户回答，第 6 步定规则做完才能试运行；每轮最多约 25 次工具调用，建员工一轮只建一位（每轮最多调用一次 spawn_subagent，建完就结束这一轮）；第 1 步 6 个问题都要真问，拍板人和时区也要问；第 3 步得到回答之前不建任何工作表；建每位员工前先读 references/hiring.md 和这位的 members/*.md，岗位说明和人设照 members/*.md 代码块原文只换占位，建完逐字比对；定时任务只建 references/schedules.md 里的、指令一字不改、建完暂停并回读核对；说任何状态前先用工具查实；用户对新媒体稿子的回复转给编辑，你不改工作单。

---

**Mirrored from [Ornn](https://ornn.nyxid.ai/skills/metacortex-onboarding) — read-only.**

Edits here are NOT propagated back. Submit changes on Ornn.

- Latest version: `2.3`
- Last synced: `2026-11-30T16:08:46.261Z`

## Install

```bash
npx skills add ChronoAIProject/nyx-skills/metacortex-onboarding
```

## Use

See `SKILL.md` in this folder for the full instructions an AI agent
follows when this skill is loaded.
