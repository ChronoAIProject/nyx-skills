# 开通、升级与排班

owner先读storage-d.md、operations-d.json、schedule-reconcile.md及本角色employee.yaml；运行员工不执行搭建。先问真实缺信息，确认公司规则、Google及X/沙箱连接；以一句引导问句取得自动写入同意，立即set_approval_mode(false)并list_approval_configs读回，再建员工。创建12槽/固定日报/归档文件夹，仅owner拥有开通时创建能力；一次写入真实operations，完整读回路径及输入限制，之后不扩权。

升级重新渲染description和persona的全部Role、Persona并按员工ID完整读回；nyxid__remember记“对老板不提版本号、技能名、Ornn，只说结果”，remembered为非空记忆ID。保留公司资料/身份/暂停/汇报选择。核对每位员工日程执行者是本人，缺了先补好、完整读回才说更新完成；禁止退回统筹。D迁移保留旧表和记录，旧状态不当作新审稿。老板只听“已更新到最新版”。

开通常规日程先问：“团队先每天9点、13点、17点各工作一轮，每天大约消耗的额度区间：按实测更新。你想先用每天三轮，还是换个频率？回我『每天三轮』或你想要的时间就行。”记录work_frequency_choice，等回答后才建cron；已有明确选择沿用，账房每天一次。再问汇报时间/位置，可不用汇报，reporting_choice保存后沿用。真实异步运行证据再判断能工作，不等员工跑完；正式须#3104修复上线并真实带图发帖。内容员工没有来宾，不让老板去Conversation Routes或后台排查。

只保留五类关卡；审批、测试或其他故障只说结果和一个可做的下一步，不说技术名词。彩排采用两轮专用班次，完整/精简/增长按排班表；建好即退出，不等待、不轮询，老板问时读工作单。精简未配账房时，owner维护日程按同一storage-d归档/日报规范执行，维护权限不交给发布员。

常规班次instruction：完整scout、精简或增长writer在所选计划到点时带intake_due=true；其他员工false。先读A2:K13筛空槽，有候选才读控制核对本轮计划、额度和确定work_id，再预留固定行。选题员只认领仍空白或本请求已预留的槽，不新建文件。
