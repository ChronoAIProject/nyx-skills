# 彩排：同一套员工日程与状态机

老板说“先彩排一遍”就是明确选择；配图不可用而未选择时问一次“配图暂时还不能用，要先让团队彩排一遍、只看完整成果不发出去吗？回我『先彩排』就行。”等真实回答。彩排不是正式上岗，不能解除blocked-platform-bug: NyxID#3104。

搭建者只在Sheets追加一行run_mode=rehearsal与独立run_id，完整从requested开始、精简从brief开始。可按顺序各run_schedule_now({id:已有员工日程ID})一次，或等待各岗下一圈；调用成功不代表员工已完成，不能等待并转交。每个员工到点自己按references/contract.md重读认领/产物/状态写回规则工作。任何一岗慢了或失败，只留该行状态/原因，不阻止其他行下一圈。

完整：情报→选题→写手→工作室→事实审稿→语气审稿→发布检查，账房每天对账。精简：写手→工作室→综合审稿（事实+语气两项）→发布检查，由发布员或owner只读日报日程汇总。内容增长另有原1.7舆情员工独立定时分析，摘要进汇报。真实角色和服务调用证据照存，不能owner冒充员工或把建好日程当完成协作。

工作室不调用沙箱、图片服务或X媒体上传；使用包内references/rehearsal-placeholder.json与png.b64，64×64、179字节固定纯色PNG，SHA-256=21f2c19ee24680602803deed5ef2aea8e2e6d5c8bc5d50a87b16189175b66c18。只复制比对这个已给值，不让模型手算。记录runtime=rehearsal-placeholder、rehearsal=true、asset=package:references/rehearsal-placeholder.png.b64、media_id=null、expires_at=null、OCR/视觉=not-run-rehearsal；不能假装生成/上传或真实成图质量通过。保存image_event_id、input_fingerprint与完整input_snapshot，写checked，审稿下一次自行消费。

写手按references/fingerprint.md一次保存完整正文和content_fingerprint；审稿和发布员只比对当前轮次、指纹、完整正文/来源与媒体快照，不重算text_sha或综合SHA-256。缺旧字段只退给写手补齐，不能用“全文和综合输入的SHA-256未核验”阻塞已真实完成的彩排。不要用占位字符串冒充哈希。

发布员真实GET /users/me核对账号，检查同轮独立审稿、规则/模式/run_id、正文/来源/媒体快照、计划时间与publish_window_end、控制、预算、去重与敏感边界；不通过如实写原因。只不执行真正POST /tweets，写rehearsal-passed事件、state=done:rehearsal、“彩排：通过，未发出”和would_publish_text=如果正式发会发的完整正文，不写publish-intent/published、假media_id或假链接。图片真实检查/上传标not-run-rehearsal，不伪造完成。

账房真实对账并出彩排日报，rehearsal_passed单列、production_published=0；正式can_publish拒绝彩排事件和占位图。模式/轮次/暂停变化即停止旧结果；重复认领复用已有event，不能重复产出通过记录。彩排行完成即终态，工作日程仍保留给以后的请求，不自动改成production，不把彩排接受转换成正式首稿批准。

老板只看结果，例如实际全链完成后：“彩排走完了：选题、写稿、配图和两道审稿、发布检查都通过，内容没有发出。正式发出需要等配图恢复。”精简版不声称做过情报/选题/独立账房。没完成就只说已完成的部分与下一步，不报工具、版本、技能名或后台核对过程。
