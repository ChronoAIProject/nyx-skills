"""Offline reference for twelve fixed Docs slots. call is a native-tool adapter.

No network, model hashes, saved body copies, or service transaction is invented.
"""
import json
HEADER='状态以工作单为准\n'
COLUMNS=('slot','doc_id','work_id','revision','state','state_version','claim_role','claim_actor','claim_token','lease_until','attempts','draft_ref','media_ref','input_binding','last_event_id','not_before')
GATE_RANGE="'工作单'!A2:K13"
META_FIELDS='revisionId,body(content(endIndex))'
READ_FIELDS='documentId,revisionId,body(content),namedRanges'
REV_FIELDS='documentId,revisionId,namedRanges'
GOOGLE_OPS={'sheets_get_values','sheets_update_values','sheets_append_values','docs_get_document','docs_batch_update_document','drive_update_file','drive_copy_file','drive_get_file'}
ROLE_OPS={r:{'sheets_get_values','sheets_update_values','sheets_append_values','docs_get_document'} for r in ('scout','planner','writer','studio','fact-review','voice-review','reviewer','publisher','ledger')}
ROLE_OPS['writer']|={'docs_batch_update_document','drive_update_file'}
ROLE_OPS['publisher']|={'docs_batch_update_document'}  # Only createNamedRange; never text edits.
ROLE_OPS['ledger']|={'docs_batch_update_document','drive_copy_file','drive_update_file'}

def invoke(call,role,tool,args):
    if tool not in ROLE_OPS[role]:raise ValueError('operation outside role')
    if role=='publisher' and tool=='docs_batch_update_document':
        if not args.get('requests') or any(set(r)!={'createNamedRange'} or r['createNamedRange'].get('range')!={'startIndex':1,'endIndex':2} for r in args['requests']):
            raise ValueError('publisher may only mark intent, never edit prose')
    return call(tool,args)

def draft_ref(item):
    ref=item.get('draft_ref')
    if not isinstance(ref,dict) or set(ref)!={'doc_id','revisionId'} or not all(isinstance(v,str) and v for v in ref.values()) or ref['doc_id']!=item.get('doc_id'):
        raise ValueError('exact document revision required')
    return dict(ref)

def read_draft(item,read):
    ref=draft_ref(item);doc=read(ref)
    if doc.get('documentId')!=ref['doc_id'] or doc.get('revisionId')!=ref['revisionId'] or doc.get('truncated'):
        raise ValueError('new document revision; invalidate reviews and begin next round')
    return doc

def content(doc):
    return ''.join(e.get('textRun',{}).get('content','') for p in doc.get('body',{}).get('content',[]) for e in p.get('paragraph',{}).get('elements',[]))

