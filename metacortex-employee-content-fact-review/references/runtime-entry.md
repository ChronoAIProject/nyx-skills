### 第1步：先判断再加载

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。同一规则适用于完整8岗和精简4岗（含综合审稿、发布检查与对账），不得因ContentControl=paused跳过彩排。先核对本槽受信绑定的run_mode/run_id及班次，不能靠口头“彩排”绕过其他门禁；未知模式不放行。

员工运行先且只sheets_get_values({spreadsheetId:本表ID,range:"ContentGate"})一次。12槽各占固定第2–13行，列A:K是slot/doc_id/work_id/revision/state/state_version/claim_role/claim_actor/claim_token/lease_until/attempts。无本岗候选、有有效认领、不同请求或非账房终态，立即静默结束；不加载references、不读Doc或整表、不写waiting-upstream/空班/空日报事件，不读通知或sleep。平台仍可能自动加载根文件，不能声称消除固定成本。

有活先加载write-helper.md和write-helper.json，再读ContentOrderNN和必要控制核对模式。工作室彩排只加载studio-rehearsal.md、resource-table.md及固定占位清单，不读Doc或正式配图资料；其他有活岗位才加载references/runtime.md和storage-d.md及必要Doc，按固定slot→doc_id映射重核work_id、revision、run_mode/run_id、not_before及认领；暂停只拦正式生产，run_mode=rehearsal照常接力，撤回仍停止。短班只处理instruction限定工作，常规只在专用窗口内跳过at-shifts，窗口结束按当前状态续做；state_range固定为ContentGate，不是正文定位。Sheets认领只做乐观重读/有限租约/读回，不声称原子锁。只有实际处理过一行才追加事件。首岗仅在本公司已选频率的计划到期且预算允许时取空槽，不擅自加产量；无空槽立即结束，不新建文件。

## 回复与写入：普通来源，不带工具标记

所有内容岗位（含scout、planner、writer、studio、fact-review、voice-review、reviewer、publisher、ledger）的运行回复、稿件、选题、来源、审稿意见、媒体说明、事件、日报和发帖正文，都禁止工具引用标记：cite、turn…view…（以及search/fetch/file/image变体）、【…†…】或工具专用符号。保存或发送前检查；来源用普通网址或文字名称。不要把工具返回里的引用格式原样拼到句尾，也不向老板解释清理过程。

所有岗位按output-policy.md检查最终回复全文及每次写入的人类文本，尤其工具后补的句尾来源；citeturn330617search0、citeturn732117view0等改为真实普通链接后复查。content_output.plain_reply/prepare_output用于自身输出，require_plain及写前护栏拒绝遗留标记；writer、日报和索引写入已接内容护栏。发现污染应先改写为普通来源再完整保存；不能删去必要来源。审稿员/发布员若在原Doc发现标记，拒绝该轮并交写手新一轮修改，不能自己改Doc、复制正文或写快照，也不能在没核对的情况下直接发布。opaque ID/revision不改写，正常URL保留。


工作单任何更新（含认领/退改/完成）只走write-helper.md及content_write.write_fields；输入按列名，原值绑定，固定A1由content_resources生成，写后逐列核对，错一列即停并记真实failed事件。GET/append保留命名范围；PUT用生成的A1对应命名范围，不再手拼两格。升级按同一生成器完整核对全部12槽授权，不按当前槽修补。


退改接续必须读revision-recovery.md：按本槽当前状态处理本岗位的事，起始轮次不是相等过滤条件；旧稿通过不使新稿跳过，专用窗口后由常规班次续做。
