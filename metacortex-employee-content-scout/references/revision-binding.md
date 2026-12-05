# 稿件版本引用：只传原值，不把传错当改稿

退改入口先分岗位：state=revise的写手尚无本revision的draft事件，先核上一轮拒绝结论/固定Doc身份，再读Doc当前版号条件改稿；不能因本轮draft事件尚不存在而退出，也不再递增已加过的revision。state=drafted的工作室先核当前writer/draft与L；旧revision的media_ref/image属于历史，不参加当前输入绑定比较，重新生成并绑定本轮回执。审稿和发布仅比对当前编辑轮次的原稿/配图/结论，不能把历史事件混入当前引用链。新稿登记后仍逐项核当前原值，不能因此放过本轮r→j抄错。


有活后才读本节。正文仍唯一存槽Doc；新增固定文件Drive只读元数据授权，完整集合仍按同一生成器核对。

# 稳定稿件版本（1.31）

跨岗位的稿件身份是draft_ref={doc_id,revisionId,drive_version}。revisionId保留写手原始Docs返回值用于溯源，禁止把它与后续岗位的Docs令牌作同稿判断；同稿只比较Drive files.get的version原始字符串。不是headRevisionId（Google Doc不返回该字段），不是modifiedTime，不计算哈希、不复制正文或快照。Drive version包括元数据变更，因此改名必须在写手登记之前；登记后禁止工作室/审稿修改Doc或文件名，发布员只准正式发布的原子命名范围占位。彩排发布不写Doc。版本变化一律保守重审，不能默默追认。

先以固定fileId调用drive_get_file(fields=id,version,modifiedTime)，读Doc（READ_FIELDS或REV_FIELDS，统一SUGGESTIONS_INLINE、同一商户Google连接），再读同一Drive元数据。前后version完全相同且等于draft_ref.drive_version才算读到该稿；缺字段/身份不明/截断/缺旧基线都停止，不以当前version填补旧审稿。审后再按同一顺序复核。Docs revisionId即使变化，只要Drive版号不变，不退改、不加轮次；参数fields和suggestionsViewMode不用于推导稿件修改。

写手先改名、以当次Docs revisionId条件写正文，再按上面Drive-Doc-Drive稳定读取，核本次完整写入结果，将实际返回对象一次绑定到工作单与draft事件。后续仅用原值。旧团队已有两字段draft_ref没有Drive基线，不可补个当前值冒充已审；按新一轮交给写手重写/绑定，再重新配图、审稿。正式发布同稿核对完成后，用发布员刚读到的本地Docs revisionId作requiredRevisionId原子占位；绝不能用写手历史令牌，也不以过期令牌失败推断正文已改。占位失败不发、不盲重试；回执未知保留unknown。占位后只核原子回执和命名范围，不把自身占位引起的version变化当上游改稿。

审稿的建议只追加事件页，不写Doc建议/评论、正文或快照，不改名。工作室彩排只写Sheet占位回执，直接传递draft_ref，不读Doc。发布员彩排只读Doc+Drive和审稿链、写Sheet检查结果，不创建命名范围。全部资源只授权12个槽（日报员另有固定日报），Drive GET只给id,version,modifiedTime；不开放列表/历史/评论/删除。端点/范围/离线预检和coverage均由同一生成器更新。


工作单任何更新（含认领/退改/完成）只走write-helper.md及content_write.write_fields；输入按列名，原值绑定，固定A1由content_resources生成，写后逐列核对，错一列即停并记真实failed事件。GET/append保留命名范围；PUT用生成的A1对应命名范围，不再手拼两格。升级按同一生成器完整核对全部12槽授权，不按当前槽修补。


退改接续必须读revision-recovery.md：按本槽当前状态处理本岗位的事，起始轮次不是相等过滤条件；旧稿通过不使新稿跳过，专用窗口后由常规班次续做。
