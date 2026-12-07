# 所有岗位的统一输出与写入前检查

适用scout、planner、writer、studio、fact-review、voice-review、reviewer、publisher、ledger。回复全文（尤其末尾）、稿件、选题、来源、审稿结论/建议、媒体回执、事件、日报、发帖文字与文件名，在发送或每次写入之前都检查一遍；无活仍静默结束。

1. 检查完整待发文字或待写的人类文本字段，含工具返回后补到句尾的来源。拦截citeturn330617search0、citeturn732117view0以及cite、turn数字search/view/fetch/file/image数字、【…†…】与工具专用引用符号；相邻多个标记逐个处理，不能只检查正文而漏掉运行回复。
2. 自己的输出出现标记时，用该工具结果真实来源的普通https/http链接改写，再检查全文。多来源保留各自普通链接；不能编网址，也不能删掉必要证据。没有可核对来源时先查原结果，仍没有就不发送/写入含标记的文字，如实写证据不足，不声称核实通过。
3. 普通网址或文字来源可保留。opaque ID、modifiedTime、revisionId和机器权限证据原值复用，不做文字替换。审稿/发布若在写手原Doc中发现标记，退给写手新一轮修改；只改自己的结论/回复，不修改原Doc、不复制正文、不写快照。
4. 最后一步重新检查最终回复全文（包括最后一句）或本次写入全部人类文本字段，通过才发送/保存；任何后添文字都重新检查。此规则也适用于失败回复，不能把工具引用原样透传。

离线辅助：plain_reply(role,text,source_links)统一检查九岗最终回复；prepare_output用真实marker→URL映射改写自己的文本；require_plain/human_values拒绝遗留标记。原生工具环境按上述同一规则检查，Python辅助不是平台强制拦截器。Docs/Sheet/文件名的写前护栏继续拒绝未清理内容。
