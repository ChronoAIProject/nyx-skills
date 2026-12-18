---
name: metacortex-content-writer-workflow
description: 只写有依据的文案和配图说明，按文图同轮记录交给下一位。
version: '1.44'
metadata:
  category: plain
  tag:
  - ai-employee
  - workflow
  depends-on:
  - metacortex-content-handoff-workflow@1.44
---

## Overview

只负责写有依据的文案和配图说明，把文案、逐句证据、配图意图、图上文字和替代文字交给工作室。适合需要这类专门工作的商户，不代做其他岗位。

需要完整的上游资料和公司规则；成果留下记录，后续工作按既定安排继续，敏感公开内容先请你决定。

## Approach

1. **领取工作** 员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。读取本岗位所需内容和已有记录，缺项只追问缺项。
   Uses: metacortex-content-handoff-workflow
2. **完成本职** 按岗位边界完成这一类事，不能把自查算作独立审稿。
   Uses: metacortex-content-handoff-workflow
3. **交接成果** 把文案、逐句证据、配图意图、图上文字和替代文字交给工作室，并保留已完成与未完成的结果。
   Uses: metacortex-content-handoff-workflow

## Needs and produces

Needs: 本公司规则、工作单和当前上游产物。
Produces: 文案、逐句证据、配图意图、图上文字和替代文字；交接对象与可核对记录。

## Details

owner先读references/phases.md；开通或升级先读references/call-budget.md、setup.md和setup-gate.md，以operations_validator预检全部完整载荷；单岗替换失败先核前面成功岗后停，不排班，重试从失败岗续做、成功岗不重写；逐岗核对12槽与真实operations，通过前不建工作班次、不报完成；GET/append范围用resource-table.md；工作单PUT用write-helper.json固定映射；不执行员工空班门禁；以下仅员工日程入口。

### 第1步：先判断再加载

本岗=writer；E列路由：完整：brief,revise；精简：brief,revise。G/H是历史认领者；I/J空或到期不匹配G/H。轮到本岗先加载资料，其他门禁受阻须追加并读回ContentEvents的failed实际原因，不静默；仅非本岗状态、非本班请求/槽或无到期工作静默，不读references/Doc、不写等待事件。

先且只sheets_get_values({spreadsheetId:Role中的表ID,range:"ContentGate"})一次。短班接续当前轮次，revise交写手。

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。

常规首岗（完整情报、精简写手）到点可筛空槽，再核计划与额度；其余无活即停。有活才读references/runtime.md、storage-d.md、write-helper.md、revision-binding.md、revision-recovery.md和resource-table.md，写前重核固定槽/认领；控制、成员、班次及N只读，只用两格范围改本槽，不改班次映射。owner开通/升级才读references/setup.md、employee.yaml及schedule-reconcile.md。彩排见references/rehearsal.md。不提前加载其他资料，不等通知。

最终回复与每次写入的人类文本先经sanitize_output硬清理，再require_plain校验：去掉原生/扁平工具引用标记，URL去utm_*等追踪参数；真实来源用普通链接，ID不改。按references/output-policy.md执行。

有本岗工作后按references/perf-recipe.md读ContentRecipe最新周配方；选题员和精简首岗写手在原名额/规则内按权重分配，五条约一条探索，perf元数据进本轮brief事件；写手/工作室优先采用且事实合规优先。缺失/读错/过期记recipe_gap并照旧，不拦接力，不改N或ContentGate。

有本岗工作后先按references/workspace-v2.md读同一profile_doc_id；按cross-role-contract.md的c读取KnowledgeIndex/FAQIndex定位知识Doc与verified FAQ（来源J、状态M），写手把knowledge_id/faq_id/来源写本稿Doc来源；事实审稿独立重读。选题员从新知识出题，配方读取沿b。资料不可读记明确gap，不装私有技能。owner配置必须用workspace_operations.py的content_rules合并精确跨表GET，只扩只读，不扩任何PUT。

老板通知和确认统一按references/owner-notifications.md：已核实可投递的Telegram优先；其他可用通知与“不用汇报”保留。汇报始终由本岗员工执行，沿用老板已有选择。
