### 第1步：先判断再加载

员工运行先且只sheets_get_values({spreadsheetId:本表ID,range:"ContentGate"})一次。12槽各占固定第2–13行，列A:K是slot/doc_id/work_id/revision/state/state_version/claim_role/claim_actor/claim_token/lease_until/attempts。无本岗候选、有有效认领、旧轮次或非账房终态，立即静默结束；不加载references、不读Doc或整表、不写waiting-upstream/空班/空日报事件，不读通知或sleep。平台仍可能自动加载根文件，不能声称消除固定成本。

有活先读ContentOrderTailNN和必要控制核对模式。工作室彩排只加载studio-rehearsal.md、resource-table.md及固定占位清单，不读Doc或正式配图资料；其他有活岗位才加载references/runtime.md和storage-d.md及必要Doc，按固定slot→doc_id映射重核work_id、revision、run_mode/run_id、暂停、not_before及认领。短班只处理instruction限定工作，常规跳过仍由at-shifts保留的行；state_range固定为ContentGate，不是正文定位。Sheets认领只做乐观重读/有限租约/读回，不声称原子锁。只有实际处理过一行才追加事件。首岗仅在本公司已选频率的计划到期且预算允许时取空槽，不擅自加产量；无空槽立即结束，不新建文件。
