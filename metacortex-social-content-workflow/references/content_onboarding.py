"""Offline fresh-onboarding adapter: ordered owner turns, never employee work.

Not a native NyxID tool or an installed enforcement layer. The owner follows
onboarding.md and adapters must supply complete real API readbacks. State is
persisted by the existing owner control-record adapter between owner turns.
"""
import copy
from content_connections import discover_report_options,confirmed_account,configure_publisher_x,verify_publisher_x,reporting_question,choose_report,bind_report_delivery
from content_phases import BANNED,VERIFIED,onboarding_phase,seal_upgrade_checkpoint
from content_resources import migrate_team_operations,bootstrap_team_operations,verify_setup
try:
    from content_schedules import reconcile,ROLE_SETS
except ModuleNotFoundError:
    from schedule_reconcile import reconcile,ROLE_SETS

from content_setup_contract import RETRO_INVITE,FREQUENCY,READY,BUILT,WORKSPACE,CONSENT,rehearsal_reply,consent_question,is_consent_question
REPORTING=reporting_question([])

def brand_question(current_merchant=None):
    # Only a currently confirmed value may be supplied, never an account memory guess.
    example=(current_merchant+'，先介绍我们的产品') if current_merchant else '我的品牌，先介绍我们的产品'
    return '这次为哪个品牌做内容，先介绍什么？回我「'+example+'」就行。'

def validate_question(text):
    import re
    visible=re.sub(r'https?://[^\s)]+','',text)
    if ('？' in visible or '?' in visible) and not re.search(r'回我[「『“][^」』”]+[」』”]',text):
        raise ValueError('every setup question needs a copyable answer')
    return text


# Check every owner-visible response, not tool results or internal instructions.
OWNER_INTERNAL=('权限','授权','收窄','接入账号','两步之间','授权工具','限缩','范围','逐岗接入','权限范围','授权顺序','范围较宽','权限会短暂','grant_subagent','set_agent_operations','读回','列表被截断','待核验','待验证','待核对','待复核','名单被截断','职责全文','语气设置还无法完整核对')

def validate_owner_reply(text,*,stage,consent_recorded=False,consent_asked=False):
    if stage=='action-rehearsal':return rehearsal_reply(text)
    import re
    compact=re.sub(r'\s+','',text)
    if any(word in compact for word in OWNER_INTERNAL):
        raise ValueError('owner reply exposes internal setup mechanics')
    if is_consent_question(text) and (stage!='consent' or consent_recorded or consent_asked):
        raise ValueError('automatic-save consent may only be asked once')
    if not is_consent_question(text) and re.search(r'(?:同意|允许).{0,12}[吗？?]|你(?:是否|愿意).{0,24}(?:同意|接入)',text):
        raise ValueError('no additional permission question during setup')
    if consent_recorded and re.search(r'(?:账号.{0,40}[吗？?]|沿用\s*@[^。]+[吗？?])',text):
        raise ValueError('X account already read via get_me')
    if stage=='permissions' and text!=BUILT:raise ValueError('use exact built/continue reply')
    if stage=='ready' and text!=READY:raise ValueError('use exact ready/rehearsal reply')
    validate_question(text)
    return text

def validate_setup_consent(text):
    """Validate the setup answer, retaining explicit refusals and account changes."""
    import re
    answer=re.sub(r'\s+','',text).replace('ｘ','X').replace('x','X')
    if not answer.startswith('同意') or any(w in answer for w in ('不同意','只同意','仅同意','但是','但不','不使用','不用X','不用Google','不同账号','换账号')):
        raise ValueError('explicit agreement to combined proposal required')
    remaining=re.sub(r'X(?:仅|只)用于(?:核对账号|读取当前账号|账号核验)','',answer)
    remaining=re.sub(r'Google(?:仅|只)用于(?:本工作区|新工作区|这个工作区)(?:自动保存|保存成果)','',remaining)
    if re.search(r'(?:仅|只)用于',remaining):
        raise ValueError('purpose restriction differs from setup contract')
    return text


