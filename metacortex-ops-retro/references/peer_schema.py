# coding: utf-8
"""Additive, role-owned peer tables in the SAME second-generation metrics file.

No source tweet body is stored. Numeric columns preserve original tool values;
all medians, rates, lift and eligibility are fixed Google formulas.
"""
PEER_COLUMNS=('account_id','post_id','published_at','pillar','hook','image_format','art_style','slot','hashtag','impressions','like_count','retweet_count','reply_count','quote_count','bookmark_count','source','page_ref','gap')
PEER_STATS=('account_id','dimension','value','mature_n','group_n','account_median_views','account_median_er','group_median_views','group_median_er','lift','eligible','weight','evidence','gap','raw_mature_n','batch_id')
DIMENSIONS=('pillar','hook','image_format','art_style','slot','hashtag')
def peer_row(account_id,post,labels,page_ref):
 # IDs/numeric metrics are direct original return values; semantic labels
 # are analyst observations. No source body or opaque pagination token saved.
 if not isinstance(account_id,str) or not isinstance(post['id'],str):raise ValueError('original string IDs required')
 values={k:'' for k in PEER_COLUMNS};metrics=post.get('public_metrics',{});missing=[]
 values.update(account_id=account_id,post_id=post['id'],published_at=post.get('created_at',''),source='https://x.com/i/status/'+post['id'],page_ref=page_ref)
 for field,key in [('impressions','impression_count')]+[(k,k) for k in ('like_count','retweet_count','reply_count','quote_count','bookmark_count')]:
  if key not in metrics:missing.append(key)
  else:values[field]=str(metrics[key])
 for key in DIMENSIONS:values[key]=labels.get(key,'unknown')
 if not values['published_at']:missing.append('created_at')
 values['gap']=','.join(missing)
 row=[values[k] for k in PEER_COLUMNS]
 if any(not isinstance(v,str) or len(v)>192 for v in row):raise ValueError('short index contract; never truncate IDs')
 return row

def peer_append(workspace,rows):
 if not 1<=len(rows)<=3 or any(len(r)!=len(PEER_COLUMNS) for r in rows):raise ValueError('three18-column rows per append')
 if any(not isinstance(v,str) or len(v)>192 for row in rows for v in row):raise ValueError('short index contract')
 return {'spreadsheetId':workspace['metrics_id'],'range':'RetroXBench','valueInputOption':'RAW','insertDataOption':'INSERT_ROWS','majorDimension':'ROWS','values':rows}
def letter(i):
 s=''
 while i>=0:s=chr(65+i%26)+s;i=i//26-1
 return s
def column(name):
 c=letter(PEER_COLUMNS.index(name));return 'XBench!$'+c+'$2:$'+c

def formulas():
 acc=column('account_id');pub=column('published_at');page=column('page_ref');gap=column('gap');view='IFERROR(VALUE('+column('impressions')+'),0)'
 pubnum='IFERROR(DATEVALUE(LEFT('+pub+',10))+TIMEVALUE(MID('+pub+',12,8)),0)'
 asof='(DATEVALUE(LEFT($Z$2,10))+IFERROR(TIMEVALUE(MID($Z$2,12,8)),0))'
 mature='('+pubnum+'>='+asof+'-30)*('+pubnum+'<='+asof+'-3)'
 cycle='REGEXMATCH('+page+',"^"&$Z$1&":peer:")'
 completed='IFERROR(MATCH('+acc+',$Z$5:$Z,0),0)>0'
 valid='('+cycle+')*('+gap+'="")*('+view+'>0)*('+mature+')*('+completed+')'
 events='+'.join('IFERROR(VALUE('+column(k)+'),0)' for k in ('like_count','retweet_count','reply_count','quote_count','bookmark_count'))
 er='IFERROR(('+events+')/'+view+',0)'
 classified_gap='ARRAYFORMULA(IF('+completed+','+gap+',"coverage-pending"))'
 stacks=[]
 for dim in DIMENSIONS:
  stacks.append('{'+acc+',ARRAYFORMULA(IF('+acc+'<>"","'+dim+'","")),'+column(dim)+','+page+','+classified_gap+'}')
 sql="select Col1,Col2,Col3 where Col1 is not null and Col3 is not null and Col3 <> 'unknown' and Col4 starts with '"
 groups='=IF($Z$1="","",IFERROR(SORT(UNIQUE(QUERY({'+(';'.join(stacks))+'},"'+sql+'"&$Z$1&":peer:\' and Col5 is null",0)),1,TRUE,2,TRUE,3,TRUE),""))'
 # SWITCH scalarizes range alternatives inside MAP in Google Sheets.
 # Select each dimension with array comparisons before FILTER instead.
 attr='('+ '+'.join('(dm="'+dim+'")*('+column(dim)+'=label)' for dim in DIMENSIONS)+')'
 mine='('+acc+'=ac)*('+valid+')';group=mine+'*'+attr
 def amap(expr,grouped=False):
  args='A2:A,B2:B,C2:C,LAMBDA(ac,dm,label,' if grouped else 'A2:A,LAMBDA(ac,'
  return '=MAP('+args+'IF(ac="","",IFERROR('+expr+',""))))'
 fs=[groups,'','',amap('SUMPRODUCT('+mine+')'),amap('SUMPRODUCT('+group+')',True),amap('MEDIAN(FILTER('+view+','+mine+'))'),amap('MEDIAN(FILTER('+er+','+mine+'))'),amap('MEDIAN(FILTER('+view+','+group+'))',True),amap('MEDIAN(FILTER('+er+','+group+'))',True)]
 fs += ['=MAP(A2:A,F2:F,H2:H,LAMBDA(ac,baseline,groupvalue,IF(ac="","",IFERROR(groupvalue/baseline,""))))',
 '=MAP(A2:A,D2:D,E2:E,F2:F,G2:G,I2:I,J2:J,LAMBDA(ac,n,gn,baseline,er,ger,lift,IF(ac="","",AND(n>=5,gn>=5,baseline>0,lift>1,ger>=er))))',
 '=MAP(A2:A,K2:K,LAMBDA(ac,eligible,IF(ac="","",IF(eligible,1.5,1))))',
 amap('INDEX(FILTER('+column('source')+','+group+'),1)',True),
 '=MAP(A2:A,D2:D,E2:E,LAMBDA(ac,n,gn,IF(ac="","",IF(n<5,"mature sample below5",IF(gn<5,"group sample below5","")))))',
 amap('SUMPRODUCT(('+acc+'=ac)*('+cycle+')*('+mature+'))'),
 '=MAP(A2:A,LAMBDA(ac,IF(ac="","",$Z$1)))']
 def last(values,*conditions):
  # FILTER is array-native; LOOKUP(2,1/condition,range) implicitly intersected
  # arrays in the served Google Sheets runtime and selected the wrong row.
  filtered='FILTER('+values+','+','.join(conditions)+')'
  return '=IFERROR(INDEX('+filtered+',ROWS('+filtered+'),1),"")'
 state=[[last("'收数记录'!A2:A", "'收数记录'!C2:C=\"peer:complete\"", "('收数记录'!D2:D=\"ok\")+('收数记录'!D2:D=\"with-gaps\")")],
 [last("'收数记录'!E2:E", "'收数记录'!A2:A=Z1", "'收数记录'!C2:C=\"peer:complete\"")],
 [last("'收数记录'!H2:H", "'收数记录'!C2:C=\"peer:page\"")],[''],
 ['=IFERROR(FILTER(\'收数记录\'!H2:H,\'收数记录\'!A2:A=Z1,\'收数记录\'!C2:C="peer:account-complete",\'收数记录\'!D2:D="ok"),"")']]

 current='=IF($Z$3="","",IFERROR(FILTER(XBench!A2:R,XBench!Q2:Q=$Z$3),""))'
 return fs,state,current

