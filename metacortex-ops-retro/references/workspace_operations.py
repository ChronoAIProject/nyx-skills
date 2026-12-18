"""Exact Google rules for shared second-generation resources (offline helper).

Resolve operation names against each live catalog. Native InputRules allow one
rule per endpoint, so reads enumerate only fixed company IDs and literal named
ranges. Write sets bind only the producer's table IDs/ranges, never controls.
"""
from copy import deepcopy
from schema import RESOURCES,READ_BY_ROLE,cross_read_rules
EXACT=lambda x:{'type':'exact','value':x}
ONE=lambda x:{'type':'one_of','values':list(dict.fromkeys(x))}

def read_rule(ids,ranges):
 if not ids or not ranges:raise ValueError('real fixed resource bindings required')
 return {'path':{'spreadsheetId':ONE(ids),'range':ONE(ranges)},'query':{}}

def extend_reads(rules,role,content_resources,workspace):
 rules=deepcopy(rules);cross=cross_read_rules(role,workspace)
 p=rules['sheets_get_values']['path'];p['spreadsheetId']=ONE([content_resources['sheet_id']]+cross['sheet_ids']);p['range']=ONE(p['range']['values']+cross['ranges'])
 for name,key in [('docs_get_document','documentId'),('drive_get_file','fileId')]:
  if name in rules:rules[name]['path'][key]=ONE(rules[name]['path'][key]['values']+cross['document_ids'])
 return rules

def content_rules(role,content_resources,workspace):
 from content_docs import operation_inputs
 return operation_inputs(role,dict(content_resources,workspace=workspace))

def row_rule(ids,ranges,width,*,append=False,chars=256):
 # One bounded short index row: width22×256×6=33792 bytes plus JSON structure.
 # FAQ22 cells and inspection15 fields fit; content prose belongs in Docs.
 v=read_rule(ids,ranges);v['query']={'valueInputOption':{'required':True,'rule':EXACT('USER_ENTERED' if append and ranges==['KBInspection'] else 'RAW')}}
 if append:v['query']['insertDataOption']={'required':True,'rule':EXACT('INSERT_ROWS')}
 v['body']={'type':'object','required':['values'],'properties':{'values':{'type':'array','max_items':1,'items':{'type':'array','max_items':width,'items':{'type':'string','max_length':chars}}},'majorDimension':EXACT('ROWS')}}
 return v