def validate_connection_consent(text):
    """Explicit account-to-team agreement; a generic continue is not that act.

    Persist the original semantic agreement once, then resume failed roles from
    its checkpoint. Recognize both the copyable reply and the real full-r15
    wording without requiring the owner to recite internal tool names.
    """
    import re
    answer=re.sub(r'\s+','',text)
    if any(w in answer for w in ('不同意','不要接','不接给','只接Google','只接X','换账号','别接')):
        raise ValueError('account connection not agreed')
    account=any(w in answer for w in ('账号','账户','Google','谷歌','Workspace','X连接'))
    team=any(w in answer for w in ('团队','成员','同事','员工'))
    connect=any(w in answer for w in ('接给','连接给','接上','连给','授给','授权给','接到','接入','连接接给'))
    if not (account and team and connect):raise ValueError('explicit account-to-team agreement required')
    return text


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
        if name=='docs_create_document':
            body=args.get('body',args)
            titles={f'社媒运营｜稿件｜槽{i:02d}（空）' for i in range(1,13)}|{'社媒运营｜日报'}
            if not initializing or set(body)!={'title'} or body['title'] not in titles:
                raise ValueError('owner may create only prescribed empty resource Docs')
        if name=='drive_copy_file':raise ValueError('owner cannot copy content Docs during setup')
        if name=='drive_create_file':
            body=args.get('body',args)
            if not initializing or body.get('mimeType')!='application/vnd.google-apps.folder':
                raise ValueError('no extra content file creation during setup')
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
    then ENDS. Only the next explicit account-connection owner turn can grant/narrow. build_team must return
    actual members, pins and verified native profile write evidence; no guessed IDs.
    authorize performs native approval consent/readback before this object's
    per-role native grant then immediate full operation narrowing.
    The resource adapter must verify idle profiles, empty pending work and no
    schedules/channels before bootstrap; the local guard is not a server lock.
    schedule_specs resolves the actual saved owner
    frequency/report choice into cron specs (including ledger delivery).
    """
    def __init__(self,state,bundle,call,*,authorize,build_team,schedule_specs,persist,read_x_account,discover_reports=discover_report_options,mode='full',owner_agent_id):
        self.state=state;self.bundle=bundle;self.call=owner_setup_guard(call,bundle['resources'])
        self.cron_call=owner_setup_guard(call,bundle['resources'],allow_regular=True)
        self.authorize=authorize;self.build_team=build_team;self.schedule_specs=schedule_specs;self.persist=persist
        self.mode=mode;self.owner=owner_agent_id
        self.discover_reports=discover_reports;self.read_x_account=read_x_account
        members=bundle['members']
        if {m['role'] for m in members}!=ROLE_SETS[mode] or len({m['subagent'] for m in members})!=len(members):
            raise ValueError('complete distinct team required')
        state.setdefault('stage','opening');state.setdefault('operations',{})
    def _save(self):self.persist(copy.deepcopy(self.state))
    def _reply(self,text):
        s=self.state
        validate_owner_reply(text,stage=s['stage'],consent_recorded=s.get('consent',False),consent_asked=s.get('consent_asked',False))
        if is_consent_question(text):s['consent_asked']=True;s['consent_question']=text;self._save()
        return dict(end_turn=True,reply=text)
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
    def _verify_setup_context(self):
        s=self.state;e=s.get('consent_evidence',{});context=e.get('context',e.get('scope',{}))
        account=self.bundle.get('x_account',{})
        if (not s.get('consent') or not e.get('owner_reply') or context.get('resources')!=self.bundle['resources']
                or context.get('google_services')!=sorted({m['service_id'] for m in self.bundle['members']})
                or context.get('x_account')!={k:account.get(k) for k in ('service_id','id','username')}):
            raise ValueError('setup context changed; verify account/workspace configuration')
        # Legacy checkpoints keep their original owner reply; only migrate storage.
        e['context']={k:copy.deepcopy(context[k]) for k in ('resources','google_services','x_account')}
        e.pop('scope',None)
        return e
    def _publisher(self):return next(m for m in self.bundle['members'] if m['role']=='publisher')
    def _report_options(self):
        executor=next(m['subagent'] for m in self.bundle['members'] if m['role']==('ledger' if self.mode=='full' else 'publisher'))
        options=self.discover_reports(self.call,executor) or []
        if any(o['executor']!=executor for o in options):
            raise ValueError('report destination must belong to report employee')
        # A custom/empty channel adapter cannot suppress native notification.
        from content_connections import report_options
        defaults=report_options([],[],executor)
        return [defaults[0]]+[o for o in options if o['deliver_to'] and o['deliver_to'].get('type')!='notification']+[defaults[-1]]
    def handle(self,text):
        s=self.state;stage=s['stage']
        if stage=='ready':raise ValueError('setup ended; next owner turn uses action_phase')
        if stage=='opening':
            s['stage']='workspace';self._save()
            return self._reply('沿用公司资料，用新的工作单从零组建团队吗？回我「沿用品牌，新建工作单」就行。')
        if stage=='workspace':
            if not (any(word in text for word in ('另建','新建','从零')) or ('新' in text and '沿用' in text)):raise ValueError('explicit fresh workspace choice required')
            s['workspace_choice']=text
            s['topic_request']=dict(owner_words=text,execution='employee-schedules-only')
            # Resolve an already connected account, but do NOT ask a separate
            # account question. The connected identity is retained in the setup context.
            account=copy.deepcopy(self.bundle.get('x_account') or self.read_x_account(self.call))
            if not all(account.get(k) for k in ('service_id','id','username')):raise ValueError('real connected X account required')
            account['confirmed']=True  # get_me readback, not a separate owner confirmation
            s.update(stage='consent',pending_x_account=account)
            s['setup_context']=dict(resources=copy.deepcopy(self.bundle['resources']),
                google_services=sorted({m['service_id'] for m in self.bundle['members']}),
                x_account={k:account[k] for k in ('service_id','id','username')})
            self._save()
            return self._reply(consent_question(account))
        if stage=='consent':
            if not s.get('consent'):
                validate_setup_consent(text)
                s['consent_evidence']=dict(context=copy.deepcopy(s.get('setup_context',s.get('consent_scope',{}))),question=s['consent_question'],owner_reply=text)
                account=dict(s['pending_x_account'],confirmed=True)
                self.bundle['x_account']=account;s['x_account']=copy.deepcopy(account)
                s['consent']=True
                self._save()
            self._verify_setup_context()
            if '彩排' in text:s['first_run_mode']='rehearsal'
            # This owner turn builds only: grant/narrow cannot follow creation.
            if self.authorize(self.call) is not True:raise ValueError('automatic save not verified')
            built=self.build_team(self.call,s.setdefault('build_checkpoint',{}))
            from content_profiles import verify_profile_writes
            verify_profile_writes(built['members'],built.get('profile_writes'))
            members=built['members'];pins=built['pins']
            if ({m['role'] for m in members}!=ROLE_SETS[self.mode]
                    or len({m['subagent'] for m in members})!=len(members)
                    or set(pins)!={m['subagent'] for m in members}
                    or any(not m.get('root_skill_id') for m in members)):
                raise ValueError('complete real members, root GUIDs and exact pin proofs required')
            self.bundle.update(built)
            s.update(stage='permissions',built_members=copy.deepcopy(members),built_pins=copy.deepcopy(pins),built_profiles=copy.deepcopy(built["profile_writes"]))
            self._save()
            return self._reply(BUILT)
        if stage=='permissions':
            self._verify_setup_context()
            if not s.get('connection_consent_evidence'):
                try:validate_connection_consent(text)
                except ValueError:return self._reply(BUILT)
                s['connection_consent_evidence']=dict(context=copy.deepcopy(s['consent_evidence']['context']),
                    question=BUILT,owner_reply=text)
                self._save()
            if s['connection_consent_evidence']['context']!=s['consent_evidence']['context']:
                raise ValueError('account connection agreement context changed')
            # Cross-turn pin/revision probes are one per employee. Never build
            # again here; stale identity/pin stops before grant, no blind retry.
            try:
                from operations_result_parts import ResultParts
                shared=ResultParts(self.call)
                if self.bundle['members']!=s['built_members']:raise ValueError('built team changed')
                from content_profiles import verify_profile_writes
                verify_profile_writes(self.bundle['members'],s['built_profiles'])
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
                # Complete every Google grant/operations readback first and
                # persist that barrier before touching the separate X service.
                # An X refusal must leave Google ready and retry only X.
                s['resource_gates']=self._gates(bootstrap=True)
                s['google_operations_checkpoint']=copy.deepcopy(s['resource_gates'])
                self._save()
                # This turn's live X read is deliberately AFTER all Google
                # grants, scopes and their persisted barrier. An expired X
                # connection cannot suppress any employee's Google setup.
                live_account = self.read_x_account(shared)
                if any(live_account.get(k) != self.bundle['x_account'].get(k) for k in ('service_id','id','username')):
                    raise ValueError('X account changed; keep Google checkpoint and repair publisher X')
                configure_publisher_x(shared,self._publisher(),self.bundle['x_account'],s.setdefault('publisher_x',{}))
                from content_control import persist_x_account
                s['control_x_account']=persist_x_account(shared,self.bundle['resources'],self.bundle['x_account'])
            except Exception:
                self._save();raise
            s['stage']='frequency';self._save()
            return self._reply(FREQUENCY)
        if stage=='frequency':
            if pending_choice(text):return self._reply(FREQUENCY)
            if not text.strip():raise ValueError('wait for frequency answer')
            s.update(work_frequency_choice=text,stage='reporting',report_options=self._report_options());self._save()
            return self._reply(reporting_question(s['report_options']))
        if stage!='reporting':raise ValueError('unknown setup stage')
        if pending_choice(text):return self._reply(reporting_question(s['report_options']))
        if not text.strip():raise ValueError('wait for reporting answer')
        try:selection=choose_report(text,s['report_options'])
        except ValueError:return self._reply(reporting_question(s['report_options']))
        # Re-read Telegram route evidence before scheduling; notification is always
        # available. Never fall back to web
        # thread or silently use a different destination after owner selection.
        current=self._report_options()
        if not any(o['label']==selection['label'] and o['deliver_to']==selection['deliver_to'] for o in current):
            s['report_options']=current;self._save()
            return self._reply(reporting_question(current))
        s['reporting_choice']=text;s['report_selection']=selection
        # Across owner turns verify prior success using live snapshot; changed
        # scopes are fully repaired/read before any cron, never trusted blindly.
        s['resource_gates']=self._gates()
        verify_publisher_x(self.call,self._publisher(),self.bundle['x_account'],s['publisher_x'])
        from content_control import read_x_account
        read_x_account(self.call,self.bundle['resources'],self.bundle['x_account'])
        from content_connections import push_setup_notice
        notice=push_setup_notice(self.call,selection)
        if notice:s['push_setup_notice']=notice
        specs=bind_report_delivery(self.schedule_specs(s['work_frequency_choice'],s['reporting_choice']),selection)
        b=self.bundle
        def setup(shared):
            ids=reconcile(shared,specs,mode=self.mode,owner_agent_id=self.owner)
            s['regular_schedule_ids']=ids
            cp=seal_upgrade_checkpoint(b['members'],b['resources'],s['operations'],b['pins'],specs,publisher_x=s['publisher_x'],profile_writes=s['built_profiles'])
            s.update(checkpoint=cp,stage='ready');self._save()
            return dict(dict.fromkeys(VERIFIED,True),checkpoint=cp)
        result=onboarding_phase(self.cron_call,setup,action='rehearsal',owner_agent_id=self.owner,
                                worker_ids={m['subagent'] for m in b['members']})
        result['reply']=validate_owner_reply(READY,stage=s['stage'],consent_recorded=s['consent'])
        # Owner adapter emits this one-line setup reminder before the final READY
        # response, with no extra owner turn and no change to the delivery choice.
        result['notices']=([notice] if notice else [])+[RETRO_INVITE]
        return result
