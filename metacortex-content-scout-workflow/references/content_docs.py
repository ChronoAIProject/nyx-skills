"""Offline reference for twelve fixed Docs slots. call is a native-tool adapter.

No network, model hashes, saved body copies, or service transaction is invented.
"""
import json
HEADER='状态以工作单为准\n'
from content_resources import (COLUMNS, validate_draft_reference, draft_reference_from_results,
                               DRAFT_IDENTITY_FIELDS, valid_modified_time)
from content_resources import GATE_RANGE, ranges_for, ARCHIVE_RANGE
META_FIELDS='revisionId,body(content(endIndex))'
READ_FIELDS='documentId,revisionId,body(content),namedRanges'
REV_FIELDS='documentId,revisionId,namedRanges'
DRIVE_FIELDS='id,version,modifiedTime'
GOOGLE_OPS={'sheets_get_values','sheets_update_values','sheets_append_values','docs_get_document','docs_batch_update_document','drive_update_file','drive_copy_file','drive_get_file'}
ROLE_OPS={r:{'sheets_get_values','sheets_update_values','sheets_append_values','docs_get_document','drive_get_file'} for r in ('scout','planner','writer','studio','fact-review','voice-review','reviewer','publisher','ledger')}
ROLE_OPS['writer']|={'docs_batch_update_document','drive_update_file'}
ROLE_OPS['publisher']|={'docs_batch_update_document'}  # Only createNamedRange; never text edits.
ROLE_OPS['ledger']|={'docs_batch_update_document','drive_copy_file','drive_update_file'}

def invoke(call,role,tool,args):
    if tool not in ROLE_OPS[role]:raise ValueError('operation outside role')
    if role=='publisher' and tool=='docs_batch_update_document':
        if not args.get('requests') or any(set(r)!={'createNamedRange'} or r['createNamedRange'].get('range')!={'startIndex':1,'endIndex':2} for r in args['requests']):
            raise ValueError('publisher may only mark intent, never edit prose')
    from operations_validator import guard_request
    from content_limits import validate_call
    validate_call(role,tool,args)
    guard_request(tool,args)
    return call(tool,args)

def draft_ref(item):
    return validate_draft_reference(item.get('draft_ref'),item.get('doc_id'))

def reference_identity(ref):
    ref=validate_draft_reference(ref)
    return {k:ref[k] for k in DRAFT_IDENTITY_FIELDS}

def same_draft(left,right):
    try:return reference_identity(left)==reference_identity(right)
    except (ValueError,TypeError,KeyError):return False

class BindingMismatch(ValueError):
    """Copied/indexed refs disagree: stop, no edit-round increment or Doc write."""

class DocumentReadIncomplete(ValueError):
    """Wrong resource or partial read is not evidence of a changed document."""

class DocumentRevisionChanged(ValueError):
    """A complete read of the mapped Doc differs from the canonical writer ref."""

def verify_binding(item,*refs):
    """Use the slot's writer binding, never the most recent downstream event.

    Callers supply same-work/round writer, media and stage refs after validating
    actor/run identity. Copy objects directly from parsed tool data; an opaque
    token is never retyped, normalized, trimmed or reconstructed by the model.
    """
    canonical=draft_ref(item)
    for ref in refs:
        if not same_draft(ref,canonical):raise BindingMismatch('binding-mismatch; reread producer data, keep round and reviews unchanged')
    return canonical

def verify_document(doc,ref):
    if (doc.get('documentId')!=ref['doc_id'] or not doc.get('revisionId')
            or doc.get('truncated') or doc.get('ref')):
        raise DocumentReadIncomplete('complete mapped document read required; do not infer an edit')
    if not valid_modified_time(doc.get('modifiedTime')):
        raise DocumentReadIncomplete('Drive modifiedTime missing; opaque Docs tokens cannot establish same manuscript')
    if doc['modifiedTime']!=ref['modifiedTime']:
        raise DocumentRevisionChanged('Drive modifiedTime changed; invalidate reviews and begin next round')
    return doc

def file_modified_time(call,role,doc_id):
    meta=invoke(call,role,'drive_get_file',{'fileId':doc_id,'fields':DRIVE_FIELDS})
    if (meta.get('id')!=doc_id or meta.get('truncated') or meta.get('ref')
            or not valid_modified_time(meta.get('modifiedTime'))):
        raise DocumentReadIncomplete('complete Drive modifiedTime required')
    return meta['modifiedTime']

