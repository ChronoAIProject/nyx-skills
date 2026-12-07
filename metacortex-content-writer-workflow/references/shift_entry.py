"""One bounded status read before loading references or Docs; offline adapter."""
from content_state import ROUTES, current_revision, _epoch
from content_gate import role_gate_markdown, gate_failure
from content_resources import GATE_RANGE, ranges_for, ARCHIVE_RANGE
def run_shift(call,entry,load_references,process,*,now):
    response=call('sheets_get_values',{'spreadsheetId':entry['spreadsheetId'],'range':GATE_RANGE})
    if not isinstance(response,dict) or response.get('truncated') or response.get('ref'):return {'processed':False,'reason':'incomplete-status'}
    rows=response.get('values',[])
    if not isinstance(rows,list) or len(rows)>12:return {'processed':False,'reason':'invalid-slots'}
    found=[];blocked=[]
    for offset,raw in enumerate(rows):
        if not isinstance(raw,list) or len(raw)>11:continue
        cells=raw+['']*(11-len(raw));slot,doc,work,revision,state,version,role,actor,token,lease,attempts=cells
        # Decide whose turn it is BEFORE applying identity/lease filters. G/H
        # survive release; they describe the previous worker, not the next one.
        own=ROUTES[entry['mode']].get(state,(None,None))[0]==entry['role']
        if state in ('running','blocked') and role==entry['role']:own=True
        if entry['role']=='ledger':own=state in ('done:published','done:rehearsal','done:skipped','blocked','unknown')
        if not work and state=='free':own=entry.get('intake_due') is True and entry['role'] in ('scout','planner','writer')
        if not own:continue
        # A different requested work/slot is genuinely out of this shift's scope.
        if entry.get('work_id') and work!=entry['work_id']:continue
        try:slot=int(slot);revision=int(revision or 0)
        except (TypeError,ValueError):
            blocked.append(gate_failure(call,entry,dict(work_id=work,state=state,state_version=version), 'invalid-slot-or-revision',now));continue
        if entry.get('slot') is not None and slot!=entry['slot']:continue
        candidate=dict(slot=slot,doc_id=doc,work_id=work,revision=revision,row=slot+1,state=state,state_version=version)
        reason=None
        if slot!=offset+1 or doc!=entry['slot_doc_ids'].get(slot) or (entry.get('doc_id') and doc!=entry['doc_id']):reason='slot-doc-mismatch'
        elif entry.get('work_id') and not current_revision({'revision':revision},entry):reason='revision-below-seed'
        else:
            until=_epoch(lease or 0)
            if until is None:reason='invalid-lease'
            elif token and until>now:reason='active-lease'
        if reason:blocked.append(gate_failure(call,entry,candidate,reason,now))
        else:found.append(candidate)
    if not found:return {'processed':False,'reason':'blocked' if blocked else 'not-my-turn','blocked':blocked}
    refs=load_references(entry['role'])
    context=dict(entry,candidates=found[:3])
    if entry.get('work_id'):
        context['initial_revision']=entry.get('initial_revision',entry.get('revision'))
        context['revision']=found[0]['revision']  # Detail checks use the current row, never the seed.
    try:
        result=process(context,refs)  # Recheck L:P and full identity/control/lease before writes.
    except (ValueError,KeyError,TypeError) as error:
        failure=gate_failure(call,context,found[0],'detail-gate',now,detail=str(error))
        return {'processed':False,'reason':'blocked','blocked':blocked+[failure]}
    if isinstance(result,dict) and result.get('processed') is False and not result.get('event_recorded'):
        blocked.append(gate_failure(call,context,found[0],'detail-gate',now,detail=str(result.get('reason','missing-detail-reason'))))
        return dict(result,reason='blocked',blocked=blocked)
    return result
