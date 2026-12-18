"""One second-generation profile and cross-role resource/column source."""
from copy import deepcopy
import json,re
PROFILE_SECTIONS=('0. 索引','1. 公司与原始资料','2. 语言与公开边界','3. 接待规则','4. 社群资料','5. 内容方向','6. 监测范围','7. 数据分析','8. 员工和日常工作','9. 开通记录与变更')
FILES={'profile':'说明｜公司档案','faq':'资料库｜FAQ 表','knowledge':'资料库｜知识索引','inspection':'资料库｜巡检记录','metrics':'经营分析｜指标表','suggestions':'运营复盘｜建议表','content':'社媒运营｜工作单'}
RESOURCES={
 'FAQ':('faq','FAQ',0,22), 'FAQIndex':('faq','FAQ_Index',0,6),'FAQSources':('faq','FAQ_Sources',0,14),'FAQPending':('faq','FAQ_Pending',0,13),
 'KnowledgeIndex':('knowledge','Knowledge',0,8),'KBInspection':('inspection','巡检',0,16),
 'BusinessResults':('metrics','结果',0,9),'BusinessSources':('metrics','来源',0,6),'BusinessDefinitions':('metrics','指标字典',0,8),
 'RetroWeekly':('metrics','周指标',0,14),'RetroRuns':('metrics','收数记录',0,8),'RetroCoverage':('metrics','覆盖',0,6),
 'RetroSuggestions':('suggestions','建议',0,18),'RetroReports':('suggestions','报告',0,12),'RetroLogs':('suggestions','日志',0,7),
}
HEADERS={
 'Knowledge':['knowledge_id','title','doc_id','document_link','state','source_refs_json','revision','updated_at'],
 '巡检':['写入时间','巡检号','阶段','触发','计划时间','开始时间','结束时间','结果','知识页改动','FAQ改动','候选处理','原始资料','简报状态','说明','原始资料清单','按时'],
 '周指标':['收数号','周','指标ID','岗位','数值','分子','分母','单位','来源范围','gap','口径','状态','复核时间','测试标记'],
 '收数记录':['收数号','周','步骤','结果','开始时间','结束时间','gap','来源'],
 '覆盖':['岗位','启用','资源键','来源范围','指标ID','说明'],
}
EDGES={
 'a':{'writer':'publisher','reader':'ops-retro','resource':'content','range':['ContentEvents','ContentArchive','ContentPerformance'],'columns':'publish receipt stage/publish_url/published_at/actual; archived work_id/archive_doc_id/final_state/publish_url; Performance A:T'},
 'b':{'writer':'ops-retro','reader':'planner/writer','resource':'content','range':['ContentRecipe'],'columns':'Recipe A2:M36 schema/week/through/account/as_of/explore; dimension/value/weight/action/basis/n/impressions/events/imp95/er/er95/evidence/note'},
 'c':{'writer':'knowledge-maintainer','reader':'planner/writer/fact-review','resource':'faq/knowledge','range':['KnowledgeIndex','FAQIndex','FAQ','FAQSources'],'columns':'Knowledge A:H title/doc_id/state/source_refs_json/revision; FAQ A:V state M=verified, source_refs J; read fixed knowledge Docs'},
 'd':{'writer':'knowledge-maintainer','reader':'ops-retro','resource':'inspection','range':['KBInspection'],'columns':'巡检 A:P; C=end,D=schedule,E planned,F start,G end,H result,P formula on_time'},
 'e':{'writer':'data-analyst','reader':'ops-retro','resource':'metrics','range':['BusinessResults'],'columns':'结果 A:I 报告编号/指标/期间/数值/单位/计算式/来源范围/缺口/回读时间; feedback RetroSuggestions A:R'},
 'f':{'writer':'owner','reader':'all-four-roles','resource':'profile','range':list(PROFILE_SECTIONS),'columns':'shared exact profile_doc_id; root AI 员工 · company; no legacy section fallback'},
}
READ_BY_ROLE={
 'planner':{'profile','faq','knowledge'},'writer':{'profile','faq','knowledge'},'fact-review':{'profile','faq','knowledge'},'reviewer':{'profile','faq','knowledge'},
 'data-analyst':{'profile','metrics','suggestions'},'knowledge-maintainer':{'profile','faq','knowledge','inspection'},
 'ops-retro':{'profile','content','metrics','suggestions','inspection','faq','knowledge'},
}
GATES=('money','irreversible-delete','outside-rules-commitment','sensitive-public-statement','platform-personal-action')

def named_ranges(file_key,sheet_ids):
 return [{'name':name,'range':{'sheetId':sheet_ids[tab],'startRowIndex':0,'endRowIndex':1000,'startColumnIndex':start,'endColumnIndex':end}}
         for name,(key,tab,start,end) in RESOURCES.items() if key==file_key]

def cross_read_rules(role,resources):
 """Read-only fields added to existing exact native Google rules."""
 keys=READ_BY_ROLE.get(role,{'profile'})
 ids=[resources[k+'_id'] for k in sorted(keys) if k!='profile' and resources.get(k+'_id')]
 ranges=[n for n,(k,*_) in RESOURCES.items() if k in keys and resources.get(k+'_id')]
 docs=[resources['profile_doc_id']]+(resources.get('knowledge_doc_ids',[]) if 'knowledge' in keys else [])
 if role=='knowledge-maintainer': docs+=resources.get('source_doc_ids',[])
 if role=='data-analyst':
  ids+=resources.get('source_sheet_ids',[]);ranges+=resources.get('source_ranges',[])
 return {'sheet_ids':list(dict.fromkeys(ids)),'ranges':list(dict.fromkeys(ranges)),'document_ids':list(dict.fromkeys(docs))}

def require_registry(registry):
 if registry.get('schema')!='company-workspace/v2' or not registry.get('profile_doc_id'):raise ValueError('one v2 profile required')
 if set(registry['sections'])!=set(PROFILE_SECTIONS):raise ValueError('v2 section names differ')
 ids=[registry[k+'_id'] for k in ('faq','knowledge','inspection','metrics','suggestions','content') if registry.get(k+'_id')]
 if len(ids)!=len(set(ids)):raise ValueError('distinct tables required, with shared metrics reused')
 return registry

def verified_faq(row):return len(row)>=14 and row[12]=='verified' and bool(row[9])
def business_results(rows,period):
 return [dict(zip(('report_id','metric','period','value','unit','formula','source','gap','readback'),r)) for r in rows if len(r)==9 and r[2]==period]

def inspection_end(values,expected_run):
 if len(values)!=15 or values[1]!=expected_run or values[2]!='end' or values[3] not in ('manual','schedule'):raise ValueError('exact15-field end required')
 if not values[5] or not values[6]:raise ValueError('real start/end required')
 return list(values)
