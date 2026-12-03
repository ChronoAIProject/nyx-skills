# 唯一资源与范围常量表

由content_resources.py生成；员工工具range逐字使用下表名称，不加引号、!或A1后缀。完整/精简/增长共用Content前缀，不能临时发明Full/Lite别名。Grid只用于owner建命名范围和核对坐标。

| 名称 | 分页 | 零基行起/止 | 零基列起/止 |
|---|---|---|---|
| `ContentGate` | 工作单 | 1/13 | 0/11 |
| `ContentControl` | 控制 | 1/2 | 0/14 |
| `ContentMembers` | 控制 | 1/2 | 7/8 |
| `ContentSchedules` | 控制 | 1/2 | 10/11 |
| `ContentEvents` | 事件 | 0/None | 0/18 |
| `ContentMedia` | 媒体回执 | 0/None | 0/15 |
| `ContentArchive` | 归档 | 0/None | 0/4 |
| `ContentOrder01` | 工作单 | 1/2 | 0/16 |
| `ContentOrderState01` | 工作单 | 1/2 | 2/16 |
| `ContentOrderTail01` | 工作单 | 1/2 | 11/16 |
| `ContentOrder02` | 工作单 | 2/3 | 0/16 |
| `ContentOrderState02` | 工作单 | 2/3 | 2/16 |
| `ContentOrderTail02` | 工作单 | 2/3 | 11/16 |
| `ContentOrder03` | 工作单 | 3/4 | 0/16 |
| `ContentOrderState03` | 工作单 | 3/4 | 2/16 |
| `ContentOrderTail03` | 工作单 | 3/4 | 11/16 |
| `ContentOrder04` | 工作单 | 4/5 | 0/16 |
| `ContentOrderState04` | 工作单 | 4/5 | 2/16 |
| `ContentOrderTail04` | 工作单 | 4/5 | 11/16 |
| `ContentOrder05` | 工作单 | 5/6 | 0/16 |
| `ContentOrderState05` | 工作单 | 5/6 | 2/16 |
| `ContentOrderTail05` | 工作单 | 5/6 | 11/16 |
| `ContentOrder06` | 工作单 | 6/7 | 0/16 |
| `ContentOrderState06` | 工作单 | 6/7 | 2/16 |
| `ContentOrderTail06` | 工作单 | 6/7 | 11/16 |
| `ContentOrder07` | 工作单 | 7/8 | 0/16 |
| `ContentOrderState07` | 工作单 | 7/8 | 2/16 |
| `ContentOrderTail07` | 工作单 | 7/8 | 11/16 |
| `ContentOrder08` | 工作单 | 8/9 | 0/16 |
| `ContentOrderState08` | 工作单 | 8/9 | 2/16 |
| `ContentOrderTail08` | 工作单 | 8/9 | 11/16 |
| `ContentOrder09` | 工作单 | 9/10 | 0/16 |
| `ContentOrderState09` | 工作单 | 9/10 | 2/16 |
| `ContentOrderTail09` | 工作单 | 9/10 | 11/16 |
| `ContentOrder10` | 工作单 | 10/11 | 0/16 |
| `ContentOrderState10` | 工作单 | 10/11 | 2/16 |
| `ContentOrderTail10` | 工作单 | 10/11 | 11/16 |
| `ContentOrder11` | 工作单 | 11/12 | 0/16 |
| `ContentOrderState11` | 工作单 | 11/12 | 2/16 |
| `ContentOrderTail11` | 工作单 | 11/12 | 11/16 |
| `ContentOrder12` | 工作单 | 12/13 | 0/16 |
| `ContentOrderState12` | 工作单 | 12/13 | 2/16 |
| `ContentOrderTail12` | 工作单 | 12/13 | 11/16 |

ContentGate即工作单A2:K13，空班只读一次。ContentOrderNN读整槽A:P；ContentOrderTailNN读L:P；ContentOrderStateNN写C:P，严格一行14格，空串表示清空。员工不写A/B，也不更新控制。事件/媒体/归档append后仍GET同一个命名范围，按唯一ID及回执定位记录；updatedRange只作返回元数据，绝不原样当下一次GET的range。

documentId/fileId只取首次固定的12槽映射；账房另有固定日报Doc，copy目的只取固定归档目录。不能从任意回执扩充资源。操作规则与运行覆盖调用同源，开通按实际endpoint ID生成selection.inputs，query参数必须是{required,rule:{type,...}}原生结构。

资源自检见setup-gate.md；部分/截断/缺页或1槽代12槽一律失败。
