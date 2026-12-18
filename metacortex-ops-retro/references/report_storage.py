# coding: utf-8
"""Deterministic plans/readback checks. No online Python executor is assumed.

The assistant follows these exact mappings using native tools. IDs, revision
and modifiedTime are taken from original tool objects, never transcribed.
"""
import json
from content_output import sanitize_output

FIELDS='documentId,revisionId,body(content),namedRanges'
# Exact existing second-generation retro-suggestions.json/报告 headers.
REPORT_FIELDS=('报告号','类型','范围','正式或演练','文件名','文档链接','创建时间','一句话','关键数','建议号','正文备份','更正')
def body_text(doc):
 def walk(nodes):
  for node in nodes:
   for e in node.get('paragraph',{}).get('elements',[]):
    if 'textRun' in e:yield e['textRun'].get('content','')
   for row in node.get('table',{}).get('tableRows',[]):
    for cell in row.get('tableCells',[]):yield from walk(cell.get('content',[]))
 return ''.join(walk(doc.get('body',{}).get('content',[])))

def _body(body):
 if len(json.dumps(body,ensure_ascii=False).encode())>65536:raise ValueError('native body limit')
 return body

def report_plan(workspace,report_id,text,doc):
 if doc.get('documentId')!=workspace['report_slot_doc_id']:raise ValueError('wrong fixed report slot')
 if body_text(doc).strip() or doc.get('namedRanges'):raise ValueError('report slot occupied; resume its existing report')
 cleaned=sanitize_output(text)
 if not cleaned.strip() or len(cleaned)>3072:raise ValueError('condense report to3072 characters; no split writes')
 name='retro-report/'+report_id
 if len(name)>160:raise ValueError('report identifier exceeds contract')
 return {'documentId':doc['documentId'],'body':_body({'writeControl':{'requiredRevisionId':doc['revisionId']},'requests':[
  {'insertText':{'location':{'index':1},'text':cleaned}},
  {'createNamedRange':{'name':name,'range':{'startIndex':1,'endIndex':2}}}]})}

def checked_text(doc,expected):
 actual=body_text(doc)
 # Google owns the final paragraph delimiter. Preserve every other byte.
 if actual not in (expected,expected+'\n'):raise ValueError('report readback differs; do not copy or clear')
 return actual

def archive_plan(workspace,name,before,after):
 if before['id']!=workspace['report_slot_doc_id'] or after['id']!=before['id']:raise ValueError('wrong report slot')
 if before['modifiedTime']!=after['modifiedTime']:raise ValueError('report changed; reread before archive')
 if len(name)>160:raise ValueError('condense archive title')
 return {'fileId':before['id'],'fields':'id,name,parents,webViewLink','body':{'name':name,'parents':[workspace['report_archive_folder_id']]}}

def archive_receipt(workspace,receipt):
 if workspace['report_archive_folder_id'] not in receipt.get('parents',[]):raise ValueError('archive parent mismatch')
 # The ID and link come directly from Drive.copy, not a model reconstruction.
 return {'id':receipt['id'],'link':receipt['webViewLink']}

def clear_plan(workspace,doc,report_id,registered_archive):
 if not registered_archive.get('id') or not registered_archive.get('link'):raise ValueError('register and read back archive before clearing')
 if doc.get('documentId')!=workspace['report_slot_doc_id']:raise ValueError('wrong report slot')
 match=doc.get('namedRanges',{}).get('retro-report/'+report_id,{})
 if len(match.get('namedRanges',[]))!=1:raise ValueError('report marker mismatch')
 end=max(x.get('endIndex',0) for x in doc['body']['content'])-1
 if not 1<end<=8192:raise ValueError('unexpected report size')
 marker=match['namedRanges'][0]['namedRangeId']
 return {'documentId':doc['documentId'],'body':{'writeControl':{'requiredRevisionId':doc['revisionId']},'requests':[
  {'deleteNamedRange':{'namedRangeId':marker}},
  {'deleteContentRange':{'range':{'startIndex':1,'endIndex':end}}}]}}

def cursor_plan(workspace,doc,state):
 if doc.get('documentId') not in workspace['retro_cursor_doc_ids']:raise ValueError('wrong fixed checkpoint')
 if len(state.get('pagination_token',''))>512:raise ValueError('opaque token too long; stop collection, never truncate')
 ids=state.get('stored_post_ids',[])
 if len(ids)>20 or any(not isinstance(x,str) or len(x)>32 for x in ids):raise ValueError('one page of20 original post IDs')
 text=json.dumps(state,ensure_ascii=False,separators=(',',':'))
 if len(text)>3072:raise ValueError('checkpoint too long; do not split')
 end=max(x.get('endIndex',0) for x in doc['body']['content'])-1
 if not 1<=end<=8192:raise ValueError('unexpected checkpoint size')
 edits=[] if end==1 else [{'deleteContentRange':{'range':{'startIndex':1,'endIndex':end}}}]
 edits.append({'insertText':{'location':{'index':1},'text':text}})
 return {'documentId':doc['documentId'],'body':_body({'requests':edits,'writeControl':{'requiredRevisionId':doc['revisionId']}})}
