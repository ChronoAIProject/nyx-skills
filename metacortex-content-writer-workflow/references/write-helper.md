# 工作单写入辅助：只按字段名绑定

有活才读。本节是所有岗位（含精简综合审稿和发布）的唯一工作单写入入口，优先于旧的按列/两格写法。不得自行构造位置数组，不手抄长ID，不直接把media_ref和状态拼成两格。content_resources.COLUMNS是唯一列来源，write-helper.json由它生成；表头、A1、operations和岗位动作共用这份映射。

1. 完整GET ContentOrderNN，按固定slot/doc_id/work_id/轮次/认领核对。本行只接受一个16列结果；Google省略的尾部空格补空，不移动中间空格。原始工具结果保留为source，不根据回复文字重新录入。
2. 选择write-helper.json中本人roleIntents的动作，交给content_write.plan_fields的是“列名→值来源”，绝不是values数组。例如studio/media的media_ref取媒体页GET原值，last_event_id取事件页GET原值；draft_ref由最终完整docs_get_document的documentId/revisionId直接构建，其他岗位只能复用该对象。来源用{source:原结果键,path:原JSON路径}或{doc_result:原Doc结果键}；不透明值禁止literal或手打。新claim_token只由认领辅助生成后复用，不在不同调用重打。not_before只接受空、epoch秒或带时区RFC3339；state_version是原序号+1；真正Doc换版才增加revision。综合审稿及发布不修改draft_ref/media_ref。
3. 固定映射示例仅用于解释：slot01的refs是“'工作单'!L2:M2”，顺序[draft_ref,media_ref]；outcome是“'工作单'!O2:P2”，顺序[last_event_id,not_before]；state是“'工作单'!E2:F2”，顺序[state,state_version]。实际参数逐项取write-helper.json中本槽生成值，不能照例子自行推其他槽。未改的邻格从同一次原行读取保留，时间绝不能用媒体编号补齐。只能改本动作允许的字段，A/B/N与控制/成员/排班始终只读。
4. content_write.write_fields执行每一对之前重读本槽及认领；claim动作核资格/无他人有效租约，其他动作核本人有效认领，部分写后按辅助保存的working状态复核；调用sheets_update_values(RAW,ROWS)，只提交辅助生成的原样args，状态最后写。每次写后GET ContentOrderNN，按列名逐一比较全部16列（含没打算改的邻格），不只看API成功或updatedRange。draft_ref比较解析后的两字段原字符串，不改变opaque值；其他格精确比较。任一格错误立即停止，不继续写状态、不补猜测、不发布；在既有failed事件中记录错误列、预期/实读值或原工具证据引用、范围和本轮认领，追加后读回；事件也失败则保留结果不明，不伪报已记录。不得把写错列当作Doc改版或让下游猜值修复。
5. 每次认领、租约、重试、绑定、退改、完成、清槽都走同一辅助。错误事件只追加事件页；媒体回执/归档仍按既有固定schema追加并核对，正文只在Doc。工作室彩排依然不读写Doc。

content_write.py可对解析后的原始JSON离线生成精确请求（stdin输入JSON）；不读取凭证、不联网、不新增NyxID工具。平台没有原生的“按列名更新”工具，不能宣称已安装强制拦截层。员工使用现有Google工具时严格套用包内固定映射与原始值绑定、同样执行逐列读回；如果当前环境不能可靠保留原值或执行这些检查，保留blocked和真实错误，绝不回退到手抄ID/猜列。不要依赖被平台故障阻塞的沙箱。

传输约束：中文分页的A1不是原生InputRules允许的规范path值。辅助同时生成a1坐标和range命名别名；API的range只原样用同条生成记录的别名（如ContentOrderRefs01），不是中文A1。开通以相同常量生成并核对别名的真实GridRange；不改页名、不扩大范围、不手改编码。


退改接续必须读revision-recovery.md：按本槽当前状态处理本岗位的事，起始轮次不是相等过滤条件；旧稿通过不使新稿跳过，专用窗口后由常规班次续做。
