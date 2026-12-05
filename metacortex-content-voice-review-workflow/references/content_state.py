"""Testable optimistic Sheets state protocol; this is NOT an atomic CAS server.

Production isolates regular scans from row-scoped at shifts, with bounded leases,
read-before-write and readback. A competing extra publisher is unsupported.
"""
ROUTES={
 'full':{'requested':('scout','signal'),'signal':('planner','brief'),'brief':('writer','drafted'),'revise':('writer','drafted'),'drafted':('studio','checked'),
         'checked':('fact-review','fact-checked'),'fact-checked':('voice-review','reviewed'),'reviewed':('publisher','ready-auto'),'ready-auto':('publisher',None),'awaiting-approval':('publisher','ready-auto')},
 'lite':{'brief':('writer','drafted'),'revise':('writer','drafted'),'drafted':('studio','checked'),'checked':('reviewer','reviewed'),'reviewed':('publisher','ready-auto'),'ready-auto':('publisher',None),'awaiting-approval':('publisher','ready-auto')}}
FIELDS=('slot','doc_id','work_id','revision','state','state_version','claim_token','lease_until','run_id','run_mode','dispatch_mode','shift_batch_id','shift_end_at','last_event_id')
def _key(row):return tuple(row.get(k) for k in FIELDS)
def execution_allowed(row):
    """Pause gates production only; rehearsal never changes that control.

    run_mode must come from the verified work/run binding, not a caller flag.
    Withdrawal still stops both modes. Missing mode is conservatively production.
    """
    return not row.get('withdrawn') and (row.get('run_mode')=='rehearsal' or not (row.get('paused') or row.get('mode')=='paused'))

def _epoch(value):
    from datetime import datetime
    from math import isfinite
    if isinstance(value,bool) or value is None:return None
    try:
        stamp=float(value)
    except (ValueError,TypeError):
        try:
            at=datetime.fromisoformat(value.replace('Z','+00:00'))
            if at.tzinfo is None:return None
            stamp=at.timestamp()
        except (ValueError,TypeError,AttributeError):return None
    return stamp if isfinite(stamp) else None

def current_revision(row,shift):
    """A shift's initial revision is a lower bound, never an equality filter.

    Same work/run/batch is still mandatory in scoped. Current revision and
    state_version are captured by claim and compared again before every effect.
    Legacy shift instructions may still call this seed `revision`.
    """
    seed=shift.get('initial_revision',shift.get('revision'))
    current=row.get('revision')
    return (type(seed) is int and type(current) is int and 1<=seed<=current)

def scoped(row,role,shift,*,now=0):
    if not execution_allowed(row):return False
    end=_epoch(row.get('shift_end_at'))
    if row.get('dispatch_mode')=='at-shifts' and 'shift_end_at' in row and end is None:return False
    if shift is None:
        # After both dedicated rounds expire, regular workers take over without
        # writing owner-only schedule metadata. Missing/uncertain window is closed.
        return row.get('dispatch_mode')!='at-shifts' or (end is not None and now>=end)
    required=('work_id','run_id','run_mode','shift_batch_id')
    return (row.get('dispatch_mode')=='at-shifts' and bool(shift.get('shift_id'))
            and shift.get('role')==role and current_revision(row,shift)
            and all(k in row and row[k]==shift.get(k) for k in required)
            and all(k not in shift or row.get(k)==shift[k] for k in ('slot','doc_id','spreadsheetId','team_id'))
            and ('shift_end_at' not in shift or end==_epoch(shift['shift_end_at']))
            and (end is None or now<end))

def claim(read,write,work_id,role,actor,members,token,now,lease=600,mode='full',shift=None):
    if members.get(role)!=actor or not token or lease<=0:raise ValueError('unregistered worker or invalid lease')
    first=read(work_id)
    if not first or not scoped(first,role,shift,now=now) or first.get('state') in ('blocked','unknown') or first.get('state','').startswith('done:'):return None
    if first.get('state')=='running':
        if first.get('lease_until',0)>now:return None
        if first.get('publish_intent'):return None  # reconcile unknown before any write
        original=first.get('resume_state')
    else:original=first['state']
    if original=='awaiting-approval' and not first.get('owner_approval'):return None
    if ROUTES[mode].get(original,(None,None))[0]!=role:return None
    if first.get('not_before',0)>now:return None
    latest=read(work_id)
    if _key(latest)!=_key(first) or not scoped(latest,role,shift,now=now):return None
    desired=dict(first,state='running',resume_state=original,claim_role=role,claim_actor=actor,claim_token=token,lease_until=now+lease,state_version=first['state_version']+1)
    write(work_id,desired)
    check=read(work_id)
    return check if scoped(check,role,shift,now=now) and _key(check)==_key(desired) and check.get('claim_actor')==actor else None

