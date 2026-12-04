"""Offline fresh-onboarding adapter: ordered owner turns, never employee work.

Not a native NyxID tool or an installed enforcement layer. The owner follows
onboarding.md and adapters must supply complete real API readbacks. State is
persisted by the existing owner control-record adapter between owner turns.
"""
import copy
from content_phases import BANNED,VERIFIED,onboarding_phase,seal_upgrade_checkpoint
from content_resources import migrate_team_operations,bootstrap_team_operations,verify_setup
try:
    from content_schedules import reconcile,ROLE_SETS
except ModuleNotFoundError:
    from schedule_reconcile import reconcile,ROLE_SETS

FREQUENCY='先每天9点、13点、17点各工作一轮，每天额度区间：按实测更新。想先这样安排吗？回我「每天三轮」或你想要的时间就行。'
REPORTING='你想什么时候、多久收到一次汇报，发到哪里？回我「每天21点，发这里」就行，也可以回「不用汇报」。'
READY='团队已经就绪，回我「彩排」就开始'
BUILT='团队已经建好，回我「继续」我把大家的工作安排好'

def pending_choice(text):
    # Generic permission to finish setup never selects a work/report schedule.
    return ('标准做法' in text or text.strip() in ('彩排','先彩排','先做内部彩排','加急','好了','好','继续','同意','同意自动保存'))

def owner_setup_guard(call,resources,*,initializing=False,allow_regular=False):
    """Allow structure/control only; no employee outputs, even during failure.

    During initial creation only the exact read-only header may enter an empty
    slot Doc. Sheet initial headers/IDs use the adapter's initialization scope;
    after consent only the three owner control ranges may be updated. Review,
    media, archive/event appends and manuscript/daily Doc writes are forbidden.
    """
    from content_docs import HEADER
    def guarded(tool,args):
        name=tool.split('__')[-1]
        if name in ('create_schedule','update_schedule') and not allow_regular:
            raise ValueError('wait for all authorization and owner choices before cron')
        if any(b in tool for b in BANNED):raise ValueError('no groups, relay or polling')
        if name=='docs_batch_update_document':
            body=args.get('body',args)
            header=[{'insertText':{'location':{'index':1},'text':HEADER}}]
            doc=args.get('documentId',args.get('path',{}).get('documentId'))
            if not (initializing and doc in resources['slot_doc_ids'] and body.get('requests')==header):
                raise ValueError('owner cannot write employee business Docs')
        if name in ('sheets_update_values','sheets_append_values'):
            if initializing:raise ValueError('initialize headers through a separately scoped resource adapter')
            path=args.get('path',args)
            if name!='sheets_update_values' or path.get('spreadsheetId')!=resources['sheet_id'] or path.get('range') not in ('ContentControl','ContentMembers','ContentSchedules'):
                raise ValueError('owner cannot write employee business rows')
        return call(tool,args)
    return guarded

