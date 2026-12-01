# 开通清单索引（给开通官 metacortex-onboarding 用）

用户对自己的 NyxBot 说一句"帮我的公司开通 Metacortex"，开通官按每个岗位的 `onboarding.yaml`，在**用户自己的账号**下建个人专员（不建组织），资料放在**用户自己的 Google Drive**。流程见 [../../metacortex-onboarding/README.md](../../metacortex-onboarding/README.md)。

## 一、岗位和顺序

| 顺序 | 岗位（发布片名） | 文件 | 成员 | 定时任务（条） | 依赖 |
|---|---|---|---|---|---|
| 0 | 资料管理员（底层，自动带上） | [foundation/onboarding.yaml](foundation/onboarding.yaml) | 1 | 1 | — |
| 1 | 前台接待 Receptionist | [front-desk/onboarding.yaml](front-desk/onboarding.yaml) | 1 | 0 | 基础层 |
| 2 | 社群运营 Community Manager | [community-support/onboarding.yaml](community-support/onboarding.yaml) | 1 | 0–1（买了舆情分析师才有回复队列） | 基础层 |
| 3 | 舆情分析师 Social Listening Analyst | [brand-watch/onboarding.yaml](brand-watch/onboarding.yaml) | 1 | 3 | 基础层；回复要社群运营 |
| 4 | 新媒体运营 Social Media Manager | [social-media/onboarding.yaml](social-media/onboarding.yaml) | 精简版 2 / 完整版 8 | 精简版 4 / 完整版 10（对话里建不了 webhook，不建加急） | 基础层 |
| 5 | 数据分析师 Data Analyst | [ops-retro/onboarding.yaml](ops-retro/onboarding.yaml) | 1 | 3（+ 每场活动 1 条一次性） | 基础层；最后开，读其他岗位的表 |
| — | 视频制作（不展示，沙箱修好后开放） | [video-maker/onboarding.yaml](video-maker/onboarding.yaml) | 1 | 2 | 基础层 |
| — | 财务经理、人事经理、行政专员 | 待 #278 | | | |

**定时任务上限**：每个账号最多 100 条。M1 全开（精简版新媒体）共 12 条；5 个岗位全开、新媒体完整版加视频共 20 条（新媒体完整版 10 条）。用户账号里原有的定时任务也算在内，开通前开通官先 `list_schedules` 数一下，超过 80 条就提醒用户。

## 二、通用约定

**建员工**：`spawn_subagent`（name、description = 成员文件的 Role、persona、specialty、display_name、services）→ `set_agent_skills`（每位最多 16 个，带 preload）→ `set_agent_operations`（只开 onboarding.yaml 列的操作）→ `create_schedule`（先暂停，冒烟测试通过、用户点头后再启用）→ 需要时 `connect_channel_bot`、`set_guest_access`。

**填占位**：成员文件里的 `{{常量.xxx}}` 按 `fill_constants` 填真实 ID 或「无」；`{{公司档案.xxx}}` 在 Role 和 Persona 里**直接填值**，因为来宾回合读不到技能，也可能读不到档案。档案改了这些项，开通官提醒用户重填（profile-doc.md 第四节）。

**连接怎么接**（`how`）：

| how | 怎么做 |
|---|---|
| hosted | 目录服务，开通官发 `nyx__connect_service` 授权链接，用户点授权 |
| hosted-token | 目录服务，但要用户先在对方后台拿 token（Discord 机器人），授权页里粘贴 |
| hosted-oauth | 目录服务，但要用户自己的 OAuth 应用（X）：先在对方开发者后台建应用，授权页里填 Client ID/Secret |
| custom | 自定义服务，NyxBot 发不了托管链接。开通官给用户 NyxID 网页里「添加服务 → 自定义」的步骤和下面的填法，用户填好说一声，开通官再验证 |
| platform | 平台服务，直接加 |

自定义服务填法：

