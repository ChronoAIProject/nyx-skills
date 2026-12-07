"""Offline owner phase boundary; adapters use existing native tools, no network.

Intent flags come from the owner's request. A combined request can NEVER run
both functions in the same turn: upgrade_phase returns end_turn=True.
"""
import copy,hashlib,json
from content_setup_contract import REHEARSAL,rehearsal_reply
from content_resources import verify_team_checkpoint
try:
    from content_schedules import start_request
except ModuleNotFoundError:
    from schedule_reconcile import start_request  # Packaged reference filename.
from operations_result_parts import ResultParts

ACTIONS=('rehearsal','urgent')
BANNED=('message_subagent','wait_for_subagents','list_notifications','run_schedule_now',
        'create_group','post_to_group','update_group','add_group_members','post_to_chat')
VERIFIED=('profile_writes','skills','operations','resources','regular_schedules','checkpoint_saved')

def _digest(value):
    # Python structural fingerprint for setup evidence, never manuscript hashes.
    return hashlib.sha256(json.dumps(value,sort_keys=True,ensure_ascii=False).encode()).hexdigest()


URGENT_REPLY='加急已经安排好，团队会接着做，结果会写进日报'

def owner_action(text):
    """Business intent, including indirect owner requests; never a relay task."""
    import re
    if not isinstance(text,str):raise ValueError('owner text required')
    # Requests to revise/resume now are urgent, even when the next step simulates
    # publishing. run_mode is taken from the existing row, not from urgency.
    # Asking for current results is a read, even if it contains "现在".
    command=re.search(r'(让.{0,16}(?:改|审|写|接手)|重新接手|继续走|改完继续|接着做)',text)
    if re.search(r'(不要|不用|取消)加急',text):return None
    if (not command and re.search(r'(进度|结果|日报|做到哪|怎么样|好了没|完成了吗)',text)):
        return None
    if ('加急' in text or command or
            (re.search(r'(现在|马上|立刻|不等|尽快|赶快|催)',text)
             and re.search(r'(改稿|修订|重审|接手|推进|处理|改好)',text))):
        return 'urgent'
    if '彩排' in text:return 'rehearsal'
    return None


def urgent_request(text,row,*,run_id):
    if owner_action(text)!='urgent':raise ValueError('no urgent owner intent')
    if not row.get('work_id') or row.get('run_mode') not in ('rehearsal','production'):raise ValueError('verify existing work and mode')
    # Preserve slot, current edit round and simulation/production choice. A new
    # batch supersedes the old dedicated window without reverting current state.
    return dict(row,urgent=True,dispatch_action='urgent',run_id=run_id)


def phase_for(*,upgrade,action=None,owner_text=None):
    if action is None and owner_text is not None:action=owner_action(owner_text)
    if action is not None and action not in ACTIONS:raise ValueError('unknown business action')
    if upgrade:return 'upgrade'
    if action:return 'action'
    raise ValueError('no requested phase')


def upgrade_phase(call,upgrade,*,action=None,regular_ids=(),owner_agent_id=None,worker_ids=(),onboarding=False):
    """upgrade is the existing native setup adapter, not a delegated employee.

    It must return complete checked evidence for all five gates; this boundary
    independently forbids any at creation/delegation even for combined intent.
    """
    phase_for(upgrade=True,action=action)
    closed=False
    def guarded(tool,args):
        if closed:raise ValueError('phase ended; no further tools')
        if tool in ('nyxid__create_schedule','nyxid__update_schedule'):
            pause_only=tool=='nyxid__update_schedule' and args.get('id') in regular_ids and set(args)<={'id','paused'}
            actor=args.get('agent')
            if not pause_only and (not actor or actor in ('nyxbot',owner_agent_id) or (worker_ids and actor not in worker_ids)):
                raise ValueError('schedule executor must be an explicit team employee')
        if any(t in tool for t in BANNED):raise ValueError('no orchestration or polling')
        if tool in ('nyxid__create_schedule','nyxid__update_schedule'):
            pause_only=(tool=='nyxid__update_schedule' and args.get('id') in regular_ids
                        and set(args)<= {'id','paused'} and type(args.get('paused')) is bool)
            if args.get('schedule',{}).get('kind')!='cron' and not pause_only:
                raise ValueError('upgrade turn cannot create or update one-shot shifts')
        return call(tool,args)
    proof=upgrade(ResultParts(guarded))
    if any(proof.get(k) is not True for k in VERIFIED):raise ValueError('incomplete upgrade; no success reply')
    cp=proof.get('checkpoint')
    if not isinstance(cp,dict) or cp.get('passed') is not True or cp.get('phase')!=1 or not all(cp.get(k) for k in ('binding','operations','pins')):
        raise ValueError('persisted complete upgrade checkpoint required')
    from content_profiles import verify_profile_writes
    verify_profile_writes([{'subagent':agent} for agent in cp['pins']],cp.get('profile_writes'))
    if cp.get('profile_pin_binding')!=_digest([cp['profile_writes'],cp['pins']]):
        raise ValueError('profile checkpoint pin binding required')
    closed=True
    if onboarding:
        from content_setup_contract import READY
        reply=READY
    else:
        reply='已经升级好了'
        if action:reply+='，回我「'+('彩排' if action=='rehearsal' else '加急')+'」就开始'
    return dict(phase='upgrade',end_turn=True,reply=reply,checkpoint=proof.get('checkpoint'))


