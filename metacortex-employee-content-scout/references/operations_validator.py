"""Offline mirror of NyxID dev 8d9eead0 operation-selection validation.

Validates the *whole* nyxid__set_agent_operations arguments, not a JSON-Schema
fragment. Catalog/context are explicit snapshots, never live authorization proof.
See operations-validation.md for source anchors and the remaining live gates.
No network or agent mutation. Python integers/bools and UTF-8/scalars are checked
separately to match Rust serde and the native permission engine.
"""
import argparse
import json
import re
from pathlib import Path
from urllib.parse import quote

DEV_COMMIT = '8d9eead0'
I64_MAX = 2**63-1
U64_MAX = 2**64-1
MAX_BODY_BYTES = 65536
MAX_QUERY_BYTES = 8192
MAX_RULE_VALUES = 100
PROJECT_RULE_VALUES = 90
# MCP envelope limit is configurable. This is the dev default, not a live claim.
DEFAULT_MCP_BYTES = 100*1024*1024
# Additional project budget, comfortably under both MCP and REST JSON limits.
PROJECT_MANAGEMENT_BYTES = 256*1024
METHODS = {'GET','HEAD','OPTIONS','POST','PUT','PATCH','DELETE'}
RESERVED = {'access_token','oauth_token','key','callback','uploadtype','upload_protocol','httpmethod','method','_method'}
PENDING_LIVE = ['feature flag and maintained/live specialist', 'owner/org authority and existing service grant',
                'current service/catalog endpoint contracts and revision', 'widening acknowledgement bound to exact retry_arguments',
                'transaction/BSON persistence and complete readback']


def fail(path, message):
    raise ValueError(path+': '+message)


def closed(value, allowed, required, path):
    if not isinstance(value, dict) or any(not isinstance(k,str) for k in value):fail(path,'expected JSON object')
    if set(value)-set(allowed):fail(path,'unknown fields: '+','.join(sorted(set(value)-set(allowed))))
    if set(required)-set(value):fail(path,'missing fields: '+','.join(sorted(set(required)-set(value))))


def integer(value, minimum, maximum, path):
    if type(value) is not int or not minimum <= value <= maximum:fail(path,'integer outside native bounds')


def string(value, minimum, maximum, path):
    if not isinstance(value,str) or not minimum <= len(value) <= maximum:fail(path,'string outside character bounds')
    try:value.encode('utf-8')
    except UnicodeEncodeError:fail(path,'invalid Unicode scalar')


