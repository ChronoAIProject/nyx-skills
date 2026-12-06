"""Named-field worksheet write helper; no network or invented platform tool.

plan_fields emits exact native PUT arguments from parsed tool results. write_fields
executes through the caller's existing Google tools and checks every column after
each PUT. This is optimistic read/write/read, not a server transaction or a CAS.
CLI: python3 content_write.py < request.json (pure planning, no credential access).
"""
from copy import deepcopy
from datetime import datetime
import json
from content_resources import (COLUMNS, COLUMN_INDEX, WORKER_PARTS, write_a1,
    slot_range, validate_resources, EVENTS_RANGE, DRAFT_REF_FIELDS, DRAFT_IDENTITY_FIELDS,
    DRAFT_REF_MAX_LENGTHS, validate_draft_reference, draft_reference_from_results)

ROLES=('scout','planner','writer','studio','fact-review','voice-review','reviewer','publisher','ledger')
# Complete role intent inventory, also emitted as recipes for tool-only runtimes.
INTENTS={r:{
 'claim':('claim_role','claim_actor','claim_token','lease_until','state','state_version'),
 'complete':('last_event_id','claim_token','lease_until','state','state_version'),
 'fail':('last_event_id','attempts','not_before','claim_token','lease_until','state','state_version')
} for r in ROLES}
for r in ROLES:
    if r=='ledger':continue
    INTENTS[r]['recover']=('revision','claim_token','lease_until','state','state_version')
for r in ('scout','planner','writer'):INTENTS[r]['identify']=('work_id','revision')
INTENTS['writer']['draft']=('draft_ref','last_event_id','state','state_version')
INTENTS['studio']['media']=('media_ref','last_event_id','state','state_version')
for r in ('fact-review','voice-review','reviewer','publisher'):
    INTENTS[r]['revise']=('revision','last_event_id','attempts','not_before','claim_token','lease_until','state','state_version')
INTENTS['publisher']['publish']=('last_event_id','state','state_version')
INTENTS['ledger']['clear']=tuple(c for c in COLUMNS if c not in ('slot','doc_id','input_binding'))
OPAQUE={'work_id','claim_actor','claim_token','draft_ref','media_ref','last_event_id'}
STATES={'free','requested','signal','brief','drafted','checked','fact-checked','reviewed',
        'running','revise','ready-auto','awaiting-approval','blocked','unknown',
        'done:rehearsal','done:published','done:skipped'}


def from_tool(source,*path):
    """A selector, never the opaque value itself; path indexes parsed tool JSON."""
    return {'source':source,'path':list(path)}


def resolve(binding,sources):
    if isinstance(binding,dict) and set(binding)=={'source','path'}:
        value=sources[binding['source']]
        for key in binding['path']:value=value[key]
        return deepcopy(value)
    if isinstance(binding,dict) and set(binding)=={'doc_result'}:
        doc=sources[binding['doc_result']]
        if doc.get('truncated') or doc.get('ref'):raise ValueError('incomplete original Doc result')
        return draft_reference_from_results(doc)
    if isinstance(binding,dict) and set(binding)=={'draft_sources'}:
        keys=binding['draft_sources']
        if not isinstance(keys,dict) or set(keys)!={'doc','drive'}:raise ValueError('raw Docs and Drive sources required')
        return draft_reference_from_results(sources[keys['doc']],sources[keys['drive']])
    raise ValueError('value must bind original parsed tool output')


def row_from_result(result):
    if not isinstance(result,dict) or result.get('ref') or result.get('truncated'):
        raise ValueError('complete row readback required')
    rows=result.get('values',[])
    if len(rows)!=1 or len(rows[0])>len(COLUMNS):raise ValueError('one fixed slot row required')
    row=rows[0]+['']*(len(COLUMNS)-len(rows[0]))
    if not all(isinstance(v,str) for v in row):raise ValueError('read using FORMATTED_VALUE string cells')
    return row


def encode_field(name,value,doc_id):
    if name in ('state_version','attempts') and value=='':raise ValueError(name+' cannot be cleared')
    if name=='draft_ref' and value!='':
        if isinstance(value,str):value=json.loads(value)
        value=validate_draft_reference(value,doc_id)
        return json.dumps(value,ensure_ascii=False,separators=(',',':'))
    if name in ('revision','state_version','attempts') and value!='':
        if isinstance(value,bool) or not str(value).isascii() or not str(value).isdigit():raise ValueError(name+' requires nonnegative integer')
        value=str(value)
    elif name in ('not_before','lease_until') and value!='':
        # Contract accepts epoch seconds or an explicit RFC3339 timestamp only.
        if isinstance(value,bool):raise ValueError(name+' requires time')
        value=str(value)
        if not value.isascii():raise ValueError(name+' requires time')
        if not value.isdigit():
            try:
                stamp=datetime.fromisoformat(value.replace('Z','+00:00'))
                if stamp.tzinfo is None:raise ValueError('timezone required')
            except ValueError:raise ValueError(name+' requires epoch or RFC3339, never a receipt ID')
    if not isinstance(value,str):raise ValueError(name+' requires string cell')
    if name=='state' and value not in STATES:raise ValueError('unrecognized state')
    if name=='claim_role' and value and value not in ROLES:raise ValueError('unrecognized claim role')
    from content_limits import LIMITS
    if len(value)>LIMITS['state_cell']['max_length']:raise ValueError('index too long; simplify, never chunk')
    return value


