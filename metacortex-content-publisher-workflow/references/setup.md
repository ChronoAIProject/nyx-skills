> 入口必须先读phases.md：更新和彩排分属两个老板回合，第一阶段结束后不能继续；第二阶段变更即结束，不迁移或补常规日程。

# 开通、升级与排班

资源及operations不是自由发挥：先读resource-table.md、operations-d.json和setup-gate.md。完成12槽真实GET、全部命名范围及每岗完整operations的逐项匹配自检后，才准创建运行班次或说搭建/更新完成；不以owner自己的服务权限代替员工授权。

owner先读storage-d.md、operations-d.json、schedule-reconcile.md及本角色employee.yaml；运行员工不执行搭建。先问真实缺信息，确认公司规则、Google及X/沙箱连接；以一句引导问句取得自动写入同意，立即set_approval_mode(false)并list_approval_configs读回，再建员工。创建12槽/固定日报/归档文件夹，仅owner拥有开通时创建能力；一次写入真实operations，完整读回路径及输入限制，之后不扩权。

升级重新渲染description和persona的全部Role、Persona并按员工ID完整读回；nyxid__remember记“对老板不提版本号、技能名、Ornn，只说结果”，remembered为非空记忆ID。保留公司资料/身份/暂停/汇报选择。核对每位员工日程执行者是本人，缺了先补好、完整读回才说更新完成；禁止退回统筹。D迁移保留旧表和记录，旧状态不当作新审稿。老板只听“已更新到最新版”。

开通常规日程先问：“团队先每天9点、13点、17点各工作一轮，每天大约消耗的额度区间：按实测更新。你想先用每天三轮，还是换个频率？回我『每天三轮』或你想要的时间就行。”记录work_frequency_choice，等回答后才建cron；已有明确选择沿用，账房每天一次。再问汇报时间/位置，可不用汇报，reporting_choice保存后沿用。真实异步运行证据再判断能工作，不等员工跑完；正式须#3104修复上线并真实带图发帖。内容员工没有来宾，不让老板去Conversation Routes或后台排查。

只保留五类关卡；审批、测试或其他故障只说结果和一个可做的下一步，不说技术名词。彩排采用两轮专用班次，完整/精简/增长按排班表；建好即退出，不等待、不轮询，老板问时读工作单。精简未配账房时，owner维护日程按同一storage-d归档/日报规范执行，维护权限不交给发布员。


升级到本模板先暂停本团队运行入口，owner把旧N中的完整shift_plan_json/shift_ids_json按work_id/run_id搬到ContentSchedules并读回，N只留请求绑定；保留真实已建日程ID及时间，不重新建已用短班。owner修改同名ContentOrderStateNN的真实范围为E:F，补建其余两格范围；用expected_revision替换旧selection（不叠加），逐岗完整读回通过新门禁后，恢复原暂停/频率选择。只授本表及固定12槽，既有业务数据保留。

owner写N的请求绑定必须包含work_id；请求与班次映射分别按work_id/run_id存，完整班次只在ContentSchedules。员工不为常规单初始化而写N。

班次建完、完整读回确认后立即结束。NyxBot不给自己建任何核对、收尾或汇报日程，当天、次日都不例外；结果由日报员写进日报。精简团队沿用已有的发布员结果记录和已选日报安排，不为本次新增owner日程。

### 十二槽授权固定，不随彩排切槽

开通/升级在第一阶段逐岗运行上述完整门禁；本次彩排前仅按phases.md轻量证明不变，变化就结束另轮升级。所有角色的Sheets GET/PUT必须一次保存ranges_for(role,tool)生成的12槽完整集合；Doc/Drive按operation_inputs对应岗位保存12个固定Doc及必要的日报/归档限制。不能因本次只用03槽而把operations缩成ContentOrder*03，不能按轮次临时切换权限。需要修复时先完整分页合并旧selection，按本岗完整生成集合一次替换并读回，保留其他已授权服务；不是只append当前槽或只修情报员。逐岗核全部range/documentId/fileId，缺任何槽或必需端点都不建班、不报完成。实际处理仍只写当前认领槽，不能把12槽授权理解为可改控制/成员/排班。


开始工作前先按setup-gate.md预检所有岗位完整operations载荷和content-bounds.md护栏。部分替换失败：先读回确认已成功岗，保存checkpoint并停下；不建班、不派活。重试从失败岗继续，前面成功岗只读确认不重写。


### 升级调用预算

遵守call-budget.md：同轮授权预检视图复用，不在替换前重读；替换后完整读回一次。已成功checkpoint只在snapshot、revision和目标规则不变时轻量核对；其余完整分页。分片每个ref/part只读一次，结果跨检查共用。日程清单同阶段复用，发生删除/修改后和短班创建后完整刷新。所有安全门禁保持，失败不排班、不派活、不等待。先估算完整路径（含结果分片）是否严格小于200；不能声称全部账号有同一上界。两阶段已批准：升级只在第一阶段，回复后本轮结束；第二阶段轻量证明不变才清理和建at，变化即结束、另轮升级，不回退迁移。详见phases.md。