def owns(current,held):return execution_allowed(current) and current.get('state')=='running' and _key(current)==_key(held) and current.get('claim_actor')==held.get('claim_actor')
def complete(read,write,held,event,*,now,mode='full',rehearsal=False):
    current=read(held['work_id'])
    if not owns(current,held) or (current.get('lease_until') or 0)<=now:return False
    if event.get('work_id')!=held['work_id'] or event.get('revision')!=held['revision'] or event.get('actor_id')!=held['claim_actor'] or not event.get('readback'):return False
    next_state=ROUTES[mode][held['resume_state']][1]
    if next_state is None:
        if current.get('run_mode') and rehearsal!=(current['run_mode']=='rehearsal'):return False
        next_state='done:rehearsal' if rehearsal else 'done:published'
    if next_state=='done:published' and not event.get('actual_post_id'):return False
    result=dict(current,state=next_state,state_version=current['state_version']+1,claim_token=None,lease_until=None,last_event_id=event['event_id'])
    write(held['work_id'],result)
    return _key(read(held['work_id']))==_key(result)
def fail(read,write,held,reason,*,kind='transient',limit=2,event=None):
    current=read(held['work_id'])
    if not owns(current,held):return False
    if event is not None and (not event.get('event_id') or event.get('readback') is not True
            or event.get('actor_id')!=held.get('claim_actor')
            or any(event.get(k)!=held.get(k) for k in ('work_id','revision','run_id','run_mode'))):return False
    attempts=current.get('attempts',0)+1
    target='unknown' if kind=='publish-ambiguous' else 'done:skipped' if kind=='quality' and attempts>limit else 'blocked' if kind=='blocked' or attempts>limit else 'revise' if kind=='quality' else held['resume_state']
    result=dict(current,state=target,state_version=current['state_version']+1,claim_token=None,lease_until=None,attempts=attempts,failure_reason=reason,failure_kind=kind)
    # One rejection opens one new edit round. Writer consumes that round; it
    # must not increment it again or reuse old media/review/approval bindings.
    if target=='revise':result['revision']=current['revision']+1
    if event is not None:result['last_event_id']=event['event_id']
    write(held['work_id'],result)
    return _key(read(held['work_id']))==_key(result)
def eligible_rows(rows,role,*,mode='full',limit=3,now=0,shift=None):
    def eligible(row):
        if not scoped(row,role,shift,now=now):return False
        state=row.get('state')
        if state=='running':
            if (row.get('lease_until') or 0)>now or row.get('publish_intent'):return False
            state=row.get('resume_state')
        if state=='awaiting-approval' and not row.get('owner_approval'):return False
        return ROUTES[mode].get(state,(None,None))[0]==role and row.get('not_before',0)<=now
    return sorted([r for r in rows if eligible(r)],key=lambda r:(not r.get('urgent',False),r.get('planned_at',0),r['work_id']))[:limit]


def retry_blocked(read,write,work_id,role,actor,members,event,*,now,mode='full',shift=None):
    """Resume a proven repairable failure, never infer recovery from `blocked`.

    event is the original read-back failed conclusion, joined by last_event_id.
    Its bounded reason code routes quality back to writer or a temporary fault
    back to the same worker. Content/permission/publication gates still apply.
    """
    row=read(work_id)
    if not row or row.get('state')!='blocked' or not scoped(row,role,shift,now=now):return False
    if (members.get(role)!=actor or row.get('claim_role')!=role or row.get('claim_actor')!=actor
            or row.get('publish_intent') or (row.get('lease_until') or 0)>now
            or row.get('not_before',0)>now or row.get('attempts',0)>2):return False
    if (event.get('stage')!='failed' or event.get('readback') is not True
            or event.get('event_id')!=row.get('last_event_id')
            or event.get('role')!=role or event.get('actor_id')!=actor
            or any(event.get(k)!=row.get(k) for k in ('work_id','revision','run_id','run_mode'))):return False
    reason=event.get('payload',{})
    if not isinstance(reason,dict):return False
    code=reason.get('retry_code')
    if code in ('quality','source-correction') and role in ('writer','studio','fact-review','voice-review','reviewer','publisher'):
        target='revise';revision=row['revision']+1
    elif code in ('temporary-read','temporary-write','upstream-delay'):
        target=reason.get('resume_state');revision=row['revision']
        if ROUTES[mode].get(target,(None,None))[0]!=role:return False
    else:return False
    latest=read(work_id)
    if _key(latest)!=_key(row) or latest.get('claim_actor')!=actor or not scoped(latest,role,shift,now=now):return False
    desired=dict(row,state=target,revision=revision,state_version=row['state_version']+1,claim_token=None,lease_until=None)
    write(work_id,desired)
    return _key(read(work_id))==_key(desired)
