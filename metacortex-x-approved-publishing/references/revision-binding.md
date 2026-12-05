# 稿件版本引用：只传原值，不把传错当改稿

退改入口先分岗位：state=revise的写手尚无本revision的draft事件，先核上一轮拒绝结论/固定Doc身份，再读Doc当前版号条件改稿；不能因本轮draft事件尚不存在而退出，也不再递增已加过的revision。state=drafted的工作室先核当前writer/draft与L；旧revision的media_ref/image属于历史，不参加当前输入绑定比较，重新生成并绑定本轮回执。审稿和发布仅比对当前编辑轮次的原稿/配图/结论，不能把历史事件混入当前引用链。新稿登记后仍逐项核当前原值，不能因此放过本轮r→j抄错。


有活后才读本节。正文仍唯一存槽Doc，字段/端点/授权不变。

1. 以固定槽A/B、work_id、编辑轮次、run_id和注册写手身份定位本轮writer/draft原事件，核对本槽L的draft_ref={doc_id,revisionId}与原事件相等。不能把最新工作室/审稿事件当原稿版本来源。revisionId是不透明字符串：从工具解析结果直接复用完整对象/值，不凭记忆重打、不删减、不手动拼接或规范化；写入前与读回后逐字符比较原值。JSON空格/键顺序可不同，两个字段的字符串必须完全相同。
2. 写手先drive_update_file改好name，再读/条件写Doc；最终docs_get_document核对documentId、revisionId与写入回执后，直接把该返回值绑定到本行和draft事件，读回一致才推进drafted。登记之后本轮不再改名或写Doc；真改稿才开新一轮并重新绑定。写手自己不把返回值重新抄成另一串。
3. 工作室彩排不读写Doc；媒体回执与image事件的draft_ref均从同一本槽L对象直接序列化；写前和读回都核对同轮writer/draft、媒体与image事件。一个字符不符也不能推进checked。若已有错误回执，不覆盖历史、不默默改成当前Doc版号，记本岗失败并保留证据、停止推进；不能以修正引用之名换Doc/正文或追认旧审稿。写前发现参数抄错则直接丢弃未提交参数，从原始结果重新构建后核对再写。
4. 审稿/发布先核绑定链，再对固定doc_id以同一商户Google连接、SUGGESTIONS_INLINE读取documentId和revisionId（正文只读原Doc）。绑定链不一致记binding-mismatch，有限重读原始字段；不得宣称Doc被改、不得revision+1退revise，不改Doc、不代改上游回执、不放行发布。未提交的抄写错误修好后再续做；已落表冲突保留阻塞，不能自报通过。没有完整工具证据不编造observed_revisionId。
5. 绑定一致后，完整读取正确Doc确有新revisionId，才按原规则revision+1退revise、撤销旧审稿与媒体，重新审；只凭ID变化不能推断谁改了哪段。Google也允许内部因素改变ID，仍保守重审。字段缺失/分片未取全/读错Doc或连接身份不一致先修读取，不当作改稿；不可把当前版号直接换进draft_ref沿用旧结论。审后再读核对。审稿/发布始终不写正文/快照。

content_docs.py的verify_binding/verify_document区分引用不一致、读取不完整和真实版号不同；这是离线参考，不是平台新增拦截层。模型实际执行也须遵守此顺序。不新增事件类型、端点或范围；遇到无法证明的原值保留阻塞，不猜值。


工作单任何更新（含认领/退改/完成）只走write-helper.md及content_write.write_fields；输入按列名，原值绑定，固定A1由content_resources生成，写后逐列核对，错一列即停并记真实failed事件。GET/append保留命名范围；PUT用生成的A1对应命名范围，不再手拼两格。升级按同一生成器完整核对全部12槽授权，不按当前槽修补。


退改接续必须读revision-recovery.md：按本槽当前状态处理本岗位的事，起始轮次不是相等过滤条件；旧稿通过不使新稿跳过，专用窗口后由常规班次续做。
