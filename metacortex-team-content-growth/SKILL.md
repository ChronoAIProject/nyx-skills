---
name: metacortex-team-content-growth
description: 内容增长：四位内容同事与一位舆情分析师配合，必须配图，按规则自动工作并按你的选择汇报。
version: '1.45'
metadata:
  category: plain
  tag:
  - ai-employee
  - combination
  depends-on:
  - metacortex-employee-goal-intake@1.9
  - metacortex-company-facts-workflow@1.9
  - metacortex-content-team-setup@1.44
  - metacortex-content-handoff-workflow@1.44
  - metacortex-employee-brand-watch@1.10
---

## Overview

你会得到5位各司其职的同事：写手、综合审稿、配图工作室、发布员，再加一位舆情分析师，持续整理公开口碑。适合已有素材和方向、希望轻量持续发图文的商户。每人只干一类事，不由同一人包办。

配图暂不可用时可先彩排全部分工，交完整正文但不发出；正式首稿连同配图给你看一眼，之后事实与语气检查合格的常规图文自动按时发布。两套都必须配图；图片未接好时会保留未完成，不会发成纯文字。危机、额外价格和规则外承诺先请你决定，不承诺粉丝或销量增长。

请准备Google、X与平台配图服务和公开检索账号及公司资料。会建立这些员工和共同工作记录，保留现有资料。员工每天工作会持续消耗 NyxID 额度，各位分别计量。汇报时间和位置由你选，也可不用汇报。

## Approach

1. **确认目标与工作区** 员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。对老板只说『已更新到最新版』，不说版本号、技能名或 Ornn。完整版、精简版、增长及兼容入口共用本顺序，先读references/setup-policy.md和setup-sequence.md。品牌例只用本商户或中性写法；每问附可照抄回答。首题只登记给员工，即使像任务也不执行、不写摘要或预览。改现有团队还是另建一支？回我「沿用品牌，新建工作单」或「更新现有团队」就行。已有团队更新与彩排分轮；只更新不提彩排。
   Uses: metacortex-employee-goal-intake · Asks you

2. **连接工作账号** 沿用已有Google、X、配图及公司资料，不另连专用账号；用get_me读取X账号并保存原始结果。建队与自动保存只问固定一句：要开始组队、让团队把成果自动保存到这个工作区吗？回我「同意，开始组队」。建队同意只问这一次，保存同意原话及工作区/连接/账号，后面按记录续做。先彩排只记录首轮模式，不立即开跑，不跳过开通。
   Uses: metacortex-content-team-setup · Asks you

3. **建好各位同事** 第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。职责设定按profile-checkpoint.md保存的本次写入凭据确认。同意这轮只建好员工并确认职责；整条回复只用“团队已经建好了，回我『把账号接给团队』，大家就开始干活。”，本轮结束。等下一轮“把账号接给团队”或同义表达才执行下一步，不合并回合。仅建12个空槽、空日报、空表头及perf-recipe.md规定的固定配方/收数/计算页（公式由owner初始化），不另建内容Doc；不写稿、摘要、预览或样例，不建群或派活。
   Uses: metacortex-content-team-setup · Asks you

4. **配齐后才问节奏** 第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。按setup-gate.md逐岗执行配置服务→提交本岗完整载荷→完整分页读回核对→下一岗。先配齐全员Google全部12槽并保存checkpoint，再按control-account.md配置发布员X GET /users/me和控制账号；X失效只保留发布员X待办，Google成功项保留，重试只续X。记录通过岗位和revision；全员通过才问频率。彩排按已有就绪证明轻量核对。
   Uses: metacortex-content-team-setup

5. **问工作频率** 只在上步全部通过后问：“先每天9点、13点、17点各工作一轮，每天额度区间：按实测更新。想先这样安排吗？回我『每天三轮』或你想要的时间就行。”等回答再问汇报，保存明确选择，不自行代选；不能仅说“比如每天三轮”。
   Uses: metacortex-content-team-setup · Asks you

6. **安排日常与汇报** 频率选好后必须问汇报，无论网页/API有无频道：你想什么时候收到汇报？优先给已核实可投递的Telegram及可照抄回复；NyxID手机推送和“不用汇报”保留。NyxID推送永远可选；同时列已连接可投递的Telegram私聊或群。选手机推送按connections-reporting.md提示开启通知。等回答再建员工自己的常规与汇报安排，核对并保存含publisher_x的就绪证明。固定就绪句为“团队已经就绪，回我『彩排』就开始”，就绪句前可附“想每周按表现调整内容，可以回我「再请一位复盘分析员」”；邀请不是关口，不等回答，本轮结束。
   Uses: metacortex-content-handoff-workflow · Asks you

