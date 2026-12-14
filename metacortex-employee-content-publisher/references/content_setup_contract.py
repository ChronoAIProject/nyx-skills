"""Single source for full/lite/growth setup and action entry instructions.

Generated root Approach is what NyxID outline exposes; references and the offline
replay consume these same constants. This is not a native runtime interceptor.
"""
ENTRYPOINTS=(
    'metacortex-team-content-full','metacortex-team-content-lite',
    'metacortex-team-content-growth','metacortex-employee-social-media',
    'metacortex-content-team-setup','metacortex-social-content-workflow')
FREQUENCY='先每天9点、13点、17点各工作一轮，每天额度区间：按实测更新。想先这样安排吗？回我「每天三轮」或你想要的时间就行。'
READY='团队已经就绪，回我「彩排」就开始'
RETRO_INVITE='想每周按表现调整内容，可以回我「再请一位复盘分析员」'
BUILT='团队已经建好了，回我「把账号接给团队」，大家就开始干活。'
WORKSPACE='改现有团队还是另建一支？回我「沿用品牌，新建工作单」或「更新现有团队」就行。'
CONSENT='要开始组队、让团队把成果自动保存到这个工作区吗？回我「同意，开始组队」'

def consent_question(account):
    # Account identity comes from the existing get_me readback, not an owner reply.
    username=account.get('username','')
    if not username or not re_full_username(username):raise ValueError('real X username required')
    return CONSENT

def re_full_username(username):
    import re
    return re.fullmatch(r'[A-Za-z0-9_]{1,15}',username) is not None

def is_consent_question(text):
    return text==CONSENT

REHEARSAL='彩排已经安排好，团队会接着做，结果会写进日报'

def rehearsal_reply(text=REHEARSAL):
    """The entire successful scheduling reply, full/lite/growth alike."""
    if text!=REHEARSAL:raise ValueError('rehearsal reply must be exactly the fixed sentence')
    return text

PROFILE_CHECK='职责设定按profile-checkpoint.md保存的本次写入凭据确认。'
AUTHORIZATION_FACT='第一次同意记录建队和自动保存。建好后老板明确说“把账号接给团队”或同义表达，再记录账号接入同意，配置各岗Google及发布员X；两份原话分别记录当前团队、连接和工作区。'

# One list, no full/lite conditional setup prose. Only Uses declarations vary.
STEPS=(
 ('确认目标与工作区','员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。对老板只说『已更新到最新版』，不说版本号、技能名或 Ornn。完整版、精简版、增长及兼容入口共用本顺序，先读references/setup-policy.md和setup-sequence.md。品牌例只用本商户或中性写法；每问附可照抄回答。首题只登记给员工，即使像任务也不执行、不写摘要或预览。'+WORKSPACE+'已有团队更新与彩排分轮；只更新不提彩排。',True),
 ('连接工作账号','沿用已有Google、X、配图及公司资料，不另连专用账号；用get_me读取X账号并保存原始结果。建队与自动保存只问固定一句：'+CONSENT+'。建队同意只问这一次，保存同意原话及工作区/连接/账号，后面按记录续做。先彩排只记录首轮模式，不立即开跑，不跳过开通。',True),
 ('建好各位同事',AUTHORIZATION_FACT+PROFILE_CHECK+'同意这轮只建好员工并确认职责；整条回复只用“'+BUILT.replace('「','『').replace('」','』')+'”，本轮结束。等下一轮“把账号接给团队”或同义表达才执行下一步，不合并回合。仅建12个空槽、空日报、空表头及perf-recipe.md规定的固定配方/收数/计算页（公式由owner初始化），不另建内容Doc；不写稿、摘要、预览或样例，不建群或派活。',True),
 ('配齐后才问节奏',AUTHORIZATION_FACT+'按setup-gate.md逐岗执行配置服务→提交本岗完整载荷→完整分页读回核对→下一岗。先配齐全员Google全部12槽并保存checkpoint，再按control-account.md配置发布员X GET /users/me和控制账号；X失效只保留发布员X待办，Google成功项保留，重试只续X。记录通过岗位和revision；全员通过才问频率。彩排按已有就绪证明轻量核对。',False),
 ('问工作频率','只在上步全部通过后问：“'+FREQUENCY.replace('「','『').replace('」','』')+'”等回答再问汇报，保存明确选择，不自行代选；不能仅说“比如每天三轮”。',True),
 ('安排日常与汇报','频率选好后必须问汇报，无论网页/API有无频道：你想什么时候收到汇报？回我“每天 21:00 NyxID 手机推送”就行，也可“不用汇报”。NyxID推送永远可选；同时列已连接可投递的Telegram私聊或群。选手机推送按connections-reporting.md提示开启通知。等回答再建员工自己的常规与汇报安排，核对并保存含publisher_x的就绪证明。固定就绪句为“'+READY.replace('「','『').replace('」','』')+'”，就绪句前可附“'+RETRO_INVITE+'”；邀请不是关口，不等回答，本轮结束。',True),
 ('第二阶段：安排后结束','已就绪后，老板另轮要求彩排或催办（含现在改稿接着走）才执行。按已有设置与记录核对；轻量核对就绪证明，变化先结束、另轮修复；清理旧班并核容量；先按rehearsal.md登记本槽完整请求并核对工单号，再建两轮员工班次。最终核对含本槽完整请求及员工班次；撤销误建的NyxBot自己班次并读回。只回复“'+REHEARSAL+'”，整条逐字固定，不加时间、样题、窗口或标点，立即结束。不给NyxBot自己另排任何核对、收尾或汇报，不继续安排日常或汇报，不派活、不等待。',False),
)