| 服务 | 地址 | 认证方式 | 键名 | key 从哪来 |
|---|---|---|---|---|
| Tavily（联网搜索、读网页） | `https://api.tavily.com` | bearer | `Authorization` | tavily.com 注册后台，`tvly-` 开头 |
| twitterapi.io（X 搜索） | `https://api.twitterapi.io` | header | `x-api-key` | twitterapi.io 注册后台 |

**复制模板**：`copy_templates` 的 `template` 是公开模板文件夹（#275）里的文件名；复制到用户 Drive 后按 [../drive-layout.md](../drive-layout.md) 命名，ID 写进公司档案「0. 索引」（`index_keys`）。只属于某个员工实例的文件（前台表）写那位员工的 Role 常量。

**审批**：个人账号默认"写操作要审批"，员工每写一次表都会等用户点。NyxBot 在对话里改不了审批设置，开通官要请用户在 NyxID 网页「审批」里把 Google Workspace 改成**默认自动放行、只有删除类要审批**，并说明原因：
- 不改的话，来宾订座、社群来宾提问写不进表，平台会直接拒绝（同 #2913）；
- 员工能碰哪些操作，已经由 `set_agent_operations` 限住。

**来宾费用**：员工是用户个人名下的，来宾（社群用户、订座来宾）的用量记在用户自己账上。

**冒烟测试**：每位员工建好后跑 `smoke_test`，把真实结果给用户看；不通过就停在这一位，不启用它的定时任务。测试数据按 `cleanup` 处理。

**开通记录**：每完成一步，往 `00 说明/说明｜开通记录` 追加一行（岗位、步骤、结果、时间），断了从最后一行接着做。

## 三、已知缺口（内部参考：对用户只说会影响哪位员工、下一步怎么做，不讲平台原因）

1. **沙箱**：经 NyxID 访问仍返回 403（chrono-sandbox#16）。受影响的有：新媒体出图和机械检查（精简版改由审稿员代做硬性检查、只发纯文字）、视频渲染（视频制作先不开放）、数据分析的用时和抽样指标（记数据缺口）。
2. **自定义服务的 key**：Tavily、twitterapi.io 要用户自己注册拿 key，Firecrawl 同理。等 NyxID 平台把它们放进服务目录并提供付费平台 key，这一步就能省掉。
3. **来宾回合读不到技能**：前台订座规则、社群客服的口径、舆情群里同事能做的事，都要在部署时整段写进 Role 和 Persona；改档案后要重填。
4. **主动消息的上下文**：员工主动发的简报，用户在私聊里接着回时，员工不记得刚发过什么（#258 QA17）。
5. **X 授权冲突**（内部）：同一个 X 应用加同一个账号，只保留最新一份授权（11-30 实测）。不对用户提；遇到 X 返回 401，按 connections.md「排错」请他再授权一次。
6. **待 #279 端到端验证**：`create_schedule` 能不能直接建成暂停状态（不能就建完马上 `update_schedule` 暂停）；~~能不能在对话里建 webhook 型自动化~~ 已查源码（11-30）：`create_schedule` 只支持 cron、every、at，对话里建不了 webhook，也不能在创建时设暂停。新媒体加急改为「下一圈优先 + 主 NyxBot 用 run_schedule_now 立即跑下一环」（house-rules `references/lite.md` 第 5 节）；视频回叫同样受影响；个人专员的 `connect_channel_bot` 和来宾设置。
7. **新媒体精简版**：一位成员身兼选题、写手、发布三职，审稿员身兼两份审稿。已由 #277 补上：规则在 metacortex-social-house-rules 1.5 的 `references/lite.md`（两位成员各担哪些环节、行归属、L1–L4 定时任务、加急、升级到完整版），planner、writer、publisher、两位审稿、ops 都有「精简版」一节指过去。

## 模板文件登记（#275，2026-11-30）

公开模板文件夹 `Metacortex · 开通模板`：`1bidBOgWGCdY1NSiCtdTDslqqi1-DV62k`（https://drive.google.com/drive/folders/1bidBOgWGCdY1NSiCtdTDslqqi1-DV62k），在 Metacortex 组织 Google 名下，和 `Metacortex · ChronoAI` 分开，只放空模板，没有任何客户数据。**唯一权威是 `drive-templates/*.json` 的规格**；文件夹里的文件是按规格建出来的，规格改了要重建（见下方「怎样建表」）。

