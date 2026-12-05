"""One bounded status read before loading references or Docs; offline adapter."""
from content_state import ROUTES, current_revision, _epoch
from content_resources import GATE_RANGE, ranges_for, ARCHIVE_RANGE
def run_shift(call,entry,load_references,process,*,now):
    response=call('sheets_get_values',{'spreadsheetId':entry['spreadsheetId'],'range':GATE_RANGE})
    if not isinstance(response,dict) or response.get('truncated') or response.get('ref'):return {'processed':False,'reason':'incomplete-status'}
    rows=response.get('values',[])
    if not isinstance(rows,list) or len(rows)>12:return {'processed':False,'reason':'invalid-slots'}
    found=[]
    for offset,raw in enumerate(rows):
        if not isinstance(raw,list) or len(raw)>11:continue
        cells=raw+['']*(11-len(raw));slot,doc,work,revision,state,version,role,actor,token,lease,attempts=cells
        try:slot=int(slot);revision=int(revision or 0)
        except (TypeError,ValueError):continue
        if slot!=offset+1 or doc!=entry['slot_doc_ids'].get(slot):continue
        if entry.get('work_id') and (work!=entry['work_id'] or not current_revision({'revision':revision},entry)):continue
        if entry.get('slot') is not None and slot!=entry['slot']:continue
        if entry.get('doc_id') is not None and doc!=entry['doc_id']:continue
        until=_epoch(lease or 0)
        if until is None or (token and until>now):continue
        own=ROUTES[entry['mode']].get(state,(None,None))[0]==entry['role']
        if state in ('running','blocked') and role==entry['role']:own=True  # Detail phase must reconcile expired ownership/intent.
        if entry['role']=='ledger':own=state in ('done:published','done:rehearsal','done:skipped','blocked','unknown')
        if not work and state=='free':own=entry.get('intake_due') is True and entry['role'] in ('scout','planner','writer')
        if own:found.append({'slot':slot,'doc_id':doc,'work_id':work,'revision':revision,'row':slot+1,'state':state,'state_version':version})
    if not found:return {'processed':False,'reason':'not-my-turn'}
    refs=load_references(entry['role'])
    context=dict(entry,candidates=found[:3])
    if entry.get('work_id'):
        context['initial_revision']=entry.get('initial_revision',entry.get('revision'))
        context['revision']=found[0]['revision']  # Detail checks use the current row, never the seed.
    return process(context,refs)  # Recheck L:P and full identity/control/lease before writes.
