# 工作室彩排最短路径

彩排专走短路径：核对本槽轮次和draft_ref后，复用固定占位图清单写媒体回执，绑定media_ref并推进checked。不读Doc正文、不构思图片、不搜索素材、不重算哈希、不做OCR/视觉、不调沙箱或上传；检查记not-run-rehearsal。已有同轮回执就补状态，不重复追加。不读写排班或成员映射。

1. 门禁确认drafted后，按两格范围认领并读回。只读本槽元数据核对work_id/revision/run_id/run_mode、账号、draft_ref；不读Doc正文或正式配图资料。
2. GET ContentMedia按event_id查重；已有同轮回执复用，无回执才复制包内固定清单append并读回。SHA取固定清单。receipt标rehearsal、media_id=null、expires_at=null、OCR/视觉=not-run-rehearsal。
3. 只追加本轮image事件与draft_ref，不写正文/图意，GET核对。Refs绑定media_ref，Outcome写事件ID，State最后推进checked并释放认领，逐次读回。只完成这些就退出。

离线适配例content_studio.py；advance用content_resources.write_slot_pairs。正式出图不走此短路；后续独立审稿和发布检查保持完整。