| 模板 | 类型 | 文件 ID | 规格 |
|---|---|---|---|
| 公司档案附件｜social-products | doc | `1SSidX12Fco7ldoDM6MRGJgFAU4rBNatkpwQkYjyTkqw` | [drive-templates/attachment-social-products.json](../drive-templates/attachment-social-products.json) |
| 公司档案附件｜social-redlines | doc | `1mz7gMTPGF-wl3GgsVh7X38HtH1Pv2jTFF7TLvgUPJpE` | [drive-templates/attachment-social-redlines.json](../drive-templates/attachment-social-redlines.json) |
| 口碑监测｜舆情记录表 | sheet | `1I424AZrrFVxCSpcF8r6eXfSFqIfGSY_xwjqLgGXvtgI` | [drive-templates/brand-watch-log.json](../drive-templates/brand-watch-log.json) |
| 社群客服｜工作账本 | sheet | `1T_D-OCpp0lMOFSiWEMobM-ZjyE9WDoLx82lZ3PNo3eM` | [drive-templates/community-ledger.json](../drive-templates/community-ledger.json) |
| 说明｜Drive 目录结构和命名规则 | doc | `10AV1oKuXBcPbaTCxJBtb7Z9E1EED_zOlaKfa1fTdldk` | [drive-templates/drive-guide.json](../drive-templates/drive-guide.json) |
| 资料库｜FAQ 表 | sheet | `10vuS3lOoU-pC6mE4oI_pACQPsDQFNcbYeV3LTX0Y9T4` | [drive-templates/faq.json](../drive-templates/faq.json) |
| 前台接待｜来宾登记表 | sheet | `1CJiDo8zaOb2486fMmPn073x9TlfMr3Gh7Ju_yQjgttY` | [drive-templates/front-desk-register.json](../drive-templates/front-desk-register.json) |
| 资料库｜巡检记录 | sheet | `1DCr3-X6lgXfUiUCIrNpNQAjv7wIDIkqn4-FcV5qLOl8` | [drive-templates/inspection-log.json](../drive-templates/inspection-log.json) |
| 00｜知识库入口 | doc | `15p78gvvgUYwR2dakurtsAhlhqKJGPF0QvJ0AaM6exJ0` | [drive-templates/kb-index.json](../drive-templates/kb-index.json) |
| 说明｜开通记录 | sheet | `12MNNnZwugIQKXGhE7WTwZNM5TOiRVgdb0bDgyrPkq2g` | [drive-templates/onboarding-record.json](../drive-templates/onboarding-record.json) |
| 说明｜公司档案 | doc | `1UwsRC_Pqt22Po3Y9FumPwdh-Ymv1uAjdMrA9ZqbZwXc` | [drive-templates/profile-doc.json](../drive-templates/profile-doc.json) |
| 运营复盘｜指标表 | sheet | `1oPrVj0QR_DldwdrrlmiHQe-eyEvB_wZ5u1KmlVH76xw` | [drive-templates/retro-metrics.json](../drive-templates/retro-metrics.json) |
| 运营复盘｜建议表 | sheet | `1VCwioLWZmmyUczUMMntakumy_2wCG1PkJNYP_VItX6Y` | [drive-templates/retro-suggestions.json](../drive-templates/retro-suggestions.json) |
| 社媒运营｜内容日历 | sheet | `1ceCDV3OwlrHyigADsqj_zZZ32vyG6G-sAFN7iHkVAVI` | [drive-templates/social-calendar.json](../drive-templates/social-calendar.json) |
| 社媒运营｜历史内容 | sheet | `1RkmLPqvqRxh-gAEObRfEUvI8dwXniTP9BGe9sSyghVQ` | [drive-templates/social-history.json](../drive-templates/social-history.json) |
| 社媒运营｜工作单表 | sheet | `1KBRKWQBdRRnlAfPDOa60c2tZYE1NhsZZLuwr4MZW2Xo` | [drive-templates/social-work-items.json](../drive-templates/social-work-items.json) |
| 视频制作｜任务表 | sheet | `1XZVSlBPzh3b3TT46f7-cDX72biwzVCbXy-yrjPtYn0M` | [drive-templates/video-jobs.json](../drive-templates/video-jobs.json) |