def supporting_rules(role,workspace):
 cross=cross_read_rules(role,workspace);rules={'sheets_get_values':read_rule(cross['sheet_ids'],cross['ranges'])}
 docs=cross['document_ids']
 if docs:rules['docs_get_document']={'path':{'documentId':ONE(docs)},'query':{'fields':{'required':True,'rule':ONE(['documentId,revisionId,body(content),namedRanges','documentId,revisionId,body(content(endIndex))'])},'suggestionsViewMode':{'required':True,'rule':EXACT('SUGGESTIONS_INLINE')}}}
 if role=='knowledge-maintainer':
  rules['sheets_append_values']=row_rule([workspace['inspection_id']],['KBInspection'],15,append=True)
  # The FAQ/Knowledge producer uses updates at fixed per-row ranges supplied
  # by owner. Each allowed row path maps exactly to its true columns.
  faq_ranges=["FAQ!A%d:V%d"%(i,i) for i in range(2,34)]
  index_ranges=["FAQ_Index!A%d:F%d"%(i,i) for i in range(2,34)]
  knowledge_ranges=["Knowledge!A%d:H%d"%(i,i) for i in range(2,6)]
  rules['sheets_update_values']=row_rule([workspace['faq_id'],workspace['knowledge_id']],faq_ranges+index_ranges+knowledge_ranges,22)
  ids=workspace['knowledge_doc_ids'];position={'type':'integer','minimum':1,'maximum':8192}
  props={'insertText':{'type':'object','required':['location','text'],'properties':{'location':{'type':'object','required':['index'],'properties':{'index':position}},'text':{'type':'string','max_length':3072}}},'deleteContentRange':{'type':'object','required':['range'],'properties':{'range':{'type':'object','required':['startIndex','endIndex'],'properties':{'startIndex':position,'endIndex':position}}}}}
  rules['docs_batch_update_document']={'path':{'documentId':ONE(ids)},'query':{},'body':{'type':'object','required':['requests','writeControl'],'properties':{'requests':{'type':'array','max_items':2,'items':{'type':'object','properties':props}},'writeControl':{'type':'object','required':['requiredRevisionId'],'properties':{'requiredRevisionId':{'type':'string','max_length':256}}}}}}
 elif role=='data-analyst':
  rules['sheets_append_values']=row_rule([workspace['metrics_id']],['BusinessResults','BusinessSources'],9,append=True)
 elif role=='ops-retro':
  # Recipe producer keeps its own exact94-row-path rules, plus short report
  # append endpoints. No mutation of BusinessResults, Gate or schedule data.
  from content_recipe import producer_rules
  if workspace.get('content_id'):
   recipe=producer_rules(workspace['content_id']);rules['sheets_update_values']=recipe['sheets_update_values']
   rules['sheets_get_values']['path']['spreadsheetId']=ONE(cross['sheet_ids']+[workspace['content_id']])
   rules['sheets_get_values']['path']['range']=ONE(cross['ranges']+recipe['sheets_get_values']['path']['range']['values'])
  rules['sheets_append_values']=row_rule([workspace['metrics_id'],workspace['suggestions_id']],['RetroWeekly','RetroRuns','RetroSuggestions','RetroReports','RetroLogs'],18,append=True)
 if role=='ops-retro':
  extra=['RetroXBench','RetroXBenchStats','RetroXBenchState','RetroXBenchCurrent']
  rules['sheets_get_values']['path']['range']=ONE(rules['sheets_get_values']['path']['range']['values']+extra)
  rules['sheets_get_values']['query']['valueRenderOption']={'required':False,'rule':EXACT('UNFORMATTED_VALUE')}
  # Three short records at once:18×192×3×6=62208 bytes, plus JSON <65536.
  # Every cell is an index: URL<=128, metric/range/period<=128, one-sentence
  # suggestion<=192; the complete report/conditions live in its linked Doc.
  rules['sheets_append_values']=row_rule([workspace['metrics_id'],workspace['suggestions_id']],['RetroWeekly','RetroRuns','RetroSuggestions','RetroReports','RetroLogs','RetroXBench'],18,append=True,chars=192)
  rules['sheets_append_values']['body']['properties']['values']['max_items']=3
  report=workspace['report_slot_doc_id'];cursors=workspace.get('retro_cursor_doc_ids',[])
  readable=docs+[report]+cursors
  rules['docs_get_document']={'path':{'documentId':ONE(readable)},'query':{'fields':{'required':True,'rule':ONE(['documentId,revisionId,body(content),namedRanges','revisionId,namedRanges','revisionId,body(content(endIndex))'])},'suggestionsViewMode':{'required':True,'rule':EXACT('SUGGESTIONS_INLINE')}}}
  # One report:summary640+11 role findings×64+3 improvements×256+sources512
  # +gaps320+headings128=3072 characters. Cursor state is bounded to one peer
  # per Doc:pagination512+20 IDs×32+request refs512+context512<3072.
  pos={'type':'integer','minimum':1,'maximum':8192}
  text=lambda n:{'type':'string','max_length':n}
  obj=lambda p,required=None:{'type':'object','properties':p,'required':list(p) if required is None else required}
  edits={'insertText':obj({'location':obj({'index':EXACT(1)}),'text':text(3072)}),
   'deleteContentRange':obj({'range':obj({'startIndex':pos,'endIndex':pos})}),
   'createNamedRange':obj({'name':text(160),'range':EXACT({'startIndex':1,'endIndex':2})}),
   'deleteNamedRange':obj({'namedRangeId':text(128)})}
  rules['docs_batch_update_document']={'path':{'documentId':ONE([report]+cursors)},'query':{},'body':obj({'requests':{'type':'array','max_items':2,'items':obj(edits,[])},'writeControl':obj({'requiredRevisionId':text(256)})})}
  rules['drive_get_file']={'path':{'fileId':EXACT(report)},'query':{'fields':{'required':True,'rule':EXACT('id,version,modifiedTime')}}}
  # name160=report prefix12+period24+business title<=120+separators4.
  # Only this role's fixed report slot may be copied to its fixed archive.
  rules['drive_copy_file']={'path':{'fileId':EXACT(report)},'query':{'fields':{'required':True,'rule':EXACT('id,name,parents,webViewLink')}},'body':obj({'name':text(160),'parents':EXACT([workspace['report_archive_folder_id']])})}
 for rule in rules.values():
  for v in rule['path'].values():
   if v['type']=='one_of' and len(v['values'])>100:raise ValueError('native100 values exceeded')
 return rules

def x_rules(account_id,peer_ids=()):
 from content_recipe import producer_x_rules
 rules=producer_x_rules(account_id,peer_ids)
 # Own collection uses at most100 results; one peer page is20 posts. The
 # Google append contract stores three short rows per request, not tweets.
 rules['get_user_tweets']['query']['max_results']['rule']=ONE(['20','100'])
 return rules
