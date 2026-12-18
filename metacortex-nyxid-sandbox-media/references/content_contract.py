"""Offline reference checks for Sheets workers; no service or scheduling calls.

Draft identity uses exact native Drive modifiedTime; prose exists only in fixed Docs.
Only media programs and release tools compute cryptographic hashes.
"""
import json
from content_state import execution_allowed
REHEARSAL_SHA='21f2c19ee24680602803deed5ef2aea8e2e6d5c8bc5d50a87b16189175b66c18'
FULL=('scout','planner','writer','fact-review','voice-review','studio','publisher','ledger')
LITE=('writer','reviewer','studio','publisher')
STAGES={'scout':{'signal'},'planner':{'brief'},'writer':{'draft'},'studio':{'image-request','image'},
 'fact-review':{'review-fact'},'voice-review':{'review-voice'},'reviewer':{'review-fact','review-voice'},
 'publisher':{'publish-intent','published','unknown','failed','rehearsal-passed'},'ledger':{'report'}}
# A failed worksheet write is a conclusion, never a positive stage product.
# Reuse publisher's existing failed stage for every role's bounded error evidence.
for stages in STAGES.values():stages.add('failed')
def digest(value):
    """Canonical comparison only; never a required model-computed SHA."""
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False)
from content_docs import draft_ref,read_draft,content,reference_identity,same_draft
def content_reference(item):
    return draft_ref(item)
def input_binding(item):
    fields=('work_id','revision','account','planned_at','publish_window_end','policy_revision','run_mode','run_id','image_event_id','image_sha')
    if any(k not in item or item[k] is None for k in fields):raise ValueError('incomplete release conditions')
    return dict({k:item[k] for k in fields},draft_ref=reference_identity(draft_ref(item)))
def input_fingerprint(item):
    # Small metadata binding, never a hash or saved body.
    return input_binding(item)
def validate_members(mode,members):
    expected=FULL if mode=='full' else LITE if mode=='lite' else ()
    if not expected or set(members)!=set(expected) or len(set(members.values()))!=len(expected) or not all(members.values()):raise ValueError('team needs distinct single-purpose employees')
    return expected
def project(events,members):
    rows={}
    for e in events:
        required=('event_id','work_id','revision','role','actor_id','stage','payload')
        if any(k not in e for k in required):raise ValueError('incomplete state artifact')
        if members.get(e['role'])!=e['actor_id'] or e['stage'] not in STAGES.get(e['role'],set()):raise ValueError('actor cannot write this stage')
        if e['stage'] in ('review-fact','review-voice','publish-intent','published','unknown','rehearsal-passed') and (not isinstance(e.get('input_binding'),dict) or not e.get('draft_ref')):raise ValueError('reviewed input reference required')
        forbidden={'text','body','sources','image_brief','text_snapshot','source_snapshot','input_snapshot','would_publish_text'}
        if forbidden.intersection(e) or forbidden.intersection(e['payload']):raise ValueError('event must not contain prose or snapshots')
        key=e['event_id']
        if key in rows and digest(rows[key])!=digest(e):raise ValueError('conflicting event: unknown')
        rows[key]=e
    return list(rows.values())
def _reviews_ready(item,events,members):
    try:binding=input_binding(item)
    except (KeyError,TypeError,ValueError):return False
    for stage,allowed in [('review-fact',('fact-review','reviewer')),('review-voice',('voice-review','reviewer'))]:
        matches=[e for e in events if e['work_id']==item['work_id'] and e['revision']==item['revision'] and e['stage']==stage and e['role'] in allowed
                 and e.get('run_mode')==item['run_mode'] and e.get('run_id')==item['run_id'] and e.get('input_binding')==binding and same_draft(e.get('draft_ref'),draft_ref(item)) and e.get('phase','final')=='final']
        if len(matches)!=1:return False
        e=matches[0]
        if e['actor_id'] in (members.get('writer'),members.get('studio')) or e['payload'].get('passed') is not True or e['payload'].get('hard_fail'):return False
        if stage=='review-voice' and e['payload'].get('score',0)<11:return False
    return True