def encoded(value):
    return json.dumps(value,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode('utf-8')


def load_unique(text):
    def pairs(items):
        result={}
        for k,v in items:
            if k in result:fail('JSON','duplicate key')
            result[k]=v
        return result
    return json.loads(text,object_pairs_hook=pairs,parse_constant=lambda _:fail('JSON','non-finite number'))


def template_variables(path):
    string(path,1,2048,'path_template')
    if len(path.encode())>2048 or not path.startswith('/') or any(c in path for c in ' ?#\\%') or any(ord(c)<32 or ord(c)==127 for c in path):fail('path_template','invalid canonical template')
    if path=='/':return set()
    variables=set()
    for part in path[1:].split('/'):
        if not part or part in ('.','..'):fail('path_template','empty or dot segment')
        resource,sep,verb=part.partition(':')
        if sep and (not resource or not re.fullmatch('[A-Za-z0-9]+',verb)):fail('path_template','invalid custom verb')
        if resource.startswith('{') or resource.endswith('}'):
            if not re.fullmatch(r'\{[A-Za-z0-9_]+\}',resource):fail('path_template','invalid variable')
            variables.add(resource[1:-1])
        elif any(c in resource for c in '*[]()|{}'):fail('path_template','unsupported wildcard/segment')
    return variables


def endpoint_contract(row):
    if not isinstance(row.get('method'),str):fail('endpoint.method','expected method string')
    method=row['method'].strip().upper()
    if method not in METHODS:fail('endpoint.method','unsupported HTTP method')
    variables=template_variables(row.get('path'))
    constraints={}
    for p in row.get('parameters') or []:
        if p.get('in')!='path':
            if 'x-nyxid-path-constraint' in p:fail('endpoint.parameters','constraint on non-path')
            continue
        if not isinstance(p.get('name'),str):fail('endpoint.parameters','path name missing')
        for constraint in ([ 'multi_segment'] if p.get('allowReserved') is True or p.get('x-nyxid-path-segments') is True else [])+([p['x-nyxid-path-constraint']] if 'x-nyxid-path-constraint' in p else []):
            if p['name'] in constraints or constraint not in ('multi_segment','sheets_a1_range'):fail('endpoint.parameters','duplicate/unknown path constraint')
            constraints[p['name']]=constraint
    if set(constraints)-variables:fail('endpoint.parameters','constraint not in path template')
    return method,variables


def value_rule(rule, path, query=False):
    if not isinstance(rule,dict):fail(path,'expected ValueRule')
    kind=rule.get('type')
    if kind in ('exact','one_of'):
        key='value' if kind=='exact' else 'values';closed(rule,('type',key),('type',key),path)
        values=[rule[key]] if kind=='exact' else rule[key]
        if not isinstance(values,list) or not 1<=len(values)<=MAX_RULE_VALUES:fail(path,'one_of requires 1–100 values')
        if not all(isinstance(v,str) for v in values):fail(path,'path/query literal strings required')
        for v in values:string(v,0,2**63-1,path)
        if not query:
            for v in values:
                if not v or v in ('.','..') or len(v.encode())>2047 or not re.fullmatch(r"[A-Za-z0-9\-._~!$&'()+,;=:@]+",v):fail(path,'noncanonical path value')
        return values
    if query and kind in ('max_integer','max_length'):
        closed(rule,('type','value'),('type','value'),path)
        # Tool schema is i64 even though Rust ValueRule's native value is u64/usize.
        integer(rule['value'],0,I64_MAX,path+'.value');return None
    fail(path,'unsupported ValueRule')


def json_shape(shape,path='body',depth=0,nodes=None):
    nodes=[512] if nodes is None else nodes
    if depth>12 or nodes[0]==0:fail(path,'body depth >12 or nodes >512')
    nodes[0]-=1
    if not isinstance(shape,dict):fail(path,'expected JsonShape')
    kind=shape.get('type')
    fields={'object':('properties','required'),'array':('items','max_items'),'string':('max_length',),
            'integer':('minimum','maximum'),'number':('minimum','maximum','max_fraction_digits'),
            'boolean':(),'exact':('value',),'one_of':('values',)}
    if kind not in fields:fail(path,'unknown JsonShape type; JSON Schema/max_chars is not native')
    required=fields[kind]
    if kind=='object':required=('properties',) # serde default required=[]
    # serde's internally tagged unit Boolean variant ignores extra fields in
    # this pinned crate despite deny_unknown_fields. Mirror it here; the
    # project's audit rejects such unused fields separately.
    if kind!='boolean':closed(shape,('type',)+fields[kind],('type',)+required,path)
    if kind=='object':
        props=shape['properties'];req=shape.get('required',[])
        if not isinstance(props,dict) or len(props)>64 or not isinstance(req,list) or len(req)>len(props) or any(not isinstance(k,str) or not k or len(k.encode())>256 for k in props) or any(not isinstance(k,str) or k not in props for k in req):fail(path,'invalid object properties/required')
        for k,v in props.items():json_shape(v,path+'.'+k,depth+1,nodes)
    elif kind=='array':
        integer(shape['max_items'],0,1000,path+'.max_items');json_shape(shape['items'],path+'[]',depth+1,nodes)
    elif kind=='string':integer(shape['max_length'],0,MAX_BODY_BYTES,path+'.max_length')
    elif kind in ('integer','number'):
        integer(shape['minimum'],-2**63,I64_MAX,path+'.minimum');integer(shape['maximum'],-2**63,I64_MAX,path+'.maximum')
        if shape['minimum']>shape['maximum']:fail(path,'minimum > maximum')
        if kind=='number':integer(shape['max_fraction_digits'],0,12,path+'.max_fraction_digits')
    elif kind=='one_of':
        if not isinstance(shape['values'],list) or not 1<=len(shape['values'])<=100:fail(path,'one_of requires 1–100 values')
    return 512-nodes[0]


def input_rules(rule,method,variables,path='inputs'):
    closed(rule,('path','query','body'),(),path)
    paths=rule.get('path',{})
    if not isinstance(paths,dict) or len(paths)>16 or set(paths)-variables:fail(path+'.path','at most 16 declared template variables')
    for k,v in paths.items():value_rule(v,path+'.path.'+k)
    if 'query' in rule:
        query=rule['query']
        if not isinstance(query,dict) or len(query)>32:fail(path+'.query','at most 32 query parameters')
        for name,p in query.items():
            if not isinstance(name,str) or len(name.encode())>128 or not re.fullmatch('[A-Za-z0-9_.-]+',name) or name.lower().startswith('_nyxid') or name.lower() in RESERVED:fail(path+'.query','reserved/invalid query name')
            closed(p,('required','rule'),('rule',),path+'.query.'+name)
            if 'required' in p and type(p['required']) is not bool:fail(path,'required must be boolean')
            literals=value_rule(p['rule'],path+'.query.'+name,True)
            if name.lower()=='alt' and (literals is None or any(v!='json' for v in literals)):fail(path,'alt only allows json')
    if 'body' in rule:
        if method in ('GET','HEAD'):fail(path+'.body','read operations cannot declare body')
        json_shape(rule['body'],path+'.body')


def worst_json_bytes(shape):
    """Conservative bound on *every* JSON body admitted by a native shape.

    Optional object members can all appear together; do not assume a union of
    mutually exclusive edits. A JSON control scalar can escape to six bytes.
    """
    kind=shape['type']
    if kind=='string':return 2+6*shape['max_length']
    if kind=='object':
        rows=shape['properties']
        return 2+max(0,len(rows)-1)+sum(len(encoded(k))+1+worst_json_bytes(v) for k,v in rows.items())
    if kind=='array':
        n=shape['max_items'];return 2+max(0,n-1)+n*worst_json_bytes(shape['items'])
    if kind=='integer':return max(len(str(shape['minimum'])),len(str(shape['maximum'])))
    if kind=='number':return 64 # finite bounded i64/<=12-decimal serde JSON numbers, conservative
    if kind=='boolean':return 5
    if kind=='exact':return len(encoded(shape['value']))
    if kind=='one_of':return max(len(encoded(v)) for v in shape['values'])
    fail('body','unknown shape for worst-case proof')


def audit_rule_bounds(rule,annotations):
    seen=set()
    def walk(node,path):
        if isinstance(node,dict):
            if node.get('type')=='boolean' and set(node)!={'type'}:fail(path,'project forbids unused Boolean fields')
            if node.get('type') in ('string','max_length'):
                maximum=node.get('max_length',node.get('value'))
                basis=annotations.get(path)
                if not basis or basis.get('max_length')!=maximum or not isinstance(basis.get('basis'),str) or not basis['basis'].strip():fail(path,'max_length missing exact content-contract rationale')
                seen.add(path)
            for k,v in node.items():walk(v,path+'.'+k)
        elif isinstance(node,list):
            for i,v in enumerate(node):walk(v,path+'['+str(i)+']')
    walk(rule,'inputs')
    if set(annotations)-seen:fail('annotations','stale/unmatched length rationale')
    worst=worst_json_bytes(rule['body']) if 'body' in rule else 0
    if worst>MAX_BODY_BYTES:fail('body','worst permitted JSON body exceeds 65536 bytes: '+str(worst))
    return {'worstBodyBytes':worst,'annotatedLengths':len(seen)}


def validate_payload(payload,catalog,context=None,mcp_max_bytes=DEFAULT_MCP_BYTES,project=True,annotations=None):
    """Validate whole NyxBot arguments against an explicit endpoint snapshot.

    `context` optionally supplies current_revision, service_granted, enabled,
    maintained, scoped_service_count, reviewed_digest. Absence stays pending.
    These are caller-provided facts; offline validation never authenticates them.
    """
    context={} if context is None else context
    closed(payload,('subagent','service_id','selection','acknowledgement_id'),('subagent','service_id','selection'),'arguments')
    for key in ('subagent','service_id','acknowledgement_id'):
        if key in payload:string(payload[key],1,64,key)
    sel=payload['selection'];closed(sel,('expected_revision','all_operations','endpoint_ids','rules','inputs','contract_digest'),('expected_revision',),'selection')
    integer(sel['expected_revision'],0,I64_MAX-1,'selection.expected_revision')
    if 'all_operations' in sel and type(sel['all_operations']) is not bool:fail('selection.all_operations','expected boolean')
    ids=sel.get('endpoint_ids',[]);rules=sel.get('rules',[]);inputs=sel.get('inputs',{})
    if not isinstance(ids,list) or not isinstance(rules,list) or len(ids)+len(rules)>256:fail('selection','at most 256 operations')
    for i,v in enumerate(ids):string(v,1,64,f'endpoint_ids[{i}]')
    if not isinstance(inputs,dict):fail('selection.inputs','expected endpoint-keyed object')
    if set(inputs)-set(ids):fail('selection.inputs','must name selected endpoint IDs')
    if sel.get('all_operations',False) and (ids or rules or inputs):fail('selection','all_operations mixed with explicit selection')
    if not isinstance(catalog,list) or any(not isinstance(r,dict) or not isinstance(r.get('endpoint_id'),str) for r in catalog):fail('catalog','expected endpoint rows')
    available={r['endpoint_id']:r for r in catalog}
    if rules and catalog:fail('selection.rules','must use stable endpoint IDs when endpoint rows exist')
    for r in rules:
        closed(r,('method','path_template'),('method','path_template'),'selection.rules')
        if not isinstance(r['method'],str) or r['method'] not in METHODS:fail('selection.rules','unsupported method')
        template_variables(r['path_template'])
    for eid in ids:
        row=available.get(eid)
        if row is None or row.get('is_active') is not True:fail('endpoint_ids','endpoint absent/inactive')
        owners={payload['service_id'],context.get('catalog_service_id')}
        if row.get('service_id') not in owners:fail('endpoint_ids','endpoint belongs to another service')
        method,variables=endpoint_contract(row)
        if eid in inputs:input_rules(inputs[eid],method,variables,'inputs['+eid+']')
    if 'acknowledgement_id' in payload and 'contract_digest' not in sel:fail('acknowledgement_id','owner-card retry requires exact contract_digest')
    if 'contract_digest' in sel:
        string(sel['contract_digest'],1,64,'selection.contract_digest')
        if context.get('reviewed_digest') is not None and sel['contract_digest']!=context['reviewed_digest']:fail('selection.contract_digest','compiled contract changed')
    if 'current_revision' in context and sel['expected_revision']!=context['current_revision']:fail('selection.expected_revision','revision changed')
    for key in ('service_granted','enabled','maintained'):
        if context.get(key) is False:fail('context.'+key,'live prerequisite refused')
    if 'scoped_service_ids' in context and len(set(context['scoped_service_ids'])|{payload['service_id']})>256:fail('context','at most 256 scoped services')
    if context.get('scoped_service_count',0)>256:fail('context','at most 256 scoped services')
    size=len(encoded({'jsonrpc':'2.0','id':1,'method':'tools/call','params':{'name':'nyxid__set_agent_operations','arguments':payload}}))
    if size>mcp_max_bytes:fail('request','MCP envelope exceeds configured request limit')
    if project:
        if size>PROJECT_MANAGEMENT_BYTES:fail('request','project management safety budget exceeded')
        def budget(node):
            if isinstance(node,dict):
                if node.get('type')=='one_of' and len(node.get('values',[]))>PROJECT_RULE_VALUES:fail('inputs','project one_of budget 90 (native 100)')
                for v in node.values():budget(v)
            elif isinstance(node,list):
                for v in node:budget(v)
        budget(inputs)
        for eid,rule in inputs.items():audit_rule_bounds(rule,(annotations or {}).get(eid,{}))
    return {'passed':True,'operations':len(set(ids))+len(rules),'mcpEnvelopeBytes':size,'nativeBodyBytes':MAX_BODY_BYTES,'pendingLiveChecks':PENDING_LIVE}


def build_payload(role,resources,subagent,service_id,revision,catalog):
    from content_docs import operation_inputs
    from content_resources import ENDPOINTS
    annotations={}
    expected=operation_inputs(role,resources,_bounds=annotations)
    by_contract={(r['method'].strip().upper(),r['path']):r['endpoint_id'] for r in catalog}
    if any(ENDPOINTS[k] not in by_contract for k in expected):fail('catalog','required endpoint missing; no partial selection')
    inputs={by_contract[ENDPOINTS[k]]:v for k,v in expected.items()}
    payload={'subagent':subagent,'service_id':service_id,'selection':{'expected_revision':revision,'all_operations':False,'endpoint_ids':list(inputs),'rules':[],'inputs':inputs}}
    validate_payload(payload,catalog,{'current_revision':revision},annotations={by_contract[ENDPOINTS[k]]:v for k,v in annotations.items()})
    return payload


def guard_request(tool,args):
    """Bound actual downstream JSON bytes, separate from management schema.

    Upstream MCP serializer uses UTF-8 JSON. Reject, never truncate, oversize writes.
    Applies to all Google writes (including multi-cell events, not only Docs).
    """
    path_keys={'spreadsheetId','range','documentId','fileId'}
    query_keys={'fields','suggestionsViewMode','valueInputOption','insertDataOption'}
    query={k:v for k,v in args.items() if k in query_keys}
    raw_query='&'.join(quote(k,safe='')+'='+quote(str(v),safe='') for k,v in query.items())
    if len(raw_query.encode())>MAX_QUERY_BYTES:fail(tool,'encoded query exceeds 8192 bytes')
    if tool in ('sheets_get_values','docs_get_document','drive_get_file'):return 0
    body={k:v for k,v in args.items() if k not in path_keys|query_keys}
    size=len(encoded(body))
    if size>MAX_BODY_BYTES:fail(tool,'downstream JSON exceeds 65536 bytes; split conditional writes or shorten metadata')
    return size


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('payload');p.add_argument('--catalog',required=True);p.add_argument('--context');p.add_argument('--annotations',required=True);p.add_argument('--mcp-max-bytes',type=int,default=DEFAULT_MCP_BYTES);a=p.parse_args()
    payload=load_unique(Path(a.payload).read_text());catalog=load_unique(Path(a.catalog).read_text())
    if isinstance(catalog,dict):catalog=catalog['endpoints']
    context=load_unique(Path(a.context).read_text()) if a.context else None
    print(json.dumps(validate_payload(payload,catalog,context,a.mcp_max_bytes,annotations=load_unique(Path(a.annotations).read_text())),ensure_ascii=False,indent=2))
