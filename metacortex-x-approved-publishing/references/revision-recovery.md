# 退回稿件的接续规则

班次轮号round是排班序号；revision是可递增的编辑轮次，run_id/work_id/shift_batch_id才是本次请求身份。每次按本槽当前状态处理本岗位的事，不把instruction的起始轮次当相等筛选条件，不限定第1轮的输入状态。initial_revision只作下界；同请求从1退到2仍是本岗工作。每次认领前重读当前revision/state_version，之后任何变化都停止本次写入。

- revise必归写手；按最新拒绝事件的具体意见改原槽Doc，沿用退回时已经递增的revision，不再加一次；当前revision还没有draft事件是正常的，先读上一轮拒绝结论与正确Doc，不因缺新draft而退出。先改名再条件编辑，直接绑定最终工具返回原值，重新登记draft_ref及draft事件；不改run_id/批次、不增工作量。
- drafted必归工作室；即使第1轮已配过图，也要按当前revision/draft_ref重绑媒体回执；旧revision的media_ref/image先作为历史排除，不把旧图绑定不符当作当前写手抄错。彩排仍走占位最短路径，不读写Doc；旧回执只作历史证据，不能直接满足新稿。
- checked→事实审稿→语气审稿（精简综合审稿）→reviewed→发布检查；每次只认当前revision、draft_ref及媒体绑定。旧稿的通过事件不能使第2轮跳过；同一当前稿已完成的本岗产物才允许查重、只补状态。发布员可在同班完成reviewed→ready-auto→done。
- 质量不合格或正确Doc确实换版：拒绝岗位写真实结论，revision只加1、state=revise、state_version加1并释放认领，作废旧配图/审稿/批准的当前有效性；历史事件保留。仅引用搬运错误按revision-binding.md记failed并停，不能冒充Doc换版或自行修正他人引用。临时失败保留可重试的本岗输入状态/resume_state及not_before；下一班到时继续。不能把可修的退稿一律写成blocked后永久跳过。
- 旧blocked仅原责任岗位可候选核查：用last_event_id定位原failed事件，核注册actor、work/revision/run/模式和读回；仅retry_code=quality/source-correction可退revise并加1，temporary-read/temporary-write/upstream-delay可回该岗位的resume_state，且重试次数≤2、not_before已到、无有效租约。用content_state.retry_blocked及write-helper的recover配方重读/写回，不能凭自由文本原因猜测解除；不得凭“第二轮”解锁缺授权/缺老板同意、撤回、发布意图或unknown。无法确认原因仍保留阻塞。发布结果不明先核真实回执，绝不重发。

专用窗口：ContentSchedules按当前work_id/run_id的已读回shift_end_at（RFC3339或epoch）与本槽绑定，员工只读不改。窗口未结束，常规cron不认领该at-shifts行；窗口结束且无有效租约/未决发布意图，常规班次接管当前状态，不要求owner重排、清控制或在线。过期at退出。缺失/不完整窗口不猜测解除隔离；先保留待续并记真实阻塞。常规续做保留run_mode=rehearsal，不能转成正式发帖。不同表/槽Doc/work/run/批次、撤回和非账房终态仍退出。

空班仍先只读一次ContentGate；只有当前状态轮到本岗（含revise→writer、到期的本岗重试/旧blocked待核）才加载本岗材料和必要控制。新稿必须重走链路，不依赖NyxBot转交、等待或另建检查日程。真正无活才静默结束；两轮内来不及做完就由窗口后的常规班次续做，不假报已完成。

工作单更新仍只走write-helper.md按列名/原始返回值绑定，状态最后提交、每次逐列读回。审稿和发布不写正文或快照。离线content_state/content_entry是可执行参考，不是新增平台工具；模板不假设已安装Python中间件。
