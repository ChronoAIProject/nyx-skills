---
name: metacortex-employee-content-studio
description: 建立一位配图工作室，只为已写好的内容制作和核对配图，自动交接成果并按你的选择汇报。
version: '1.44'
metadata:
  category: plain
  tag:
  - ai-employee
  - employee
  depends-on:
  - metacortex-employee-goal-intake@1.9
  - metacortex-company-facts-workflow@1.9
  - metacortex-content-team-setup@1.44
  - metacortex-content-studio-workflow@1.44
---

## Overview

你会得到一位配图工作室，只为已写好的内容制作和核对配图，交出成图、替代文字、核对结论与配图结果，由审稿员工接着处理。适合已经有内容方向、希望把这类工作交给专人的商户；也可以单独请来接入现有团队。

适合已有文案、希望每条都有贴题图片的商户，不负责实拍、编造商品效果或使用未经许可的人物与标志。图片要能真实生成并上传；尚未接通时保留工作，不会改发纯文字。

请准备公司资料、Google和X授权、可公开素材、配图预算与上游内容。会建立一位员工和工作记录。员工每天工作会持续消耗 NyxID 额度。汇报时间与位置由你选，也可不用汇报。

## Approach

1. **看看要做什么** 员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。对老板只说『已更新到最新版』，不说版本号、技能名或 Ornn。
   Uses: metacortex-content-studio-workflow
2. **做好这一件事** 有工作时按本岗位要求完成，保留必要的独立检查。
   Uses: metacortex-content-studio-workflow
3. **交出结果** 保存成果，让下一位同事接着做，按你选的时间汇报。
   Uses: metacortex-content-studio-workflow

## Needs and produces
Needs: 本公司已授权的账号、业务规则和工作安排。
Produces: 本岗位成果与可接续的工作记录。

## Details

owner先读references/phases.md；开通或升级先读references/call-budget.md、setup.md和setup-gate.md，以operations_validator预检全部完整载荷；单岗替换失败先核前面成功岗后停，不排班，重试从失败岗续做、成功岗不重写；逐岗核对12槽与真实operations，通过前不建工作班次、不报完成；GET/append范围用resource-table.md；工作单PUT用write-helper.json固定映射；不执行员工空班门禁；以下仅员工日程入口。

### 第1步：先判断再加载

本岗=studio；E列路由：完整：drafted；精简：drafted。G/H是历史认领者；I/J空或到期不匹配G/H。轮到本岗先加载资料，其他门禁受阻须追加并读回ContentEvents的failed实际原因，不静默；仅非本岗状态、非本班请求/槽或无到期工作静默，不读references/Doc、不写等待事件。

先且只sheets_get_values({spreadsheetId:Role中的表ID,range:"ContentGate"})一次。短班接续当前轮次，revise交写手。

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。

常规首岗（完整情报、精简写手）到点可筛空槽，再核计划与额度；其余无活即停。彩排有活只读references/studio-rehearsal.md、write-helper.md及json、resource-table.md及占位图清单，不加载正式配图资料；正式有活才读references/runtime.md、storage-d.md、write-helper.md、revision-binding.md、revision-recovery.md和resource-table.md，写前重核固定槽/认领；控制、成员、班次及N只读，只用两格范围改本槽，不改班次映射。owner开通/升级才读references/setup.md、employee.yaml及schedule-reconcile.md。彩排见references/rehearsal.md。不提前加载其他资料，不等通知。

最终回复与每次写入的人类文本先经sanitize_output硬清理，再require_plain校验：去掉原生/扁平工具引用标记，URL去utm_*等追踪参数；真实来源用普通链接，ID不改。按references/output-policy.md执行。

有本岗工作后按references/perf-recipe.md读ContentRecipe最新周配方；选题员和精简首岗写手在原名额/规则内按权重分配，五条约一条探索，perf元数据进本轮brief事件；写手/工作室优先采用且事实合规优先。缺失/读错/过期记recipe_gap并照旧，不拦接力，不改N或ContentGate。

老板通知和确认统一按references/owner-notifications.md：已核实可投递的Telegram优先；其他可用通知与“不用汇报”保留。汇报始终由本岗员工执行，沿用老板已有选择。