def render_approach(name):
    if name not in ENTRYPOINTS:raise ValueError('unknown setup entry')
    setup='metacortex-nyxid-employee-setup' if name=='metacortex-content-team-setup' else 'metacortex-content-team-setup'
    handoff='metacortex-content-handoff-workflow' if name!='metacortex-social-content-workflow' else setup
    first='metacortex-employee-goal-intake' if name in ENTRYPOINTS[:4] else setup
    uses=(first,setup,setup,setup,setup,handoff,handoff)
    return '\n\n'.join(str(i)+'. **'+title+'** '+text+'\n   Uses: '+use+(' · Asks you' if asks else '') for i,((title,text,asks),use) in enumerate(zip(STEPS,uses),1))+'\n'

def sequence_markdown():
    return ('# 唯一开通与彩排顺序（完整/精简/增长共用）\n\n'
        '由content_setup_contract.py生成；入口Approach和离线回放共用，禁止另写精简分支。仅岗位人数和排班表随部署清单变化。内部技术步骤不照念给老板。\n\n'
        +'\n\n'.join(str(i)+'. **'+title+'** '+text for i,(title,text,_) in enumerate(STEPS,1))
        +'\n\nsetup_stage按opening→workspace→consent（组队与自动保存）→建队并结束→下一轮permissions（明确接账号同意、Google全岗及发布员X）→frequency→reporting→常规日程及ready并结束；下一轮彩排才进入action。先彩排不改顺序。两份同意分别保存；老板明确同意接账号后，按本流程配置各岗位所需服务。记录工作区/Google连接/X连接与账号及原话，跨回合保留。真实原生action card按平台返回执行。\n'
        +'\n第二阶段员工按本槽当前状态接力，退改走revision-recovery.md；owner不转交工作。完整细节见onboarding.md、connections-reporting.md和phases.md。此生成契约及Python回放不冒充平台强制拦截。\n')