def plan_fields(resources,slot,role,intent,expected,changes,*,sources):
    """Build named-column pairs with unchanged neighbours, state/version LAST.

    Opaque nonempty fields only accept selectors into original tool JSON. Calls
    can neither accept a positional values array nor change owner-only A/B/N.
    """
    validate_resources(resources);slot_range(slot)
    if role not in INTENTS or intent not in INTENTS[role]:raise ValueError('unknown role write intent')
    if not isinstance(changes,dict) or not changes or not set(changes)<=set(INTENTS[role][intent]):raise ValueError('field outside role intent')
    if not all(isinstance(v,str) for v in expected) or len(expected)!=len(COLUMNS) or expected[COLUMN_INDEX['slot']]!=str(slot) or expected[COLUMN_INDEX['doc_id']]!=resources['slot_doc_ids'][slot-1]:raise ValueError('fixed slot identity mismatch')
    desired=list(expected)
    for name,binding in changes.items():
        if isinstance(binding,dict):value=resolve(binding,sources)
        elif name in OPAQUE and binding!='':raise ValueError(name+' must reuse an original tool value')
        else:value=binding
        desired[COLUMN_INDEX[name]]=encode_field(name,value,expected[COLUMN_INDEX['doc_id']])
        if name=='claim_role' and value and value!=role:raise ValueError('cannot claim as another role')
    if 'state_version' in changes and desired[COLUMN_INDEX['state_version']]!='':
        if not expected[COLUMN_INDEX['state_version']].isdigit() or int(desired[COLUMN_INDEX['state_version']])!=int(expected[COLUMN_INDEX['state_version']])+1:raise ValueError('state_version must increment once')
    if desired[COLUMN_INDEX['state']]!=expected[COLUMN_INDEX['state']] and 'state_version' not in changes:raise ValueError('state transition requires state_version')
    plans=[];working=list(expected)
    for part in ('identity','claim','lease','attempts','refs','outcome','state'):
        start,end=WORKER_PARTS[part]
        if working[start:end]==desired[start:end]:continue
        after=list(working);after[start:end]=desired[start:end]
        plans.append({'part':part,'columns':list(COLUMNS[start:end]),'before':working,
            'after':after,'a1':write_a1(slot,part),'args':{'spreadsheetId':resources['sheet_id'],'range':slot_range(slot,part),
            'valueInputOption':'RAW','majorDimension':'ROWS','values':[desired[start:end]]}})
        working=after
    if working!=desired:raise ValueError('unmapped worksheet field')
    return plans


def validate_write_request(resources,role,args,actual_rules=None):
    """Validate original flat tool args; no A1/path reconstruction or null cells.

    Empty strings release I/J and are distinct from a missing field or null.
    The state counter/attempt counter guard applies only to F/K, never I/J.
    """
    from content_docs import operation_inputs
    from content_resources import matches_input
    from operations_validator import guard_request
    from content_limits import validate_call
    if set(args)!={'spreadsheetId','range','valueInputOption','majorDimension','values'}:
        raise ValueError('exact worksheet PUT shape required')
    rules=actual_rules if actual_rules is not None else operation_inputs(role,resources)
    split=dict(path={k:args[k] for k in ('spreadsheetId','range')},
        query={'valueInputOption':args['valueInputOption']},
        body={k:args[k] for k in ('majorDimension','values')})
    if not matches_input(rules['sheets_update_values'],split):
        raise ValueError('worksheet PUT path/query/body differs from complete role rules')
    validate_call(role,'sheets_update_values',args);guard_request('sheets_update_values',args)
    return split


class WriteMismatch(ValueError):pass