def extension():
 fs,state,current=formulas()
 return {'spec_version':1,'extends':'retro-metrics.json','same_file_name':'经营分析｜指标表','add_only':True,
 'tabs':[{'title':'XBench','rows':[list(PEER_COLUMNS)],'frozen_rows':1,'grid_properties':{'rowCount':1000,'columnCount':26}},
 {'title':'XBenchCalc','rows':[list(PEER_STATS),fs],'frozen_rows':1,'grid_properties':{'rowCount':1000,'columnCount':45}}],
 'extra_cells':[{'tab':'XBenchCalc','startRowIndex':0,'startColumnIndex':25,'rows':state},
 {'tab':'XBenchCalc','startRowIndex':0,'startColumnIndex':27,'rows':[list(PEER_COLUMNS),[current]]}],
 'named_ranges':[{'name':'RetroXBench','tab':'XBench','startRowIndex':0,'startColumnIndex':0,'endColumnIndex':18},
 {'name':'RetroXBenchStats','tab':'XBenchCalc','startRowIndex':0,'startColumnIndex':0,'endColumnIndex':16},
 {'name':'RetroXBenchState','tab':'XBenchCalc','startRowIndex':0,'startColumnIndex':25,'endColumnIndex':26},
 {'name':'RetroXBenchCurrent','tab':'XBenchCalc','startRowIndex':0,'startColumnIndex':27,'endColumnIndex':45}]}

def owner_requests(existing_sheets, existing_names=()):
 """Owner-only initialization requests; fixed formulas, no original-data edits.

 existing_sheets maps titles to actual sheetId. Existing peer headers must be
 verified separately before refreshing these owned calculation cells.
 """
 spec=extension();ids=dict(existing_sheets);used=set(ids.values());requests=[]
 def cell(value):
  if value=='':return {}
  if isinstance(value,str) and value.startswith('='):return {'userEnteredValue':{'formulaValue':value}}
  return {'userEnteredValue':{'stringValue':str(value)}}
 for tab in spec['tabs']:
  title=tab['title']
  if title not in ids:
   value=0
   while value in used:value+=1
   ids[title]=value;used.add(value)
   requests.append({'addSheet':{'properties':{'sheetId':value,'title':title,'gridProperties':{'rowCount':1000,'columnCount':tab['grid_properties']['columnCount'],'frozenRowCount':1}}}})
  else:
   requests.append({'updateSheetProperties':{'properties':{'sheetId':ids[title],'gridProperties':{'columnCount':tab['grid_properties']['columnCount']}},'fields':'gridProperties.columnCount'}})
  for i,row in enumerate(tab['rows']):
   requests.append({'updateCells':{'start':{'sheetId':ids[title],'rowIndex':i,'columnIndex':0},'rows':[{'values':[cell(v) for v in row]}],'fields':'userEnteredValue'}})
 for block in spec['extra_cells']:
  requests.append({'updateCells':{'start':{'sheetId':ids[block['tab']],'rowIndex':block['startRowIndex'],'columnIndex':block['startColumnIndex']},'rows':[{'values':[cell(v) for v in row]} for row in block['rows']],'fields':'userEnteredValue'}})
 for named in spec['named_ranges']:
  if named['name'] in existing_names:continue
  grid={k:v for k,v in named.items() if k not in ('name','tab')};grid['sheetId']=ids[named['tab']]
  requests.append({'addNamedRange':{'namedRange':{'name':named['name'],'range':grid}}})
 return requests