def onboarding_phase(call,setup,*,action=None,owner_agent_id,worker_ids):
    """Fresh template setup uses the same complete gates and no-owner fence.

    Return after setup; the first rehearsal is a new owner turn using the sealed
    checkpoint. No temporary self-check/report schedule is created during setup.
    """
    result=upgrade_phase(call,setup,action=action,owner_agent_id=owner_agent_id,
                         worker_ids=worker_ids,onboarding=True)
    result['phase']='onboarding'
    return result


def seal_upgrade_checkpoint(members,resources,operations,pins,specs,*,publisher_x,profile_writes):
    """Only call AFTER the five complete Stage-1 gates and persisted readback.

    pins is an adapter's exact per-agent {pin,revision} evidence from complete
    get_agent_skills responses. Not a new native API response shape.
    """
    from content_profiles import verify_profile_writes
    verify_profile_writes(members,profile_writes)
    from content_connections import confirmed_account
    confirmed_account(publisher_x.get('account'))
    if publisher_x.get('passed') is not True or publisher_x.get('actor')!=next(m['subagent'] for m in members if m['role']=='publisher'):
        raise ValueError('complete publisher X proof required')
    keys={m['subagent'] for m in members}
    if {m['role']:m['subagent'] for m in members}!={s['role']:s['agent'] for s in specs}:
        raise ValueError('team members and schedule actors differ')
    if set(pins)!=keys or any(not p.get('pin') or type(p.get('revision')) is not int for p in pins.values()):
        raise ValueError('complete exact pin evidence required')
    return dict(passed=True,phase=1,binding=_digest([members,resources,specs]),
                operations=copy.deepcopy(operations),pins=copy.deepcopy(pins),publisher_x=copy.deepcopy(publisher_x),
                profile_writes=copy.deepcopy(profile_writes),profile_pin_binding=_digest([profile_writes,pins]))


def action_phase(call,read_pin,members,resources,specs,checkpoint,latest_pins,request,**options):
    """Light probes only; stale/missing proofs return BEFORE cleanup or writes.

    read_pin is an adapter for the bounded, complete get_agent_skills(skill_id)
    view. It returns {complete,pin,revision}; it must assemble real result parts.
    latest_pins are independently resolved latest exact pins, not checkpoint echo.
    No fallback upgrade, regular repair, scope write, relay or waiting exists here.
    """
    if (checkpoint.get('passed') is not True or checkpoint.get('phase')!=1
            or checkpoint.get('binding')!=_digest([members,resources,specs])):
        raise ValueError('需要先更新好团队，再安排这次工作')
    from content_profiles import verify_profile_writes
    verify_profile_writes(members,checkpoint.get('profile_writes'))
    if checkpoint.get('profile_pin_binding')!=_digest([checkpoint['profile_writes'],checkpoint['pins']]):
        raise ValueError('profile checkpoint binding changed; update team first')
    if latest_pins!={k:v['pin'] for k,v in checkpoint['pins'].items()}:
        raise ValueError('需要先更新好团队，再安排这次工作')
    closed=False;workers={m['subagent'] for m in members};owner=options.get('owner_agent_id')
    def guarded(tool,args):
        if closed:raise ValueError('phase ended; no further tools')
        if tool in ('nyxid__create_schedule','nyxid__update_schedule') and (args.get('agent') not in workers or args.get('agent') in ('nyxbot',owner)):
            raise ValueError('schedule executor must be an explicit team employee')
        if tool.split('__')[-1]=='docs_batch_update_document':raise ValueError('owner cannot write employee business Docs')
        if any(t in tool for t in BANNED) or tool in ('nyxid__set_agent_operations','nyxid__set_agent_skills','nyxid__update_subagent'):
            raise ValueError('action turn cannot upgrade, orchestrate or poll')
        if tool in ('nyxid__create_schedule','nyxid__update_schedule') and args.get('schedule',{}).get('kind')!='at':
            raise ValueError('action turn cannot repair regular schedules')
        return call(tool,args)
    owner_text=options.pop('owner_text',None)
    if owner_text is not None and owner_action(owner_text)=='urgent':
        request=urgent_request(owner_text,request,run_id=request['run_id'])
    shared=ResultParts(guarded)
    for m in members:
        saved=checkpoint['pins'][m['subagent']];live=read_pin(shared,m,saved['pin'])
        if live.get('complete') is not True or {k:live.get(k) for k in ('pin','revision')}!=saved:
            raise ValueError('需要先更新好团队，再安排这次工作')
    verify_team_checkpoint(shared,members,resources,checkpoint['operations'])
    from content_connections import verify_publisher_x
    x=checkpoint.get('publisher_x',{})
    verify_publisher_x(shared,next(m for m in members if m['role']=='publisher'),x.get('account'),x)
    from content_control import read_x_account,bind_account
    account=read_x_account(shared,resources,x['account'])
    request=bind_account(dict(verified_account=account),request)
    result=start_request(shared,specs,request,require_existing_regular=True,**options)
    closed=True  # The final schedule fence completed; no further tool is permitted.
    return dict(result,phase='action',end_turn=True,reply=URGENT_REPLY if request.get('urgent') or request.get('dispatch_action')=='urgent' else rehearsal_reply() if request['run_mode']=='rehearsal' else URGENT_REPLY)
