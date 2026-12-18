# 完整周报与归档（仅本岗资源）

owner预建一个空报告工作位Doc、一个周报归档文件夹、每个已核同行一个空运行checkpoint Doc，真实ID写同一档案0索引及本岗Role。报告不是稿件或知识页。Google规则只允许本岗写这些固定Doc，并只可把这个报告工作位copy到固定归档文件夹。员工不创建任意Doc、不授Drive全盘搜索。

报告内容契约3072字符：结论640＋最多11岗发现各64＋最多3项改进各256＋来源512＋缺口320＋标题128。超长精简重写，不多次拆写绕限。表里只放192字符以内的短索引，RetroReports K是简短摘要，不再当全文备份。所有原始ID/revision/modifiedTime直接取返回值；人类文本经content_output清理，不能处理opaque字段。

按report_storage.py固定映射：
1. docs_get_document fields=documentId,revisionId,body(content),namedRanges，suggestionsViewMode=SUGGESTIONS_INLINE，确认工作位空。若已有retro-report/<报告号>标记，恢复该报告，不覆盖。
2. 同批两步insertText（index=1）＋createNamedRange（范围1:2），requiredRevisionId取本次原始revisionId。完整读回与待写人类文本逐字比（仅Google末尾换行可多一个）。
3. Drive.files.get fields=id,version,modifiedTime，保存modifiedTime。copy前再核同值；drive_copy_file仅此固定工作位→固定归档文件夹，name≤160。Drive返回的id、parents、webViewLink直接用于RetroReports登记（12列按REPORT_FIELDS），读回逐列一致。copy后再读工作位modifiedTime确认不变；version不同不误伤。modifiedTime变则标档案不可用并重审，不能登记完成。
4. 成功登记且读回后，用最新Docs revisionId在同批删除本报告namedRange与正文（endIndex-1，位置≤8192）。失败/结果不明不清正文、不盲copy；先查本报告号的RetroReports及copy回执checkpoint。没有可确认的copy回执时保留工作位并记blocked，下一次沿既有断点核实，不制造第二个同名周报。

checkpoint Doc只存本同行cycle/as_of/原account_id、opaque token≤512、本页最多20个原ID（每个≤32）、page_ref及已知copy回执等短状态，总≤3072字符。cursor_plan取原Doc endIndex和revisionId，最多delete＋insert两步CAS；写完完整读回。token不是人类文本，不清洗、不截断、不放公开报告或业务表。不同同行使用不同固定Doc。