def write_fields(call,resources,slot,role,intent,expected,changes,*,sources,held,read_current,record_error=None):
    """record_error appends a bounded factual event using existing event schema.

    It must append/read back ContentEvents, must not retry a row repair or advance
    state, and must retain an unconfirmed event outcome rather than invent success.
    """
    plans=plan_fields(resources,slot,role,intent,expected,changes,sources=sources)
    for plan in plans:
        before=read_current()
        if not held(slot) or before!=plan['before']:raise WriteMismatch('claim/row changed; stop before PUT')
        validate_write_request(resources,role,plan['args'])
        try:call('sheets_update_values',deepcopy(plan['args']))
        except Exception as exc:
            error={'kind':'worksheet-request-rejected','slot':slot,'role':role,'intent':intent,
                'range':plan['args']['range'],'differences':{'request':{'expected':plan['args'],
                'actual':str(exc)}}}
            if record_error is not None:record_error(error)
            else:record_write_error(call,resources,slot,role,expected,error)
            raise WriteMismatch('native worksheet request rejected; retain exact path and error') from exc
        actual=read_current()
        if not isinstance(actual,list):actual=[]
        differences={name:{'expected':plan['after'][i],'actual':actual[i] if i<len(actual) else None}
                     for i,name in enumerate(COLUMNS) if i>=len(actual) or actual[i]!=plan['after'][i]}
        if len(actual)!=len(COLUMNS):differences['row_width']={'expected':len(COLUMNS),'actual':len(actual)}
        if differences:
            # Actual error, including unexpected neighbour changes; no self repair,
            # no completion PUT, no incorrect claim that the Doc was revised.
            error={'kind':'worksheet-write-mismatch','slot':slot,'role':role,'intent':intent,
                   'range':plan['args']['range'],'differences':differences}
            if record_error is not None:record_error(error)
            else:
                evidence=list(expected)
                if 'claim_actor' in changes:evidence[COLUMN_INDEX['claim_actor']]=resolve(changes['claim_actor'],sources)
                record_write_error(call,resources,slot,role,evidence,error)
            raise WriteMismatch('worksheet readback mismatch; event evidence recorded')
    return deepcopy(plans[-1]['after'] if plans else expected)


def record_write_error(call,resources,slot,role,expected,error):
    """Use the common failed conclusion; no row mutation, guessed repair or new schema."""
    from content_limits import validate_call
    def read_events():
        result=call('sheets_get_values',{'spreadsheetId':resources['sheet_id'],'range':EVENTS_RANGE})
        if not isinstance(result,dict) or result.get('truncated') or result.get('ref') or not isinstance(result.get('values',[]),list):raise WriteMismatch('error event readback incomplete')
        return result.get('values',[])
    for column,diff in error['differences'].items():
        eid='/'.join((expected[COLUMN_INDEX['work_id']],expected[COLUMN_INDEX['revision']],role,'write-mismatch',expected[COLUMN_INDEX['state_version']],column))
        detail={'kind':error['kind'],'column':column,'range':error['range'],**diff}
        receipt=json.dumps(detail,ensure_ascii=False,separators=(',',':'))
        if len(receipt)>512:
            # Retain exact raw readbacks in the turn; reference those rather than
            # truncate opaque strings or overflow the bounded event contract.
            receipt=json.dumps({'kind':error['kind'],'column':column,'range':error['range'],
                'expected_source':'helper-plan.after.'+column,'actual_source':'failed-slot-readback.'+column,
                'expected_length':len(str(diff['expected'])),'actual_length':len(str(diff['actual']))},separators=(',',':'))
        event=[eid,expected[COLUMN_INDEX['work_id']],expected[COLUMN_INDEX['revision']],role,expected[COLUMN_INDEX['claim_actor']],'failed','','','','false','','',
               'worksheet write/readback mismatch: '+column,'','',expected[COLUMN_INDEX['claim_token']],expected[COLUMN_INDEX['state_version']],receipt]
        args={'spreadsheetId':resources['sheet_id'],'range':EVENTS_RANGE,'valueInputOption':'RAW',
              'insertDataOption':'INSERT_ROWS','majorDimension':'ROWS','values':[event]}
        validate_call(role,'sheets_append_values',args)
        existing=[r for r in read_events() if r and r[0]==eid]
        if existing and existing!=[event]:raise WriteMismatch('conflicting existing error event')
        if not existing:call('sheets_append_values',args)
        if [r for r in read_events() if r and r[0]==eid]!=[event]:raise WriteMismatch('error event append not verified')


def contract():
    """Generated fixed mappings are the only runtime write recipes."""
    return {'generatedFrom':'content_resources.COLUMNS + content_write.INTENTS; do not hand-edit',
        'columns':{c:{'index':i,'letter':chr(65+i)} for i,c in enumerate(COLUMNS)},
        'draftRef':{'column':'draft_ref','fields':list(DRAFT_REF_FIELDS),'identityFields':list(DRAFT_IDENTITY_FIELDS),
            'maxLengths':dict(DRAFT_REF_MAX_LENGTHS),'sourceSelector':{'draft_sources':{'doc':'<original Docs result key>','drive':'<original Drive result key>'}},
            'comparison':'exact raw modifiedTime; revisionId is provenance/local CAS only; no transcription'},
        'roleIntents':{r:{i:list(fields) for i,fields in intents.items()} for r,intents in INTENTS.items()},'opaqueFields':sorted(OPAQUE),
        'slots':{str(s):{p:{'range':slot_range(s,p),'a1':write_a1(s,p),'columns':list(COLUMNS[a:b])}
            for p,(a,b) in WORKER_PARTS.items()} for s in range(1,13)}}

if __name__=='__main__':
    import sys
    request=json.load(sys.stdin)
    request['expected']=row_from_result(request.pop('read_result'))
    print(json.dumps(plan_fields(**request),ensure_ascii=False,indent=2))
