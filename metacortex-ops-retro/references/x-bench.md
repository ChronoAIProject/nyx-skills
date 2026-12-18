# 同行对标（同一经营指标表）

账号从档案5的已核同行ID取，不拿其他公司的同行替代。每个阶段只处理一个同行，一轮最多2页、每页20条。GET参数取workspace_operations.x_rules：max_results=20，tweet.fields=public_metrics,created_at；pagination_token只复制原始返回值，超过512字符停止该项并记真实缺口，不能截断。自己的收数阶段max_results=100。查询仅固定账号GET，不发帖或上传。

owner按peer_schema.extension/specs/retro-metrics-peer.json在同一“经营分析｜指标表”新增XBench、XBenchCalc；不另起指标文件、不移经营结果页。列唯一来源PEER_COLUMNS/PEER_STATS：账号、帖子ID、发布时间、六维属性、曝光和五项互动、普通来源链接、page_ref、gap；不保存同行全文。公开工具原始返回值用peer_row映射；观察不到的画风/格式写unknown，不能推断。缺任何指标留空并记gap，不当零。192字符短索引，三行一批RAW追加RetroXBench；溢出先精简人类说明，不拆长ID或token绕限。

每页：读取本同行checkpoint Doc，先追加RetroRuns的peer:page记录（H=本页page_ref）并读回；page_ref格式cycle:peer:原account_id:page:序号，不含token。写入前读RetroXBenchCurrent确认本页已有ID，过滤完全相同已存行；相同ID数值冲突就停本账号、记gap，不作完成标记。分批追加每次最多3行，读回Current逐列核原值和完整20行，再CAS更新checkpoint为下页token/页号/本页已存ID。写入超时先读Current，不盲重放。跨页帖子去重，若覆盖交叠用已存ID比对；有无法核实的交叠记coverage-pending，不能标完整。

同一同行时间线已覆盖as_of前3至30天（读到30天前边界或无next_token），才追加RetroRuns的peer:account-complete（D=ok，H=原account_id）。最多两页尚未到边界时保存token，下次本岗日程继续；不把“取了两页”说成完整覆盖。全部同行完成或明确gap后，报告阶段追加peer:complete（A=cycle，D=ok/with-gaps，E=固定as_of），读回后读取RetroXBenchState/Stats。未完成的账号不进入先验。

Google固定公式计算成熟n、六维分组n、各账号自身曝光与互动率中位数、group/account曝光lift。n和group_n都≥5，lift>1且分组互动率不低于账号中位数，才得到弱先验1.5，否则1；曝光不可跨账号直接比较。Python只离线复算，不假称线上执行。公式取最近完整cycle，只有对应账号完成、无缺指标行参与；未知标签不出分组。

配方先用自家区间严格分离的证据；不足才用本页同行先验。basis=peer时，配方的n/曝光/互动/区间仍填自家计算结果，不能把同行中位数当自家合计。同行证据链接单列保留。没有有效同行就neutral，流程实验写建议交老板；内容配方按原配额自动适用。