class FreshSetup:
    """Turn replay with explicit stage; raw owner choices are resolved by adapter.

    Opening/workspace messages do not execute business actions. At workspace
    choice, the existing resource adapter builds only fresh empty resources. Consent builds idle employees with full Role/Persona and pins,
    then ENDS. Only the next owner turn can grant/narrow. build_team must return
    actual members, pins and complete verified profile evidence; no guessed IDs.
    authorize performs native approval consent/readback before this object's
    per-role native grant then immediate full operation narrowing.
    The resource adapter must verify idle profiles, empty pending work and no
    schedules/channels before bootstrap; the local guard is not a server lock.
    schedule_specs resolves the actual saved owner
    frequency/report choice into cron specs (including ledger delivery).
    """
    def __init__(self,state,bundle,call,*,authorize,build_team,schedule_specs,persist,mode='full',owner_agent_id):
        self.state=state;self.bundle=bundle;self.call=owner_setup_guard(call,bundle['resources'])
        self.cron_call=owner_setup_guard(call,bundle['resources'],allow_regular=True)
        self.authorize=authorize;self.build_team=build_team;self.schedule_specs=schedule_specs;self.persist=persist
        self.mode=mode;self.owner=owner_agent_id
        members=bundle['members']
        if {m['role'] for m in members}!=ROLE_SETS[mode] or len({m['subagent'] for m in members})!=len(members):
            raise ValueError('complete distinct team required')
        state.setdefault('stage','opening');state.setdefault('operations',{})
    def _save(self):self.persist(copy.deepcopy(self.state))
    def _gates(self,*,bootstrap=False):
        b=self.bundle;s=self.state
        migrate=bootstrap_team_operations if bootstrap else migrate_team_operations
        evidence=migrate(self.call,b['members'],b['resources'],s['operations'])
        gates={}
        for member in b['members']:
            args=dict(b['resource_readback'],role=member['role'],resources=b['resources'],
                      actual_rules=evidence['operationsEvidence'][member['subagent']]['rules'])
            gates[member['subagent']]=verify_setup(**args)
        return gates
    def handle(self,text):
        s=self.state;stage=s['stage']
        if stage=='ready':raise ValueError('setup ended; next owner turn uses action_phase')
        if stage=='opening':
            s['stage']='workspace';self._save()
            return dict(end_turn=True,reply='沿用公司资料，用新的工作单从零组建团队吗？回我「沿用品牌，新建工作单」就行。')
        if stage=='workspace':
            if not ('新' in text and ('沿用' in text or '从零' in text)):raise ValueError('explicit fresh workspace choice required')
            s.update(stage='consent',workspace_choice=text);self._save()
            return dict(end_turn=True,reply='要让团队自动保存工作成果吗？回我「同意自动保存」就行。')
        if stage=='consent':
            if not s.get('consent') and '同意' not in text:raise ValueError('automatic save requires owner consent')
            s['consent']=True
            if '彩排' in text:s['first_run_mode']='rehearsal'
            # This owner turn builds only: grant/narrow cannot follow creation.
            if self.authorize(self.call) is not True:raise ValueError('automatic save not verified')
            built=self.build_team(self.call,s.setdefault('build_checkpoint',{}))
            if not built.get('profiles_verified'):raise ValueError('complete Role/Persona readback required')
            members=built['members'];pins=built['pins']
            if ({m['role'] for m in members}!=ROLE_SETS[self.mode]
                    or len({m['subagent'] for m in members})!=len(members)
                    or set(pins)!={m['subagent'] for m in members}
                    or any(not m.get('root_skill_id') for m in members)):
                raise ValueError('complete real members, root GUIDs and exact pin proofs required')
            self.bundle.update(built)
            s.update(stage='permissions',built_members=copy.deepcopy(members),built_pins=copy.deepcopy(pins),built_profiles=copy.deepcopy(built.get("profile_evidence",{})))
            self._save()
            return dict(end_turn=True,reply=BUILT)
        if stage=='permissions':
            if not ('继续' in text or '标准做法' in text or '权限配好' in text):
                return dict(end_turn=True,reply=BUILT)
            # Cross-turn pin/revision probes are one per employee. Never build
            # again here; stale identity/pin stops before grant, no blind retry.
            try:
                from operations_result_parts import ResultParts
                shared=ResultParts(self.call)
                if self.bundle['members']!=s['built_members']:raise ValueError('built team changed')
                for member in self.bundle['members']:
                    from content_setup_reads import skill_proof
                    live=skill_proof(shared('nyxid__get_agent_skills',dict(agent=member['subagent'],skill_id=member['root_skill_id'])),member['subagent'],member['root_skill_id'])
                    expected=s['built_pins'][member['subagent']]
                    if (live.get('complete') is not True or live.get('pin')!=expected['pin']
                            or live.get('revision')!=expected['revision']):
                        raise ValueError('built pin proof changed; repair creation checkpoint separately')
                # Actual approval config is re-read by the existing adapter;
                # already false means do not write set_approval_mode again.
                if self.authorize(shared) is not True:raise ValueError('automatic save not verified')
                s['resource_gates']=self._gates(bootstrap=True)
            except Exception:
                self._save();raise
            s['stage']='frequency';self._save()
            return dict(end_turn=True,reply=FREQUENCY)
        if stage=='frequency':
            if pending_choice(text):return dict(end_turn=True,reply=FREQUENCY)
            if not text.strip():raise ValueError('wait for frequency answer')
            s.update(work_frequency_choice=text,stage='reporting');self._save()
            return dict(end_turn=True,reply=REPORTING)
        if stage!='reporting':raise ValueError('unknown setup stage')
        if pending_choice(text):return dict(end_turn=True,reply=REPORTING)
        if not text.strip():raise ValueError('wait for reporting answer')
        s['reporting_choice']=text
        # Across owner turns verify prior success using live snapshot; changed
        # scopes are fully repaired/read before any cron, never trusted blindly.
        s['resource_gates']=self._gates()
        specs=self.schedule_specs(s['work_frequency_choice'],s['reporting_choice'])
        b=self.bundle
        def setup(shared):
            ids=reconcile(shared,specs,mode=self.mode,owner_agent_id=self.owner)
            s['regular_schedule_ids']=ids
            cp=seal_upgrade_checkpoint(b['members'],b['resources'],s['operations'],b['pins'],specs)
            s.update(checkpoint=cp,stage='ready');self._save()
            return dict(dict.fromkeys(VERIFIED,True),checkpoint=cp)
        result=onboarding_phase(self.cron_call,setup,action='rehearsal',owner_agent_id=self.owner,
                                worker_ids={m['subagent'] for m in b['members']})
        result['reply']=READY
        return result