7. **第二阶段：安排后结束** 已就绪后，老板另轮要求彩排或催办（含现在改稿接着走）才执行。按已有设置与记录核对；轻量核对就绪证明，变化先结束、另轮修复；清理旧班并核容量；先按rehearsal.md登记本槽完整请求并核对工单号，再建两轮员工班次。最终核对含本槽完整请求及员工班次；撤销误建的NyxBot自己班次并读回。只回复“彩排已经安排好，团队会接着做，结果会写进日报”，整条逐字固定，不加时间、样题、窗口或标点，立即结束。不给NyxBot自己另排任何核对、收尾或汇报，不继续安排日常或汇报，不派活、不等待。
   Uses: metacortex-content-handoff-workflow

## Needs and produces

Needs: 公司资料、自有Google/X、平台配图服务、内容方向与节奏。
Produces: 5位独立同事、首份文图、真实带图发布记录和所选汇报。

## Details

老板催“现在改第2版、改完继续走配图审稿模拟发布”或“现在重新接手”，先按references/urgent-intent.md走加急at班次；不消息派活、不等待。

内容团队Role/Persona按references/profile-checkpoint.md：创建/更新时保存提交全文与成功返回；彩排前只核skill pin、operations、日程和checkpoint。名单截断不阻断就绪，不要求全文重读。

开通按references/setup-policy.md登记选题并建模板空资源；老板同意组队后，按本流程配置各岗位所需服务。按当前阶段配置并核对，员工建好只回固定继续句并结束。

按references/onboarding-replies.md保存一次组队同意并使用本阶段固定回复。每个问句附可照抄答案；品牌例使用当前商户或中性写法。

按references/connections-reporting.md保存实际X账号，开通配置Google和发布员X GET /users/me并完整读回，保存publisher_x；汇报列出真实可投递选项，彩排核对已有证明。

开通严格分建队/下一轮授权两个回合，先读references/onboarding.md和call-budget.md；同意后只创建/设定/装技能并结束，老板回“把账号接给团队”才授权，禁止合并。已知根preview与岗位材料只读一次，技能revision写前/后各核一次，不重复搜索工具。

开通使用已有Google连接；按setup-gate逐岗grant_subagent→set_agent_operations完整载荷→完整读回核对→下一岗。频率与汇报各问一句并等明确回答。

owner首次开通先读references/onboarding.md，再读references/phases.md；开通或升级先读references/call-budget.md、setup.md和setup-gate.md，以operations_validator预检全部完整载荷；单岗替换失败先核前面成功岗后停，不排班，重试从失败岗续做、成功岗不重写；逐岗核对12槽与真实operations，通过前不建工作班次、不报完成；GET/append范围用resource-table.md；工作单PUT用write-helper.json固定映射；不执行员工空班门禁；以下仅员工日程入口。

### 第1步：先判断再加载

先且只sheets_get_values({spreadsheetId:Role中的表ID,range:"ContentGate"})一次。A/B固定槽/Doc，C/D工作号/轮次，E/F状态/状态序号，G:K认领/租约/次数。没轮到本岗、有有效租约或不同请求就静默结束，不读references/Doc/整表，不写等待事件。账房仅对实际结果对账，其他岗位终态退出；短班只认指定请求，按本槽当前状态处理本岗位的事；revise交写手，退改轮次不跳过。

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。

常规首岗（完整情报、精简写手）到点可筛空槽，再核计划与额度；其余无活即停。有活才读references/runtime.md、storage-d.md、write-helper.md、revision-binding.md、revision-recovery.md和resource-table.md，写前重核固定槽/认领；控制、成员、班次及N只读，只用两格范围改本槽，不改班次映射。owner开通/升级才读references/setup.md、employee.yaml及schedule-reconcile.md。彩排见references/rehearsal.md。不提前加载其他资料，不等通知。

第二代集成开通：先读workspace-v2.md与role-setup.md，共用profile_doc_id/FAQ/知识索引/巡检/经营结果与建议表，映射写档案0/4/5/7/8。给planner/writer/fact-review或reviewer授workspace_operations.py的content_rules精确只读；所有原两格状态PUT不扩，setup-gate逐一核对跨表GET。已有X不可用时Google/建队/彩排仍可完成，publisher记录X核验待恢复，正式生产保持暂停；真人恢复后只补X段，不重建员工。不因为缺X改变固定就绪句。

第二代集成开通：先读workspace-v2.md与role-setup.md，共用profile_doc_id/FAQ/知识索引/巡检/经营结果与建议表，映射写档案0/4/5/7/8。给planner/writer/fact-review或reviewer授workspace_operations.py的content_rules精确只读；所有原两格状态PUT不扩，setup-gate逐一核对跨表GET。已有X不可用时Google/建队/彩排仍可完成，publisher记录X核验待恢复，正式生产保持暂停；真人恢复后只补X段，不重建员工。不因为缺X改变固定就绪句。

老板通知和确认统一按references/owner-notifications.md：已核实可投递的Telegram优先；其他可用通知与“不用汇报”保留。汇报始终由本岗员工执行，沿用老板已有选择。