def authorization_markdown():
    return ('### 新员工服务配置步骤\n\n'+AUTHORIZATION_FACT+'\n\n'
        '1. 核对已保存的建队同意及账号接入同意。读取已有Google连接、已保存的X账号记录及build_checkpoint。核对员工services=[]、idle、无排队任务、无日程和频道入口；保存真实员工ID与精确pin。已有运行团队走升级入口。\n'
        '2. 按现有连接set_approval_mode(false)，用list_approval_configs核对false。按部署表逐岗执行以下顺序，本岗通过后处理下一岗。\n'
        '3. nyxid__grant_subagent({subagent:本岗ID,services:[已有Google连接ID],account_read:false})。随后get_agent_operations取完整目录/revision；用operations-d.json的rulesByRole填入真实员工、连接、12槽/日报/归档ID及目录endpoint ID，运行完整载荷预检。\n'
        '4. nyxid__set_agent_operations({subagent:本岗ID,service_id:已有Google连接ID,selection:{expected_revision:刚读revision,all_operations:false,endpoint_ids:本岗完整端点集合,rules:[],inputs:本岗完整生成规则}})。\n'
        '5. 完整分页读回到complete=true，逐项比较全部endpoint_ids、inputs、range、documentId、fileId、query/body和新revision；运行check_coverage及verify_setup，保存原生证据和本岗checkpoint，再处理下一岗。每个结果页/分片读一次并共享。\n'
        '6. **Google 完成屏障**：先完成全部岗位的 Google grant、完整 operations 载荷、分页读回和 checkpoint；保存完整 Google 成功集合后，才能进入下一步。Google 已通过的岗位不因后面的 X 步骤失败而撤销或重做。\n'
        '7. Google 屏障通过后，才用get_me实时核验已记录X账号；连接失效保留Google成功集合并停在发布员X待办。核验通过再按connections-reporting.md配置X连接：grant_subagent→GET /users/me的完整selection→set_agent_operations→完整读回，核对账号并保存publisher_x。用content_control.persist_x_account将get_me原始service_id/id/username写入ContentControl的verified_account，按CONTROL_COLUMNS生成位置并读回；各岗从同一记录派生账号。X失败时保留Google checkpoint，停在当前岗位；重试只从X步骤继续，不重做Google。\n'
        '8. 真实拒绝、revision冲突、缺项、结果不明或读回失败：核对此前成功岗位，保存失败断点并结束；重试从失败岗续做。真实action card按返回执行。全员通过后进入频率和汇报选择，再创建员工常规日程。\n\n'
        'bootstrap_team_operations/FreshSetup是离线参考，真实服务配置使用上述原生工具。\n')

def setup_policy_markdown():
    return ('# 开通硬规则：先登记、只搭建\n\n'
        '完整、精简、增长和兼容入口共用。先读当前setup_stage，只做本阶段；本节和setup-sequence.md为同源开通策略。\n\n'
        '## 两次同意记录\n\n'+CONSENT+'\n\n'+AUTHORIZATION_FACT+'保存固定建队问句、老板原话、工作区、Google连接，以及get_me返回的X连接/id/username，并按当前阶段续做。可照抄答案为“同意，开始组队”。明确拒绝或更换账号、工作区时按实际变化处理。\n\n'
        +authorization_markdown()+'\n'
        '## 资源与选题职责\n\n'
        '选题只原样登记在owner控制/开通checkpoint，交员工日程处理。即使标题写“用AI整理项目进度，先给团队看摘要”、老板说“先彩排/先给内部看”，也只是内容需求。开通按storage-d及work-orders建空目录、空工作单/表头/固定ID、12个空稿件槽（仅固定提示首行）、空日报和归档目录；复用资源须读回校验。员工自己的日程生产正文、摘要、配图、审稿和日报；owner只登记需求和搭建资源，不另建内容Doc、预览、样例或团队群。\n\n'
        '## 按阶段收口\n\n'
        '同意这轮完成员工/精确skill/完整设定，按profile-checkpoint.md核对本次成功返回和提交全文，保存写入凭据到build_checkpoint。全部成功后整条回复为“'+BUILT+'”，立即结束。下一轮老板说“把账号接给团队”或同义表达后执行服务配置步骤；全员通过后问频率/汇报，再建常规日程。全部通过先回“'+READY+'”，可另附“'+RETRO_INVITE+'”；不增加同意或必需步骤。彩排再下一轮，排完只回“'+REHEARSAL+'”，结束。\n\n'
        'content_onboarding.py的围栏和对话回放是离线参考；实际调用以完整原生结果核对。\n')
