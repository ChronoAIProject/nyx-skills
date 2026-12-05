# 工作室彩排最短路径

暂停只拦正式生产，run_mode=rehearsal照常接力；不真上传/发帖、不改正式暂停，撤回仍停止。同一规则适用于完整8岗和精简4岗（含综合审稿、发布检查与对账），不得因ContentControl=paused跳过彩排。先核对本槽受信绑定的run_mode/run_id及班次，不能靠口头“彩排”绕过其他门禁；未知模式不放行。

彩排专走短路径：核对本槽轮次和draft_ref后，复用固定占位图清单写媒体回执，绑定media_ref并推进checked。不读Doc正文、不构思图片、不搜索素材、不重算哈希、不做OCR/视觉、不调沙箱或上传；检查记not-run-rehearsal。已有同轮回执就补状态，不重复追加。不读写排班或成员映射。

1. 门禁确认drafted后，按两格范围认领并读回。只读本槽元数据核对当前work_id/revision/run_id/run_mode、账号、writer事件和draft_ref；旧revision的媒体回执只作历史，不能让它阻止本轮重新绑定；不读Doc正文或正式配图资料。
2. GET ContentMedia按event_id查重；已有同轮回执复用，无回执才复制包内固定清单append并读回。SHA取固定清单。receipt标rehearsal、media_id=null、expires_at=null、OCR/视觉=not-run-rehearsal。
3. 只追加本轮image事件与draft_ref，从本槽L直接复用对象，不手抄长版号；GET核对媒体/image事件与writer原绑定逐字符一致。不一致不推进checked，按revision-binding.md保留冲突证据停下，不写Doc、不增加轮次。不写正文/图意。Refs绑定media_ref，Outcome写事件ID，State最后推进checked并释放认领，逐次读回。只完成这些就退出。

离线适配例content_studio.py；advance只用content_write.write_fields，media_ref/last_event_id直接绑定已读回媒体/事件的原值。正式出图不走此短路；后续独立审稿和发布检查保持完整。


工作单任何更新（含认领/退改/完成）只走write-helper.md及content_write.write_fields；输入按列名，原值绑定，固定A1由content_resources生成，写后逐列核对，错一列即停并记真实failed事件。GET/append保留命名范围；PUT用生成的A1对应命名范围，不再手拼两格。升级按同一生成器完整核对全部12槽授权，不按当前槽修补。


退改接续必须读revision-recovery.md：按本槽当前状态处理本岗位的事，起始轮次不是相等过滤条件；旧稿通过不使新稿跳过，专用窗口后由常规班次续做。

账号只读control-account.md约定的ContentControl.verified_account，按CONTROL_INDEX解析，核对本槽input_binding.account；get_me原始id/username已由owner登记。彩排工作室不需要自己的X服务，不向老板另问账号或授权。
