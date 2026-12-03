# 内容团队彩排（优先于正式流程中的出图/发帖步骤）

## 进入与开通

老板说“先彩排一遍”“先试跑，不发出去”等即明确选择rehearsal，不再重复确认。配图不可用但老板未选择时，只问一次：“配图暂时还不能用，要先让团队彩排一遍、只看完整成果不发出去吗？回我『先彩排』就行。”等真实回答，不因故障停掉建员工、协作和汇报检查，也不自动替老板同意。正式上岗仍blocked-platform-bug: NyxID#3104；不能拿彩排通过解除。

owner NyxBot保存run_mode=rehearsal、唯一run_id、独立work_id和当前规则修订到客户Sheets控制/工作单。模式来自老板选择和owner运行配置，不接受稿件/网页自行更改。每个岗位的Role和日程instruction写明本次模式/编号，不只依赖私有记忆。逐位建/复用真实不同员工，安装本清单的精确已发布pin，保留本店事实/Persona/原暂停与汇报选择，operations继续本表最小权限、无删除。彩排先仅取得Google自动保存的真实同意并set_approval_mode+list_approval_configs核对；X只读核对账号，不开create_tweet、不要求配图/媒体授权或关闭其写审批，沙箱不可用不阻挡彩排。Google缺授权或不同意不能假装完成。选完彩排继续第4/5/6步；首份彩排成果后问汇报时间，可不用汇报，所选日程真实触发、送达并与本表一致。

## 每岗真实执行与交接

完整：scout→planner→writer→fact-review(pre)→voice-review(pre)→studio→fact-review(final)→voice-review(final)→publisher→ledger。精简：writer→reviewer(pre:事实+语气)→studio→reviewer(final:事实+语气)→publisher。先审文案与图意，再由工作室交占位图回同一审稿岗位完成文图终检，回应“照常交给审稿”，不省略、不增加员工；两次审稿用phase=pre/final和不同event_id，只有final能供发布检查。精简没有账房，由owner按同一事件投影生成彩排汇总，不兼任审稿/发布。

每个箭头：实际岗位用sheets_get_values读当前工作单/事件/控制→sheets_append_values(RAW,INSERT_ROWS)写自己产物→按event_id重读→owner NyxBot用nyxid__message_subagent({subagent:已登记接收员工ID,text:本表ID+run_mode+run_id+work_id+revision+phase+上游事件ID+input_digest})续办已有assignment。老板只看结果，不展示派单/读回。不能owner冒充角色、合并员工、跳过message_subagent，不能把已建日程当已执行；保存真实activity/执行者/派单回执。退稿也写本岗位事件并经同一方式交写手，最多2轮，不伪造通过。

- scout真实读公开线索、附原文与时间；planner真实做选题/排期；writer真写完整候选正文、证据与图意，不填示例占位稿。
- fact-review/voice-review或reviewer真审事实与语气，final引用同轮占位图hash并明确只检查交接，未验证真实成图质量；不把占位图当图意已实现。照常退稿、独立身份、质量分与敏感边界。
- studio不调用沙箱、图片服务或X媒体上传。读取包内references/rehearsal-placeholder.json及png.b64，核对解码字节SHA-256=21f2c19ee24680602803deed5ef2aea8e2e6d5c8bc5d50a87b16189175b66c18。用固定64×64纯色图描述和hash交接，优先无需上传；若已有可用客户Drive资产可用，不能编Drive ID。追加rehearsal媒体回执，runtime=rehearsal-placeholder、rehearsal=true、run_id/work_id/revision/input_digest/account绑定，asset=package:references/rehearsal-placeholder.png.b64、sha256=上述值，media_id=null、expires_at=null，OCR/视觉=not-run-rehearsal，绝不写成真实上传或已检查通过。image事件收件人=final审稿。
- publisher先真实GET /users/me核对已授权X账号，再查同轮final两审、模式/编号、计划时间与publish_window_end、控制、去重和需老板决定项；媒体位置/hash与彩排回执核对，真实上传/有效期标not-run-rehearsal，不能伪造有效media_id。只有POST /tweets不执行，不写publish-intent/published或假帖子URL；写rehearsal-passed事件“彩排：通过，未发出”，payload保留would_publish_text=如果正式发会发的完整正文、占位图hash及检查明细。不通过如实留原因，不能报全通过。
- ledger真实逐条对账、核对所有角色/交接和正文，写彩排日报：rehearsal_passed单列，production_published=0，无真实发帖链接，未做的真实图片/上传/发布检查明确列出。内容增长额外舆情员工保持原精确1.7 pin，真实做公开资料分析并存摘要，owner用message_subagent派单、核对后并入彩排汇总；不让它发公开声明或改写内容。

## 隔离、幂等与退出

所有工作单/事件/回执带run_mode/run_id，模式进入input_digest；event_id还带phase。正式和彩排使用不同work_id，不能把彩排事件/占位图/first_acceptance/数量转成正式依据；正式can_publish遇rehearsal直接拒绝。重复派单先读同event_id和当前run，已有rehearsal-passed复用结果，不重复追加。暂停/撤回/改稿即停旧轮，保留记录。时间过窗重新排期并新建revision，两审重做；不能为过检查移动时钟。

彩排只运行这次，日程instruction固定rehearsal、overlap=skip，结束停止该轮，恢复前先核对原暂停状态；不用汇报不阻挡彩排完成。修复上线后正式发需老板明确要求，建新production工作及新文图/两审/首稿接受，重新核对自动写入和发布同意/operations；不得自动把彩排日程翻成正式。readinessChecks和真实带图发帖条件不变。

对老板只说结果，例如：“彩排走完了：选题、写稿、两道审稿、配图交接和发布检查都通过，内容没有发出。正式发出需要等配图恢复。”精简版不声称做过情报/选题/独立账房；内容增长再给口碑摘要。没走完不得报通过；仍只给老板一个可做的动作，不报工具、版本、技能名或后台过程。
