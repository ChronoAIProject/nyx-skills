# 定时任务清单（照抄，不改不增不减）

第 5 步建员工时，这位员工的定时任务**只建下表里它那几行**，`label`、`cron`、`instruction` 一字不改，时区一律用公司档案的「时区」。表里没有的不建（前台没有常驻定时任务）。用户想改时间，在第 6 步定规则时改。

建法（每一条都这样）：
1. `nyxid__create_schedule`：`agent` = 这位员工，`label`、`schedule: {kind: cron, expression: <cron>, timezone: <时区>}`、`instruction` 照下表，`overlap: skip`。
2. 建好**立刻** `nyxid__update_schedule {id, paused: true}`（对话里建不出暂停的任务）。
3. 这位员工的任务都建完后，`nyxid__list_schedules` 回读，逐条比对：条数、label、cron、已暂停。对不上的先改对（多的删掉、少的补上、cron 错的改），改完再回读一次，全对了才对用户说"已就位"。

试运行（第 7 步）通过、用户同意后，才把这位员工的任务改成 `paused: false`；改完同样回读确认。

## 资料管理员（底层）

| label | cron | instruction |
|---|---|---|
| 知识库巡检｜每天 10:00、22:00 | `0 10,22 * * *` | 现在是定时知识库巡检。按 metacortex-kb-steward 完整执行一轮：先往资料库｜巡检记录追加 start 行，读公司档案白名单，看原始资料文件夹的新增和改动，核对档案登记的扩展官方来源，必要时原位更新并回读验收，同步 FAQ 表（含 FAQ_Pending 候选），给负责人发一条简报（无变化或受阻也发），最后追加 end 行。12 分钟内结束。 |

## 前台接待

没有常驻定时任务。

## 社群运营

只在用户也选了舆情分析师时建（回复队列处理舆情群批准的回复）。

| label | cron | instruction |
|---|---|---|
| 社区回复队列｜每半小时 | `15,45 8-22 * * *` | 处理回复队列：按 metacortex-community-support 的 references/reply-queue.md 做一轮，最后只回负责人一行。 |

## 舆情分析师

| label | cron | instruction |
|---|---|---|
| 口碑｜巡检 每小时 :05 | `5 8-22 * * *` | 现在是舆情巡检，按 metacortex-brand-watch 第零节、第一节做一轮。 |
| 口碑｜日报 22:15 | `15 22 * * *` | 现在是舆情日报，按 metacortex-brand-watch 第四节发小结（统计上一次小结以后的全部）到舆情群。 |
| 口碑｜产品反馈周报 周一 09:30 | `30 9 * * 1` | 现在是产品反馈周报，按 metacortex-brand-watch 第七节（references/feedback.md 第二节）发上周的产品反馈周报到舆情群。 |

## 新媒体运营 · 精简版

编辑 3 条、审稿 1 条，共 4 条。

| 员工 | label | cron | instruction |
|---|---|---|---|
| 编辑 | 新媒体｜编辑 出稿 每圈+0 | `0 10,16 * * *` | 现在是精简版编辑的出稿运行（L1）：先读 metacortex-social-house-rules 的 references/lite.md，再按 metacortex-social-planner「每次运行」开 ≤2 个选题、按 metacortex-social-writer「每次运行」写稿，写完按 lite.md 第 2 节第 3 条改 checked。 |
| 审稿 | 新媒体｜审稿 每圈+30 | `30 10,16 * * *` | 现在是精简版审稿运行（L2）：先读 lite.md，对 checked 行先按 metacortex-social-review-fact 再按 metacortex-social-review-voice 各写一份审稿，每次都做机械检查，两份齐了改 reviewed 或 revise。 |
| 编辑 | 新媒体｜编辑 选稿送确认 每圈+60 | `0 11,17 * * *` | 现在是精简版编辑的发布员运行 A（L3）：按 metacortex-social-publisher 第 1 节选稿，并按 lite.md 第 2 节第 4 条全部送确认，发到「确认渠道」。 |
| 编辑 | 新媒体｜编辑 处理确认 每小时 | `15 9-21 * * *` | 现在是精简版编辑的发布员运行 B（L4）：按 metacortex-social-publisher 第 3 节处理确认、超时和排期；没接发帖连接时按 lite.md 第 2 节第 4 条只出稿。 |

完整版的 10 条见 `roles/social-media/onboarding.yaml` 各成员的 `schedules`，同样照抄。

## 数据分析师

| label | cron | instruction |
|---|---|---|
| 复盘｜每日快照 23:50 | `50 23 * * *` | 现在是每天 23:50 的渠道快照。按 metacortex-ops-retro references/sheet-storage.md 2.5，读正式社群服务器的成员数和在线数、公司账号的粉丝数，原样追加到指标表「渠道快照」；读不到的那项不写，在备注写原因。不发消息。 |
| 复盘｜周一收数 09:00 | `0 9 * * 1` | 现在是每周一 09:00 的收数。按 metacortex-ops-retro references/sheet-storage.md 第 4、5 节和 collection.md：新收数号 RUN-<上周>-<序号>；按指标字典数上周的计数类指标、写周指标；买了社媒就抓 X 对标；双周抓社群对标；提交沙箱收数任务（不可用就写 sandbox_unavailable）；每步写收数记录。只写数，不写结论，不发消息。 |
| 复盘｜周复盘 每周一 09:30 | `30 9 * * 1` | 现在是每周一 09:30 的周复盘。按 metacortex-ops-retro 第零节先读指标表「收数记录」里上周的行；一行都没有就只建「运营复盘｜数据缺口｜<周>」文档。数据齐了：按第二节写周复盘、按三b 写 X 对标（公司档案「9. 社媒」写"无"就不做），每月第一个周一按三d 再写月度分析；正式报告的改进方向在建议表开行。写报告时只读指标表，不数表格。最后只回负责人报告号和文档链接、3 个关键数、开了哪几条建议。 |

## 合计

M1 全选（资料管理员、前台、社群、舆情、新媒体精简版、数据分析）：1 + 0 + 1 + 3 + 4 + 3 = **12 条**。少选哪位就减去它那几行；社群那 1 条只在也选了舆情时建。
