# 收数（核心与可选）

每周一在员工自己的日程执行。先读取同一profile_doc_id的覆盖与时间窗，再取ContentEvents/Archive/Performance、KBInspection和BusinessResults，期间一致、测试/生产分开。保留工具原始数字、缺口、读取范围与收数号。

计数/公式按已知指标定义计算，复杂区间与配方从预建RecipeCalc读结果；没有执行器不假称运行Python。Google公式由owner开通按specs初始化，员工不改表结构。将结果追加RetroWeekly，把成功/failed/gap写RetroRuns，读回核对。无某项数据仍给其余有依据结果。

高级采集timings、signals、qa-sample、kappa是可选：只有当前确有授权且实际可调的计算服务才提交，返回真实run_id/结果才引用。403、无端点、超时或无执行器各记gap，不依赖任何固定服务名、主机或内部故障状态。它们不成为周报、建议、配方的关口。不采集私人聊天或把访客原话发到外部服务。

X：用档案5的已核账号和实际存在的公开GET端点，按发布回执ID过滤；权限失效时保留断点等本人恢复，不能借其他账号。正常无人恢复时记录gap保留真实Google核心；验收约定现场恢复时明确等待，不能提前收尾。

原收数、同行与报告拆成本岗三个阶段，避免完整200帖收数再挤入周报/同行。collect-own只读发布回执取公开指标、写Performance和Keys并读回；collect-peer按x-bench.md每轮一位同行最多2页；report读取Google计算值、真实消费KBInspection和BusinessResults，写周报/建议/配方。阶段都是真实同岗日程，不由NyxBot统筹。未取完页保存checkpoint，不能把页上限当完整覆盖。