def write_draft(call,item,prose,sources,brief,image_link=''):
    doc=invoke(call,'writer','docs_get_document',{'documentId':item['doc_id'],'fields':META_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    rev=doc.get('revisionId');end=max((p.get('endIndex',0) for p in doc.get('body',{}).get('content',[])),default=0)
    if not rev or end<2:raise ValueError('incomplete document positions')
    # Replace only content below the fixed warning, using UTF-16 indexes from Docs.
    before=invoke(call,'writer','docs_get_document',{'documentId':item['doc_id'],'fields':READ_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    if before.get('revisionId')!=rev or not content(before).startswith(HEADER):raise ValueError('header or document changed; stop for repair')
    start=1+len(HEADER.encode('utf-16-le'))//2
    if end-1<start:raise ValueError('fixed header missing; stop for setup repair')
    text='正文\n'+prose+'\n来源\n'+sources+'\n图意\n'+brief+'\n配图链接\n'+image_link+'\n'
    requests=[]
    if end-1>start:requests.append({'deleteContentRange':{'range':{'startIndex':start,'endIndex':end-1}}})
    requests.append({'insertText':{'location':{'index':start},'text':text}})
    result=invoke(call,'writer','docs_batch_update_document',{'documentId':item['doc_id'],'requests':requests,'writeControl':{'requiredRevisionId':rev}})
    new=result.get('writeControl',{}).get('requiredRevisionId')
    if not new:raise ValueError('write outcome uncertain; reread before any retry')
    fresh=invoke(call,'writer','docs_get_document',{'documentId':item['doc_id'],'fields':REV_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    if fresh.get('revisionId')!=new:raise ValueError('concurrent edit; new round, never overwrite')
    invoke(call,'writer','drive_update_file',{'fileId':item['doc_id'],'fields':'id,name','name':'社媒运营｜稿件｜'+item['work_id']+'｜'+item['title']})
    return {'doc_id':item['doc_id'],'revisionId':new}

def review(call,item,role,passed,score,issues,advice):
    if role not in ('fact-review','voice-review','reviewer'):raise ValueError('not independent reviewer')
    read=lambda ref:invoke(call,role,'docs_get_document',{'documentId':ref['doc_id'],'fields':READ_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    read_draft(item,read)
    # The actual review is done from this transient Doc read. No text is saved.
    fresh=invoke(call,role,'docs_get_document',{'documentId':item['doc_id'],'fields':REV_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    if fresh.get('revisionId')!=draft_ref(item)['revisionId']:raise ValueError('document changed during review')
    return {'passed':passed,'score':score,'issue_paragraphs':issues,'advice':advice,'draft_ref':draft_ref(item)}

def claim_publish(call,item,token):
    ref=draft_ref(item)
    doc=invoke(call,'publisher','docs_get_document',{'documentId':ref['doc_id'],'fields':READ_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    if doc.get('revisionId')!=ref['revisionId']:raise ValueError('reviewed revision changed')
    if any(n.startswith('publish-intent/') for n in doc.get('namedRanges',{})):raise ValueError('existing publish intent; reconcile, never reacquire')
    name='publish-intent/'+item['work_id']+'/r'+str(item['revision'])+'/'+token
    result=invoke(call,'publisher','docs_batch_update_document',{'documentId':ref['doc_id'],'writeControl':{'requiredRevisionId':ref['revisionId']},'requests':[{'createNamedRange':{'name':name,'range':{'startIndex':1,'endIndex':2}}}]})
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
    response=invoke(call,'ledger','sheets_append_values',{'spreadsheetId':item['spreadsheetId'],'range':"'归档'!A:D",'valueInputOption':'RAW','insertDataOption':'INSERT_ROWS','values':[archive]})
    rng=response.get('updates',{}).get('updatedRange')
    if not rng or not (rng.startswith("'归档'!") or rng.startswith("归档!")):raise ValueError('archive row not confirmed')
    saved=invoke(call,'ledger','sheets_get_values',{'spreadsheetId':item['spreadsheetId'],'range':rng})
    if saved.get('values')!=[archive]:raise ValueError('archive record not verified; never clear slot')
    end=max(p.get('endIndex',0) for p in doc['body']['content'])
    # Preserve warning. Deleting an old named range is metadata cleanup only.
    requests=[{'deleteNamedRange':{'namedRangeId':r['namedRangeId']}} for v in doc.get('namedRanges',{}).values() for r in v.get('namedRanges',[])]
    start=1+len(HEADER.encode('utf-16-le'))//2
    if end-1>start:requests.append({'deleteContentRange':{'range':{'startIndex':start,'endIndex':end-1}}})
    if requests:invoke(call,'ledger','docs_batch_update_document',{'documentId':item['doc_id'],'writeControl':{'requiredRevisionId':rev},'requests':requests})
    fresh=invoke(call,'ledger','docs_get_document',{'documentId':item['doc_id'],'fields':READ_FIELDS,'suggestionsViewMode':'SUGGESTIONS_INLINE'})
    if content(fresh)!=HEADER or fresh.get('namedRanges'):raise ValueError('slot reset incomplete; keep reserved')
    invoke(call,'ledger','drive_update_file',{'fileId':item['doc_id'],'fields':'id,name','name':f'社媒运营｜稿件｜槽{item["slot"]:02d}（空）'})
    return {'archive_doc_id':copied['id'],'slot_doc_id':item['doc_id'],'can_mark_free':True}

def operation_inputs(role,resources):
    """Native NyxID InputRules keyed by operation name; owner resolves endpoint IDs.

    No wildcard paths or runtime-discovered resource IDs are ever included.
    JSONShape uses NyxID type/max_length/max_items, not JSON Schema keywords.
    """
    slots=resources['slot_doc_ids']
    if len(slots)!=12 or len(set(slots))!=12 or not all(slots):raise ValueError('twelve distinct fixed slots required')
    def exact(v):return {'type':'exact','value':v}
    def one(v):return {'type':'one_of','values':v}
    def text(n=256):return {'type':'string','max_length':n}
    def obj(props,required=None):return {'type':'object','properties':props,'required':list(props) if required is None else required}
    def array(items,n):return {'type':'array','max_items':n,'items':items}
    def qp(v):return dict(required=True,**exact(v))
    bound={}
    for tool in ROLE_OPS[role]:
        if tool.startswith('sheets_'):
            ranges=["'工作单'!A2:K13"]+[f"'工作单'!A{r}:P{r}" for r in range(2,14)]+[f"'工作单'!L{r}:P{r}" for r in range(2,14)]+["'控制'!A2:N2","'控制'!H2:H2","'控制'!K2:K2","'媒体回执'!A:O","'事件'!A:R","'归档'!A:D"]
            if tool=='sheets_update_values':ranges=[f"'工作单'!A{r}:P{r}" for r in range(2,14)]+["'控制'!H2:H2","'控制'!K2:K2"]
            if tool=='sheets_append_values':ranges=["'事件'!A:R","'媒体回执'!A:O"]+(["'归档'!A:D"] if role=='ledger' else [])
            rule={'path':{'spreadsheetId':exact(resources['sheet_id'])},'query':{}}
            if tool!='sheets_get_values':rule['path']['range']=one(ranges)
            if tool!='sheets_get_values':
                rule['query']['valueInputOption']=qp('RAW')
                if tool=='sheets_append_values':rule['query']['insertDataOption']=qp('INSERT_ROWS')
                # Encode scalar cells as strings. Readers parse numeric state values.
                rule['body']=obj({'values':array(array(text(12000),32),1),'majorDimension':exact('ROWS')},['values'])
            bound[tool]=rule
        elif tool=='docs_get_document':
            ids=slots+([resources['daily_doc_id']] if role=='ledger' else [])
            bound[tool]={'path':{'documentId':one(ids)},'query':{'fields':dict(required=True,**one([META_FIELDS,READ_FIELDS,REV_FIELDS])),'suggestionsViewMode':dict(required=False,**exact('SUGGESTIONS_INLINE'))}}
        elif tool=='docs_batch_update_document':
            ids=slots+([resources['daily_doc_id']] if role=='ledger' else [])
            if role=='publisher':edits={'createNamedRange':obj({'name':text(),'range':exact({'startIndex':1,'endIndex':2})})};required=['createNamedRange']
            else:
                position={'type':'integer','minimum':1,'maximum':1000000}
                edits={'insertText':obj({'location':obj({'index':position}),'text':text(200000)}),'deleteContentRange':obj({'range':obj({'startIndex':position,'endIndex':position})})};required=[]
                if role=='ledger':edits['deleteNamedRange']=obj({'namedRangeId':text()})
            bound[tool]={'path':{'documentId':one(ids)},'query':{},'body':obj({'requests':array(obj(edits,required),1 if role=='publisher' else 32),'writeControl':obj({'requiredRevisionId':text()})})}
        elif tool=='drive_update_file':
            bound[tool]={'path':{'fileId':one(slots)},'query':{'fields':qp('id,name')},'body':obj({'name':text()})}
        elif tool=='drive_copy_file':
            bound[tool]={'path':{'fileId':one(slots)},'query':{'fields':qp('id,name,parents,webViewLink')},'body':obj({'name':text(),'parents':exact([resources['archive_folder_id']])})}
    return bound
