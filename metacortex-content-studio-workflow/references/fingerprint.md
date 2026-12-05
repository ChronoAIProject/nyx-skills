# 同稿核对只用 Doc 版本

draft_ref={doc_id,revisionId}，revisionId由docs_get_document或条件写入响应取得，不能手算或用编辑轮次代替。审稿/发布事件只记录此引用与结论，没有正文、来源或快照副本。当前Doc变化触发新一轮；图片hash只读程序输出或固定占位清单。详细失败兜底见storage-d.md。

有活后按revision-binding.md核原始writer事件、本槽L、媒体和image事件。opaque值直接复用工具原值，引用抄错不能当Doc换版，不加编辑轮次；正确Doc实际换版仍重审。