### 怎样建表（开通官的两种做法）

1. **按规格建（推荐，表格用这种）**：读 `drive-templates/<模板>.json`，用用户的 Google 连接调一次 `POST /v4/spreadsheets`，把分页、表头、公式（`formulaValue`）、冻结行、列宽、隐藏列、只提醒保护都放进同一个请求体，`properties.timeZone` 写公司时区；建好后用 `PATCH /drive/v3/files/<ID>?addParents=<文件夹>&removeParents=<原父目录>` 挪进对应文件夹。参考实现：[drive-templates/build_spec.py](../drive-templates/build_spec.py)（`sheet_body()` 就是请求体的拼法）。**不要用 `:batchUpdate`**：NyxID 把它算作危险操作，会弹审批。文档（kind=doc）用 `POST /upload/drive/v3/files?uploadType=multipart`，把 `body` 以 `text/markdown` 上传并转成 Google 文档。
2. **复制模板文件**：`POST /drive/v3/files/<模板文件 ID>/copy`，`parents` 写目标文件夹、`name` 按命名规则。需要模板文件夹已设成「知道链接的任何人可查看」。复制来的表时区是模板的（Asia/Singapore），改时区要 `:batchUpdate`，会弹审批；所以时区不是 Asia/Singapore 的公司，表格用做法 1。

规格里的 `row_formulas`（社群客服｜工作账本的 Work_Log、Weekly_Summary）不建进模板：每追加一行数据，按那一行的行号 `{r}` 把公式写进同一行。`time_zone: "{公司时区}"` 在建表时换成公司档案里的时区。

### 规格从哪来

- 已在首家部署跑着的表（FAQ 表、巡检记录、前台表、社群客服工作账本、舆情记录表）：从组织里的真表抽结构，去掉所有数据行，「说明」「Guide」「活动」页里 ChronoAI 专属的话改成通用说法。
- 还没建过的表（社媒三张、视频任务表、复盘两张、开通记录）：按各岗位 `references/sheet-storage.md` 建。复盘 `周指标` F–I、`X对标` N–Q、`X对标汇总`、`社群对标` F–H 的公式是这次写的，已用样例数据实算核对（Wilson 区间、档位、lift、增长率）。
- 文档：公司档案骨架取自 `metacortex-company-profile` 的 profile-template.md；目录规则取自 drive-layout.md 第一至三节；两份社媒附件按 ChronoAI 同名附件的节留空待填。

## 开通官技能（#276，2026-11-30）

| 项 | ID | 版本 | 可见性 |
|---|---|---|---|
| 技能 `metacortex-onboarding` | `6aedbd26-5ebb-4a6e-a3e9-65ba93d1602e` | 1.0 | **公开** |
| 技能集 `metacortex` | `575966c2-e544-4044-8bd6-c38ecab90d7a` | 1.0 | 仅作者（这一版 Ornn 的技能集权限接口返回 404，设不了共享） |

- 源文件在 `skills/metacortex-onboarding/`：SKILL.md（8 步流程和说话规矩）、references 下 catalog（岗位卡）、connections（接账号、自定义服务、改 Google 审批）、workspace（档案和建表）、hiring（建员工、试运行、规则），`roles/<岗位>/` 是本目录各岗位 onboarding.yaml、members、triggers.yaml 的**副本**，`templates/` 是 drive-templates 的副本。**改了本目录的岗位清单或模板，要同步副本并发开通官新版本。**
- 岗位技能仍是私有。端到端测试账号（用户 68a047e8）已加进各岗位技能的 sharedWithUsers（`metacortex-profile-chronoai` 不共享）。**注意**：用旧的 pub.py 发新版本会把 sharedWithUsers 重置为空，发版后要重新共享（`~/ProductTest-private/metacortex/onboarding/D/tools/share.py`）。
