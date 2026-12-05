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
BUILT='团队已经建好，回我「继续」我把大家的工作安排好'
WORKSPACE='改现有团队还是另建一支？回我「沿用品牌，新建工作单」或「更新现有团队」就行。'
CONSENT='团队会用你的 Google 和 X（@实际用户名）在这个工作区保存成果、核对账号，可以开始组队吗？回我「同意，开始组队」就行。'

def consent_question(account):
    username=account.get('username','')
    if not username or not re_full_username(username):raise ValueError('real X username required')
    return CONSENT.replace('实际用户名',username)

def re_full_username(username):
    import re
    return re.fullmatch(r'[A-Za-z0-9_]{1,15}',username) is not None

def is_consent_question(text):
    prefix,suffix=CONSENT.split('实际用户名')
    return text==CONSENT or (text.startswith(prefix) and text.endswith(suffix) and re_full_username(text[len(prefix):-len(suffix)]))

REHEARSAL='彩排已经安排好，团队会接着做，结果会写进日报'

# One list, no full/lite conditional setup prose. Only Uses declarations vary.
STEPS=(
 ('确认目标与工作区','员工先判断有没有轮到自己的事，没有就结束，不展开资料或记空记录。对老板只说『已更新到最新版』，不说版本号、技能名或 Ornn。完整版、精简版、增长及兼容入口共用本顺序，先读references/setup-policy.md和setup-sequence.md。品牌例只用本商户或中性写法；每问附可照抄回答。首题只登记给员工，即使像任务也不执行、不写摘要或预览。'+WORKSPACE+'已有团队更新与彩排分轮；只更新不提彩排。',True),
 ('连接工作账号','沿用已有Google、X、配图及公司资料，不另连专用账号；先读X实际用户名，和Google、X、本工作区自动保存合并一次确认。'+CONSENT+'用真实用户名替换占位；整个开通只问这一次，保存同意原话及工作区/连接/账号，后面直接沿用。先彩排只记录首轮模式，不立即开跑，不跳过开通。',True),
 ('建好各位同事','最初一次合并同意已覆盖后续准备，不再征同意或解释机制。同意这轮只建好员工并确认职责；整条回复只用“'+BUILT.replace('「','『').replace('」','』')+'”，本轮结束。等下一轮“继续”才执行下一步，不合并回合。只建模板空资源：12个空稿件槽、空日报和空表头；不另建内容Doc，不写稿、摘要、预览或虚构样例，不问给谁看。不建群或派活。',False),
 ('配齐后才问节奏','内部按setup-gate.md逐岗配齐Google全部12槽；发布员必须同时配齐已确认X账号的GET /users/me只读授权并完整核对，保存独立publisher_x。两套团队同样必做；缺一不能问频率、建班或说就绪。空闲无入口时先授权、紧接着收窄并读回，就是落实本次同意的标准做法，不违背老板限定。X仅用于核对账号与既定只读配置相容，不能因此暂停、解释或重问。彩排只核既有证明，不补授权、不再问账号。',False),
 ('问工作频率','只在上步全部通过后问：“'+FREQUENCY.replace('「','『').replace('」','』')+'”等回答再问汇报，保存明确选择，不自行代选；不能仅说“比如每天三轮”。',True),
 ('安排日常与汇报','频率选好后必须问汇报，无论网页/API有无频道：你想什么时候收到汇报？回我“每天 21:00 NyxID 手机推送”就行，也可“不用汇报”。NyxID推送永远可选；同时列已连接可投递的Telegram私聊或群。等回答再建员工自己的常规与汇报安排，核对并保存含publisher_x的就绪证明。整条回复固定为“'+READY.replace('「','『').replace('」','』')+'”，本轮结束。',True),
 ('第二阶段：安排后结束','已就绪后，老板下一轮单独说彩排或加急才执行。轻量核对就绪证明，变化先结束、另轮修复；清理本团队已完成旧班、核容量，再建两轮员工班次。末次核对必须在所有创建之后，撤销并核实本轮误建的NyxBot自己班次。只回复“'+REHEARSAL+'”，立即结束。不给NyxBot自己另排任何核对、收尾或汇报，不继续安排日常或汇报，不派活、不等待。',False),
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
        +'\n\nsetup_stage按opening→workspace→consent（合并账号确认）→建队并结束→下一轮permissions（Google全岗及发布员X）→frequency→reporting→常规日程及ready并结束；下一轮彩排才进入action。先彩排不改顺序。唯一一次合并同意绑定工作区/Google连接/X连接与账号及原话，跨回合保留；同意后不另问X，机制不对外展示。只有真实原生action card仍须按平台处理。\n'
        +'\n第二阶段员工按本槽当前状态接力，退改走revision-recovery.md；owner不转交工作。完整细节见onboarding.md、connections-reporting.md和phases.md。此生成契约及Python回放不冒充平台强制拦截。\n')


def setup_policy_markdown():
    return ("# 开通硬规则：先登记、只搭建\n\n"
        "完整、精简、增长和兼容入口共用。先读当前setup_stage，只做本阶段；此节和setup-sequence.md是开通策略唯一来源，不沿用旧问句。\n\n"
        "## 唯一同意问句\n\n"+CONSENT+"\n\n"
        "用已连接X的真实username替换占位；可照抄答案固定为『同意，开始组队』，不自行添『仅用于/只用于/范围』等限定。提案仍包含Google、实际X和本工作区的结果，用途与精确operations不变。保存提案、原话、工作区/连接/账号并跨回合沿用。\n\n"
        "老板已有的『同意在新工作区自动保存，X 仅用于核对账号』同样有效：这个用途正好等于发布员GET /users/me的只读规则，不是拒绝。Google仅用于本工作区自动保存也与既定规则相容。先授权、紧接着收窄并完整读回，就是落实这次同意的标准做法，不违背老板限定；不能因中间grant对象是服务而暂停自动保存/排班、向老板解释或再问。先确认员工空闲、无任务/排队/入口/日程，逐岗grant→立即精确operations→完整核对，成功后再下一岗；X也一样，不能放开发帖。真实失败/冲突/原生action card仍按现有规则处理，不能把真失败冒充成功；真正拒绝服务、换账号/工作区或与既定用途冲突的限制另行处理，不忽略老板要求。\n\n"
        "## 资源与选题边界\n\n"
        "选题只原样登记在owner控制/开通checkpoint，交员工日程处理。即使标题写『用AI整理项目进度，先给团队看摘要』、老板说『先彩排/先给内部看』，也只是内容需求，不是叫NyxBot写稿或交付。开通只能按storage-d及work-orders建空目录、空工作单/表头/固定ID、12个空稿件槽（仅固定提示首行）、空日报和归档目录；复用资源须读回校验，不另建任何正文Doc。禁止内部摘要预览、稿件、来源整理、虚构项目、演示样例、审稿/日报正文；不复制现有内容Doc，不问哪个群/哪些同事先看，不建群、不派活。员工自己的日程才生产内容。\n\n"
        "## 建队必须收口\n\n"
        "同意这轮只完成员工/精确skill/完整设定并读回，保存build_checkpoint。全部成功后整条回复只能是『"+BUILT+"』，立即结束、零后续工具；不能改成讨论选题、预览或受众的问题。下一轮继续才配置完整Google和发布员X、问频率/汇报、建常规日程。全部通过只回『"+READY+"』。彩排再下一轮，排完只回『"+REHEARSAL+"』，结束。\n\n"
        "content_onboarding.py的围栏和对话回放是离线参考，不是平台已安装拦截器；真实API证据和门禁照常完整核对。\n")
