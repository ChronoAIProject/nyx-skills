"""Business-derived limits for one X draft, one daily period and index rows.

All lengths count Unicode scalars. Native Docs positions count UTF-16 units.
Worst JSON escaping uses 6 bytes/scalar, not the usual 3 bytes/Chinese character.
Bounds belong beside the generator; never add metadata fields to native InputRules.
"""
HEADER='状态以工作单为准\n'
WRITER_PARTS={'prose':1200,'sources':1800,'brief':500,'image_link':512}
WRITER_TEXT_MAX=4096
DAILY_PARTS={'计划与实际':384,'已发链接':1152,'未发原因':768,'差异':512}
DAILY_TEXT_MAX=3072
SLOT_INDEX_MAX=1+len(HEADER.encode('utf-16-le'))//2+2*WRITER_TEXT_MAX+1
# A single post draft, not an article store: prose1200 + up to5 sources*360
# (URL<=256 + relevance<=100 + separators4) + image brief500 + asset URL512
# + section labels/newlines<=64 =4076, rounded to4096. Platform X's own final
# post limit is still checked separately; this is a draft envelope, not a claim
# that every account can publish1200 characters. Do not split posts to evade it.
LIMITS={
 'writer_document':{'max_length':WRITER_TEXT_MAX,'basis':'单条X稿：正文1200+5条来源×360+图意500+配图URL512+标题分隔64=4076，余量至4096；发布仍核平台正文限制'},
 'daily_period':{'max_length':DAILY_TEXT_MAX,'basis':'一期四项：计划实际384+最多12链接×96+最多12未发原因×64+差异512+标题窗口128=2944，余量至3072；超量按日合计并引用索引，不拆多次写'},
 'state_cell':{'max_length':768,'basis':'状态索引单格：doc_id≤128+revisionId≤256+drive_version≤20+JSON键约80=484；媒体/事件/绑定引用留至768；两格一行，不存正文'},
 'index_cell':{'max_length':512,'basis':'追加索引单格：短建议≤400+问题编号/元数据≤112；draft_ref的128+256+20+JSON约80=484；完整回执在媒体页，事件仅引用；最多18格一行'},
 'revision_id':{'max_length':256,'basis':'Google opaque requiredRevisionId专用控制令牌预算256；不可截断，超长停下核对契约，不借它存正文'},
 'named_range_id':{'max_length':128,'basis':'Google opaque namedRangeId控制标识预算128；每稿至多一个发布占位，异常多占位保留槽待核对，不拆清理'},
 'intent_name':{'max_length':160,'basis':'publish-intent/15+work_id64+/r及轮次12+/及claim_token65=156，余量至160'},
 'file_name':{'max_length':160,'basis':'社媒运营｜稿件｜前缀约10+work_id64+分隔2+短标题80=156，余量至160；空槽名更短'},
}

def _length(value,limit,label):
    if not isinstance(value,str) or len(value)>limit:raise ValueError(label+' exceeds content contract; simplify before one rewrite, never split or truncate')
    return value


def writer_text(prose,sources,brief,image_link=''):
    from content_output import human_values
    human_values((prose,sources,brief,image_link))
    for key,val in zip(WRITER_PARTS,(prose,sources,brief,image_link)):_length(val,WRITER_PARTS[key],key)
    import re
    if any(len(url)>256 for url in re.findall(r'https?://[^\s]+',sources)):raise ValueError('source URL exceeds compact reference contract; use canonical URL, never truncate')
    lines=[line for line in sources.splitlines() if line.strip()]
    if len(lines)>5 or any(len(line)>360 for line in lines):raise ValueError('at most five compact source references, each <=360; simplify, never chunk')
    result='正文\n'+prose+'\n来源\n'+sources+'\n图意\n'+brief+'\n配图链接\n'+image_link+'\n'
    return _length(result,WRITER_TEXT_MAX,'writer document')


def daily_text(sections):
    from content_output import human_values
    human_values(sections)
    if set(sections)!=set(DAILY_PARTS):raise ValueError('daily report needs exactly the four business sections')
    result='内容日报\n'+''.join(k+'\n'+_length(sections[k],v,k)+'\n' for k,v in DAILY_PARTS.items())
    return _length(result,DAILY_TEXT_MAX,'daily period')


def validate_call(role,tool,args):
    """Enforce business form before any mutation; no truncation or chunk fallback."""
    from content_output import human_values
    if tool in ('sheets_update_values','sheets_append_values'):
        human_values(args.get('values',[]))
        key='state_cell' if tool=='sheets_update_values' else 'index_cell'
        rows=args.get('values',[]);cols=2 if tool=='sheets_update_values' else 18
        if len(rows)!=1 or not rows[0] or len(rows[0])>cols:raise ValueError('one bounded index row required')
        for cell in rows[0]:_length(cell,LIMITS[key]['max_length'],key)
    elif tool in ('drive_update_file','drive_copy_file'):
        human_values(args.get('name'))
        _length(args.get('name'),LIMITS['file_name']['max_length'],'file name')
    elif tool=='docs_batch_update_document':
        req=args.get('requests',[])
        _length(args.get('writeControl',{}).get('requiredRevisionId'),LIMITS['revision_id']['max_length'],'revision token')
        if not req or len(req)>(1 if role=='publisher' else 2):raise ValueError('only the actual one/two edit steps are allowed')
        if any(len(r)!=1 for r in req):raise ValueError('one edit action per request item')
        if sum('insertText' in r for r in req)>1:raise ValueError('single complete draft/report insert; never chunk')
        for edit in req:
            if 'insertText' in edit:
                row=edit['insertText']
                human_values(row['text'])
                limit=DAILY_TEXT_MAX if role=='ledger' else WRITER_TEXT_MAX
                _length(row['text'],limit,'daily period' if role=='ledger' else 'writer document')
                index=row.get('location',{}).get('index')
                if type(index) is not int or not 1<=index<=SLOT_INDEX_MAX or (role=='ledger' and index!=1):raise ValueError('position outside actual edit contract')
            if 'deleteContentRange' in edit:
                r=edit['deleteContentRange']['range']
                if any(type(r.get(k)) is not int or not 1<=r[k]<=SLOT_INDEX_MAX for k in ('startIndex','endIndex')):raise ValueError('slot position exceeds content contract')
            if 'deleteNamedRange' in edit:_length(edit['deleteNamedRange']['namedRangeId'],LIMITS['named_range_id']['max_length'],'named-range token')
            if 'createNamedRange' in edit:_length(edit['createNamedRange']['name'],LIMITS['intent_name']['max_length'],'publish intent name')
