# 输入（逐字与cross-role契约一致）

只读同一第二代档案的0/4/5/7/8节，读取已开通覆盖。不能依赖其他私有岗位。

- 内容团队：社媒运营｜工作单ContentEvents、ContentArchive、ContentPerformance。按真实published_url去重，production的done:published才进公开表现；彩排仍可统计交接流程但不算曝光。槽正文不是计数来源。
- 资料管理员：资料库｜巡检记录KBInspection=`巡检!A:P`。kb.inspection_on_time分子C=end,D=schedule,P=是，按E计划时间落在窗口；分母取档案8里日程应出现次数，漏跑也算分母。manual不进分母，有start无end算中断，不修改原巡检记录。
- 数据分析员：经营分析｜指标表BusinessResults=`结果!A:I`，列为报告编号/指标/期间/数值/单位/计算式/来源范围/缺口/回读时间。引用同期间且有来源的结果作经营背景，不自己另算覆盖，不另建经营指标表。
- 知识消费：KnowledgeIndex和FAQPending只读摘要与状态，不把待核实内容当事实。巡检按时率和知识更新件数只来自真实巡检号/修改回执。
- 其他已选岗位：沿档案7覆盖映射读取对应业务表；未开通写无，缺字段或无权限如实gap，不猜列。

读后写RetroRuns含原表ID/范围/记录号；每条a/d/e/f必须有真实GET记录才能宣称通过。
