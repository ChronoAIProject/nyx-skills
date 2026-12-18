# 第二代四岗开通（owner搭建，员工执行）

先读workspace-v2.md。只有一份第二代档案。旧档案不混用、不覆盖，若用户明确选新建就建“AI 员工 · 公司名”新根。先记录本次公司、负责人、时区、来源、支柱与配比；按已选岗位从同一specs建空资源，登记真实ID并核对。用户提供的原始材料保存01 资料库/原始资料，知识维护员依据它工作，owner不代写成品知识或稿件。

1. 已保存两次同意的本次团队沿用；新建先问“要开始组队、让团队把成果自动保存到这个工作区吗？回我「同意，开始组队」”。这轮只建所选岗位、完整Role/Persona、精确公开pin和必要预载，均services=[]且不传task，保存成功回执；最后“团队已经建好了，回我「把账号接给团队」，大家就开始干活。”并结束。单岗只建本岗，不自动带其他岗位。知识维护是既有资料管理员转为第二代，只有一位。
2. 老板说“把账号接给团队”后逐岗grant Google→以实际catalog构造完整operations→set→分页读回逐项比较，下一岗；元数据名单截断不要求读全文，Role/Persona用写入回执checkpoint。跨岗位只增加白名单GET，workspace_operations.py生成精确规则。每条one_of≤100，不设余量；JSON写体≤65536、根预载≤65536；没有程序执行器时照已有生成JSON，不假称执行Python。
3. 公司档案、FAQ、知识索引、巡检表、4知识Doc、经营指标表与建议表为全局同一集合；file.*只记成功读回的ID。若对应角色尚未开通，空资源可先建、消费gap不挡其他工作，不能自加员工。发布X坏不挡Google、知识/分析/复盘核心及彩排；只停真实发帖与公开指标/对标。本人明确会现场重连时在X步骤保存断点等待确认，不把它当已通过。
4. 问频率与汇报，每句附可照抄回复。默认工作每天09/13/17三轮、复盘每周一，资料管理员每天两次；老板明确选择才建。老板通知和确认按owner-notifications.md优先使用已核实可投递的Telegram，先给对应可照抄回复；NyxID手机推送及“不用汇报”始终保留，未有可投递Telegram时建议“每天21:00 NyxID手机推送”，不给网页/API承诺“发这里”。未启推送用真实settings_link提醒，无额外关口。
5. 所有常规日程执行者是该岗位自己的agent_id，deliver_to按选择；NyxBot不建自己的核对/汇报、不消息派活、不等员工。彩排/加急由员工一次性班次按现有接力规则；owner建好且最终读回后结束。只读/写入业务结果必须由员工真实工具完成；owner不能代写日报/知识/配方冒充验收。
6. 新媒体仍走content setup-gate固定12槽；此外所有根携带cross-role.json/schema，确认跨岗位GET能读同一档案、Knowledge/FAQ和指标结果；读回范围和operations逐字一致。知识写手/事实审稿docs_get_document只扩展4个知识Doc+档案，docs_batch_update_document绝不扩写知识/档案。资料管理员写知识不写稿，分析员写经营结果不写周报，复盘写周报/配方不改经营结果。

单岗职责与Persona以该根references/runtime.md为准，实际ID、表头、工具名写在完整Role中（description≤2048、persona≤2000），明示本次固定权限与唯一档案。复杂公式或源文件分片使当前回合估计≥200则在自然阶段存checkpoint请继续，不能靠自动续做绕过。每个(ref,part)只读一次，不重复源写；没有平台get_agent工具不捏造。

建表时按specs的tabs.grid_properties与named_ranges建真实命名范围，tab先映射实际sheetId再addNamedRange；列界和读写字符串取schema.py，不能只写进文档而漏建范围。已存在同名表必须按档案真实ID复用。原始资料source_doc_ids和分析源source_sheet_ids/source_ranges同时写档案及员工Role、operations；范围一字不差，不能授通配发现。

内容operations的resources必须包含workspace=本公司真实绑定。content_docs.operation_inputs已在唯一生成器中合并只读资源，coverage、完整迁移、规则指纹和checkpoint共用它；不能只在提交时临时合并，再用旧集合做完整比对。
