# 岗位卡（第 2 步给用户看）

一张卡一段话：名字、AI 替你做什么、你保留什么。原文在 `roles/<岗位>/onboarding.yaml` 的 `card`，照它说，不加没写的能力。

| 顺序 | 岗位 | 目录 | 能不能勾 | 定时任务 |
|---|---|---|---|---|
| 0 | 资料管理员（底层） | roles/foundation | 自动带上，不单独展示勾选 | 1 |
| 1 | 前台接待 Receptionist | roles/front-desk | 可以 | 0 |
| 2 | 社群运营 Community Manager | roles/community-support | 可以 | 0–1 |
| 3 | 舆情分析师 Social Listening Analyst | roles/brand-watch | 可以 | 3 |
| 4 | 新媒体运营 Social Media Manager | roles/social-media | 可以；先问精简版还是完整版，默认精简版 | 精简版 4 / 完整版 16 |
| 5 | 数据分析师 Data Analyst | roles/ops-retro | 可以；最后建 | 3 |
| — | 财务经理 Finance Manager | roles/finance（没有就是未上线） | 目录里没有 onboarding.yaml 时标「本周上线」，不能勾 | — |
| — | 人事经理 HR Manager | roles/hr（同上） | 同上 | — |
| — | 行政专员 Office Administrator | roles/admin（同上） | 同上 | — |
| — | 视频制作 | roles/video-maker | 暂不展示（沙箱未修好） | 2 |

**依赖**：所有岗位都要基础层。舆情分析师批准的回复由社群运营去发：只选了舆情没选社群运营，提醒用户"回复要你自己去发"。数据分析师读其他岗位的表，最后建；只选了它一个，先说清它能看的只有资料管理员的数据。

**怎么展示**：先一句话说"可以配这几位"，再逐张列卡（名字 + 两三行 AI 做什么 + 一行你保留什么），最后问"要哪几位？默认全要。"