def stable_document(call,role,doc_id,fields=READ_FIELDS):
    # Owner-approved 1.36 identity is exact Drive modifiedTime. It is NOT a body
    # fingerprint: metadata edits may cause an extra review. Never set timestamps
    # or compare file version/opaque tokens to infer a new manuscript.
    before=file_modified_time(call,role,doc_id)
    doc=invoke(call,role,'docs_get_document',{'documentId':doc_id,'fields':fields,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    after=file_modified_time(call,role,doc_id)
    if before!=after:raise DocumentRevisionChanged('modifiedTime changed during read; no approval')
    if doc.get('documentId')!=doc_id or not doc.get('revisionId') or doc.get('ref') or doc.get('truncated'):
        raise DocumentReadIncomplete('complete same-connection document required')
    return dict(doc,modifiedTime=after)


def read_draft(item,read):
    ref=draft_ref(item);doc=read(ref)
    verify_document(doc,ref)
    from content_output import require_plain
    require_plain(content(doc))
    return doc

def content(doc):
    return ''.join(e.get('textRun',{}).get('content','') for p in doc.get('body',{}).get('content',[]) for e in p.get('paragraph',{}).get('elements',[]))

def write_draft(call,item,prose,sources,brief,image_link=''):
    from content_output import sanitize_output
    prose,sources,brief,image_link=sanitize_output((prose,sources,brief,image_link))
    text=writer_text(prose,sources,brief,image_link)  # Reject oversized content before any side effect.
    # Complete name metadata BEFORE taking or publishing the content binding.
    # This is preventative; the observed 1.27 failure did not prove rename changed it.
    invoke(call,'writer','drive_update_file',{'fileId':item['doc_id'],'fields':'id,name','name':'社媒运营｜稿件｜'+item['work_id']+'｜'+item['title']})
    doc=invoke(call,'writer','docs_get_document',{'documentId':item['doc_id'],'fields':META_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    rev=doc.get('revisionId');end=max((p.get('endIndex',0) for p in doc.get('body',{}).get('content',[])),default=0)
    if not rev or end<2:raise ValueError('incomplete document positions')
    # Replace only content below the fixed warning, using UTF-16 indexes from Docs.
    before=invoke(call,'writer','docs_get_document',{'documentId':item['doc_id'],'fields':READ_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    if before.get('revisionId')!=rev or not content(before).startswith(HEADER):raise ValueError('header or document changed; stop for repair')
    start=1+len(HEADER.encode('utf-16-le'))//2
    if end-1<start:raise ValueError('fixed header missing; stop for setup repair')
    if end>SLOT_INDEX_MAX:raise ValueError('slot exceeds content contract; simplify before rewrite')
    requests=[]
    if end-1>start:requests.append({'deleteContentRange':{'range':{'startIndex':start,'endIndex':end-1}}})
    requests.append({'insertText':{'location':{'index':start},'text':text}})
    result=invoke(call,'writer','docs_batch_update_document',{'documentId':item['doc_id'],'requests':requests,'writeControl':{'requiredRevisionId':rev}})
    new=result.get('writeControl',{}).get('requiredRevisionId')
    if not new:raise ValueError('write outcome uncertain; reread before any retry')
    fresh=stable_document(call,'writer',item['doc_id'])
    if content(fresh) not in (HEADER+text,HEADER+text+'\n'):raise ValueError('written content not verified; never bind another edit')
    return draft_reference_from_results(fresh)

# Content-quality limits, not transport maxima. Detailed derivations and
# machine-readable per-field annotations live in content_limits.py.
from content_limits import (LIMITS, SLOT_INDEX_MAX, WRITER_TEXT_MAX, DAILY_TEXT_MAX,
                            writer_text, daily_text)


def write_daily(call,doc_id,revision,sections):
    from content_output import sanitize_output
    text=daily_text(sanitize_output(sections))  # One period, four sections; no chunking to evade bounds.
    return invoke(call,'ledger','docs_batch_update_document',{'documentId':doc_id,
        'writeControl':{'requiredRevisionId':revision},
        'requests':[{'insertText':{'location':{'index':1},'text':text}}]})


def review(call,item,role,passed,score,issues,advice,*,binding_refs=()):
    if role not in ('fact-review','voice-review','reviewer'):raise ValueError('not independent reviewer')
    verify_binding(item,*binding_refs)
    read=lambda ref:stable_document(call,role,ref['doc_id'])
    read_draft(item,read)
    # The actual review is done from this transient Doc read. No text is saved.
    fresh=stable_document(call,role,item['doc_id'],REV_FIELDS)
    verify_document(fresh,draft_ref(item))
    from content_output import human_values
    from content_output import sanitize_output
    issues,advice=sanitize_output((issues,advice))
    human_values((issues,advice))
    return {'passed':passed,'score':score,'issue_paragraphs':issues,'advice':advice,'draft_ref':draft_ref(item)}

def claim_publish(call,item,token,*,binding_refs=()):
    ref=verify_binding(item,*binding_refs)
    doc=stable_document(call,'publisher',ref['doc_id'])
    verify_document(doc,ref)
    from content_output import require_plain
    require_plain(content(doc))
    if any(n.startswith('publish-intent/') for n in doc.get('namedRanges',{})):raise ValueError('existing publish intent; reconcile, never reacquire')
    name='publish-intent/'+item['work_id']+'/r'+str(item['revision'])+'/'+token
    result=invoke(call,'publisher','docs_batch_update_document',{'documentId':ref['doc_id'],'writeControl':{'requiredRevisionId':doc['revisionId']},'requests':[{'createNamedRange':{'name':name,'range':{'startIndex':1,'endIndex':2}}}]})
    intent_rev=result.get('writeControl',{}).get('requiredRevisionId')
    if not intent_rev:raise ValueError('ambiguous intent; do not post or blindly retry')
    check=invoke(call,'publisher','docs_get_document',{'documentId':ref['doc_id'],'fields':REV_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    if check.get('revisionId')!=intent_rev or name not in check.get('namedRanges',{}):raise ValueError('intent not verified; do not post')
    return {'draft_ref':ref,'intent_revisionId':intent_rev,'intent_name':name,'token':token}

def archive_slot(call,item,folder_id):
    """Only clear after copy acknowledgement, stable source, and archive-row readback."""
    doc=invoke(call,'ledger','docs_get_document',{'documentId':item['doc_id'],'fields':READ_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    rev=doc.get('revisionId')
    if not rev:raise ValueError('source revision missing')
    copied=invoke(call,'ledger','drive_copy_file',{'fileId':item['doc_id'],'fields':'id,name,parents,webViewLink','name':'社媒运营｜稿件｜'+item['work_id']+'｜'+item['title'],'parents':[folder_id]})
    if not copied.get('id') or copied.get('parents')!=[folder_id]:raise ValueError('copy outcome unverified; never clear slot')
    check=invoke(call,'ledger','docs_get_document',{'documentId':item['doc_id'],'fields':REV_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    if check.get('revisionId')!=rev:raise ValueError('source changed during copy; keep slot blocked')
    archive=[item['work_id'],copied['id'],item['state'],item.get('publish_url','')]
    response=invoke(call,'ledger','sheets_append_values',{'spreadsheetId':item['spreadsheetId'],'range':ARCHIVE_RANGE,'valueInputOption':'RAW','insertDataOption':'INSERT_ROWS','values':[archive]})
    rng=response.get('updates',{}).get('updatedRange')
    if not rng or not (rng.startswith("'归档'!") or rng.startswith("归档!")):raise ValueError('archive row not confirmed')
    saved=invoke(call,'ledger','sheets_get_values',{'spreadsheetId':item['spreadsheetId'],'range':ARCHIVE_RANGE})
    if sum(row==archive for row in saved.get('values',[]))!=1:raise ValueError('archive record not verified; never clear slot')
    end=max(p.get('endIndex',0) for p in doc['body']['content'])
    # Preserve warning. Deleting an old named range is metadata cleanup only.
    requests=[{'deleteNamedRange':{'namedRangeId':r['namedRangeId']}} for v in doc.get('namedRanges',{}).values() for r in v.get('namedRanges',[])]
    start=1+len(HEADER.encode('utf-16-le'))//2
    if end>SLOT_INDEX_MAX or len(requests)>1:raise ValueError('unexpected slot size or multiple intents; keep slot blocked')
    if end-1>start:requests.append({'deleteContentRange':{'range':{'startIndex':start,'endIndex':end-1}}})
    if requests:invoke(call,'ledger','docs_batch_update_document',{'documentId':item['doc_id'],'writeControl':{'requiredRevisionId':rev},'requests':requests})
    fresh=invoke(call,'ledger','docs_get_document',{'documentId':item['doc_id'],'fields':READ_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    if content(fresh)!=HEADER or fresh.get('namedRanges'):raise ValueError('slot reset incomplete; keep reserved')
    invoke(call,'ledger','drive_update_file',{'fileId':item['doc_id'],'fields':'id,name','name':f'社媒运营｜稿件｜槽{item["slot"]:02d}（空）'})
    return {'archive_doc_id':copied['id'],'slot_doc_id':item['doc_id'],'can_mark_free':True}

def operation_inputs(role,resources,_bounds=None):
    """Native NyxID InputRules keyed by operation name; owner resolves endpoint IDs.

    No wildcard paths or runtime-discovered resource IDs are ever included.
    JSONShape uses NyxID type/max_length/max_items, not JSON Schema keywords.
    """
    from content_resources import validate_resources
    validate_resources(resources)
    slots=resources['slot_doc_ids']
    if len(slots)!=12 or len(set(slots))!=12 or not all(slots):raise ValueError('twelve distinct fixed slots required')
    def exact(v):return {'type':'exact','value':v}
    def one(v):return {'type':'one_of','values':v}
    labels={}
    def text(key):
        spec=LIMITS[key];shape={'type':'string','max_length':spec['max_length']}
        labels[id(shape)]=spec
        return shape
    def obj(props,required=None):return {'type':'object','properties':props,'required':list(props) if required is None else required}
    def array(items,n):return {'type':'array','max_items':n,'items':items}
    def qp(v):return {'required':True,'rule':exact(v)}
    bound={}
    for tool in sorted(ROLE_OPS[role]):
        if tool.startswith('sheets_'):
            ranges=ranges_for(role,tool)
            rule={'path':{'spreadsheetId':exact(resources['sheet_id']),'range':one(ranges)},'query':{}}
            if tool!='sheets_get_values':
                rule['query']['valueInputOption']=qp('RAW')
                if tool=='sheets_append_values':rule['query']['insertDataOption']=qp('INSERT_ROWS')
                # Encode scalar cells as strings. Readers parse numeric state values.
                rule['body']=obj({'values':array(array(text('state_cell' if tool=='sheets_update_values' else 'index_cell'),2 if tool=='sheets_update_values' else 18),1),'majorDimension':exact('ROWS')},['values'])
            bound[tool]=rule
        elif tool=='docs_get_document':
            ids=slots+([resources['daily_doc_id']] if role=='ledger' else [])
            bound[tool]={'path':{'documentId':one(ids)},'query':{'fields':{'required':True,'rule':one([META_FIELDS,READ_FIELDS,REV_FIELDS])},'suggestionsViewMode':{'required':True,'rule':exact('SUGGESTIONS_INLINE')}}}
        elif tool=='docs_batch_update_document':
            ids=slots+([resources['daily_doc_id']] if role=='ledger' else [])
            if role=='publisher':edits={'createNamedRange':obj({'name':text('intent_name'),'range':exact({'startIndex':1,'endIndex':2})})};required=['createNamedRange']
            else:
                # At most 4096 draft scalars -> 8192 UTF-16 units, plus header/end.
                position={'type':'integer','minimum':1,'maximum':SLOT_INDEX_MAX}
                edits={'insertText':obj({'location':obj({'index':exact(1) if role=='ledger' else position}),'text':text('daily_period' if role=='ledger' else 'writer_document')}),'deleteContentRange':obj({'range':obj({'startIndex':position,'endIndex':position})})};required=[]
                if role=='ledger':edits['deleteNamedRange']=obj({'namedRangeId':text('named_range_id')})
            bound[tool]={'path':{'documentId':one(ids)},'query':{},'body':obj({'requests':array(obj(edits,required),1 if role=='publisher' else 2),'writeControl':obj({'requiredRevisionId':text('revision_id')})})}
        elif tool=='drive_get_file':
            ids=slots+([resources['daily_doc_id']] if role=='ledger' else [])
            bound[tool]={'path':{'fileId':one(ids)},'query':{'fields':qp(DRIVE_FIELDS)}}
        elif tool=='drive_update_file':
            bound[tool]={'path':{'fileId':one(slots)},'query':{'fields':qp('id,name')},'body':obj({'name':text('file_name')})}
        elif tool=='drive_copy_file':
            bound[tool]={'path':{'fileId':one(slots)},'query':{'fields':qp('id,name,parents,webViewLink')},'body':obj({'name':text('file_name'),'parents':exact([resources['archive_folder_id']])})}
    from content_resources import check_input_budget
    check_input_budget(bound)
    annotations={}
    def annotate(node,path,out):
        if isinstance(node,dict):
            if node.get('type')=='string':out[path]=dict(labels[id(node)])
            for k,v in node.items():annotate(v,path+'.'+k,out)
        elif isinstance(node,list):
            for i,v in enumerate(node):annotate(v,path+'['+str(i)+']',out)
    for name,rule in bound.items():
        annotations[name]={};annotate(rule,'inputs',annotations[name])
    from operations_validator import input_rules,template_variables,audit_rule_bounds
    from content_resources import ENDPOINTS
    for name,rule in bound.items():
        method,path=ENDPOINTS[name]
        input_rules(rule,method,template_variables(path),name)
        audit_rule_bounds(rule,annotations[name])
    if _bounds is not None:_bounds.update(annotations)
    if resources.get("workspace"):
        from workspace_operations import extend_reads
        bound=extend_reads(bound,role,resources,resources["workspace"])
    return bound