def _base_ready(item,events,members,now,control,read_document):
    if not execution_allowed(item) or not execution_allowed(control):return False
    if control.get('mode') not in ('auto','ask-each','paused') or control.get('revision')!=item.get('policy_revision'):return False
    if len(set(members.values()))!=len(members) or not all(members.get(r) for r in ('writer','studio','publisher')):raise ValueError('content roles must have independent actors')
    if item.get('planned_at',float('inf'))>now or item.get('publish_window_end',0)<now or control.get('remaining_posts',0)<=0:return False
    account=control.get('verified_account')
    if isinstance(account,dict):
        try:
            from content_connections import confirmed_account
            confirmed_account(dict(account,confirmed=True));account='@'+account['username']
        except (TypeError,ValueError,KeyError):return False
    if account!=item.get('account'):return False
    try:
        if not callable(read_document) or not content(read_draft(item,read_document)):return False
    except (ValueError,KeyError,TypeError):return False
    rows=project(events,members)
    if any(e['work_id']==item['work_id'] and e['stage'] in ('publish-intent','published','unknown','rehearsal-passed') for e in rows):return False
    return _reviews_ready(item,rows,members)
def _owner_gate(item,control,owner_approval):
    return not (item.get('sensitive') or item.get('outside_price') or item.get('outside_commitment') or control['mode']=='ask-each') or owner_approval==input_fingerprint(item)
def can_publish(item,events,members,now,control,first_acceptance=None,owner_approval=None,read_document=None):
    if item.get('run_mode')!='production' or control.get('run_mode')!='production' or (item.get('image') or {}).get('rehearsal'):return False
    if not _base_ready(item,events,members,now,control,read_document):return False
    image=item.get('image') or {}
    if not image.get('sha256') or image.get('sha256')!=item['image_sha'] or not image.get('asset') or image.get('checked') is not True or image.get('ocr')!='ok':return False
    if image.get('runtime')!='nyxid-hosted-media-via-nyxid' or not image.get('diagnostic_id') or image.get('visual')!='ok':return False
    if image.get('account')!=item['account'] or not image.get('media_id') or image.get('expires_at',0)<=now+600:return False
    if not item.get('first_done') and first_acceptance!=input_fingerprint(item):return False
    return _owner_gate(item,control,owner_approval)
def can_rehearse(item,events,members,now,control,owner_approval=None,read_document=None):
    if item.get('run_mode')!='rehearsal' or control.get('run_mode')!='rehearsal' or not item.get('run_id') or control.get('run_id')!=item['run_id']:return False
    if not _base_ready(item,events,members,now,control,read_document):return False
    image=item.get('image') or {}
    if (image.get('rehearsal') is not True or image.get('runtime')!='rehearsal-placeholder' or image.get('run_id')!=item['run_id'] or image.get('account')!=item['account']
        or image.get('sha256')!=REHEARSAL_SHA or item.get('image_sha')!=REHEARSAL_SHA or image.get('asset')!='package:references/rehearsal-placeholder.png.b64'
        or image.get('media_id') is not None or image.get('expires_at') is not None or image.get('ocr')!='not-run-rehearsal' or image.get('visual')!='not-run-rehearsal'):return False
    return _owner_gate(item,control,owner_approval)
def rehearsal_result(item,events,members,now,control,owner_approval=None,read_document=None):
    if not can_rehearse(item,events,members,now,control,owner_approval,read_document):raise ValueError('rehearsal checks incomplete; do not report passed')
    return {'stage':'rehearsal-passed','state':'done:rehearsal','rehearsal':True,'run_mode':'rehearsal','run_id':item['run_id'],'status':'彩排：通过，未发出',
            'would_publish_ref':draft_ref(item),'image_sha':item['image_sha'],'input_binding':input_binding(item),'production_published':0,'media_upload':'not-run-rehearsal','x_post':'not-run-rehearsal'}
def report_window(events,members,after,until):
    rows=[e for e in project(events,members) if after<e.get('at',0)<=until]
    posts=[e for e in rows if e['stage']=='published' and e.get('run_mode')=='production' and e['payload'].get('url')]
    return {'rehearsal_passed':len([e for e in rows if e['stage']=='rehearsal-passed' and e.get('run_mode')=='rehearsal']),
            'published':len(posts),'urls':[e['payload']['url'] for e in posts],'unknown':len([e for e in rows if e['stage']=='unknown']),'after':after,'until':until}
def report_next(state,combination_member=False):
    if combination_member:return 'defer-to-combination'
    if state.get('reporting_choice') is None:return 'ask-report-choice'
    if state['reporting_choice']=='none':return 'keep-working-no-report'
    if not state.get('schedule_saved'):return 'create-report-schedule'
    if not (state.get('actual_trigger') and state.get('actual_delivery') and state.get('records_match')):return 'await-async-report-evidence'
    return 'report-ready'
