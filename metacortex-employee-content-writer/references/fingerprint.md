# 正文与输入指纹：可直接复制核对

模型不手算SHA-256，不重算整套材料摘要，不把字符数当通过条件。业务指纹是引用和轮次校验，不是密码学防篡改证明；安全仍靠本表最小权限、独立岗位、常规与专用入口隔离和快照逐字段一致。

写手创建唯一draft_event_id，保存content_fingerprint=work_id/r{revision}/draft/{draft_event_id}，同时用RAW写完整text_snapshot、source_snapshot和正文。规范化只将CRLF/CR变成LF，不删空格/换行，不做Unicode规范化，不改大小写、标点或链接。写后重读这些值一致即可。source_snapshot保存原始JSON文本，不重新美化或排序。

工作室沿用该content_fingerprint，写入唯一image_event_id和input_fingerprint={content_fingerprint}/image/{image_event_id}。input_snapshot包含工作编号、编辑轮次、完整规范化正文、来源原文、媒体事件/字节hash、账号、计划/截止、规则修订、模式和run_id。审稿员保存同一个input_fingerprint与input_snapshot，发布员逐字段比较当前行、工作室和两审的快照。后续只读/复制/比对，绝不重算文本哈希。相同指纹但正文或任一快照字段不同仍须退回，不能放行。

任何正文/来源/图意/图片/目标账号/排期/规则变化，新revision，指纹随之改变，旧审稿和人工同意作废。同字节媒体重传只更新账号/有效期检查。行号仅供按work_id定位，不能作为永久标识。1.8旧记录保留原样，下一次续做创建新轮指纹，不补写假哈希。图片hash只用沙箱程序真实输出，彩排读取固定包内hash，发布包hash由发布脚本算。
