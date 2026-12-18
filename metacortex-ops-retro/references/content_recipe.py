"""Weekly recipe contract and reproducible arithmetic; no production credentials.

Native NyxID workers consume Sheets rows. Numeric production uses the fixed
Google formulas returned by calculation_rows(), not model arithmetic. CLI is an
optional independent offline reproduction/verification, never an assumed tool.
"""
import json,math,re
from copy import deepcopy
from datetime import date,datetime,timedelta

SCHEMA='content-perf-recipe/v1'
DIMENSIONS=('pillar','hook','image_format','art_style','slot','hashtag')
ACTIONS={0:'停用',0.5:'减量',1:'保持',1.5:'加量'}
COLUMNS=('dimension','value','weight','action','basis','n','impressions','events','imp95','er','er95','evidence','note')
GROUP_LIMIT=32
POST_LIMIT=200  # one fixed recent mature window; unprocessed posts are gaps, not zero
RECIPE_BYTES=65536

def monday(day):
    d=date.fromisoformat(day[:10]) if isinstance(day,str) else day
    return d-timedelta(days=d.weekday())

def interval(count,exposure,pairs):
    if not exposure:return None,None
    rate=count/exposure;z=1.96
    half=z*math.sqrt(count+z*z/4);centre=count+z*z/2
    lo,hi=max(0,(centre-half)/exposure),(centre+half)/exposure
    n=len(pairs)
    if n>1:
        err=z*math.sqrt(n/(n-1)*sum((k-rate*d)**2 for k,d in pairs))/exposure
        lo,hi=min(lo,max(0,rate-err)),max(hi,rate+err)
    return round(rate,6),[round(lo,6),round(hi,6)]

def stats(posts):
    n=len(posts);imps=sum(p['impressions'] for p in posts);events=sum(p['events'] for p in posts)
    _,ci=interval(imps,n,[(p['impressions'],1) for p in posts])
    er,eci=interval(events,imps,[(p['events'],p['impressions']) for p in posts])
    return n,imps,events,ci,er,eci

def public_posts(receipts,tweets,now):
    """Only confirmed production publish receipts; preserve missing metrics."""
    now=datetime.fromisoformat(now.replace('Z','+00:00'));out=[];missing=[];seen=set()
    for r in receipts:
        if r.get('run_mode')!='production' or r.get('state')!='done:published':continue
        match=re.fullmatch(r'https://(?:www\.)?(?:x|twitter)\.com/([A-Za-z0-9_]+)/status/(\d+)',r.get('publish_url',''))
        if not match or match[2] in seen:continue
        seen.add(match[2])
        try:
            at=datetime.fromisoformat(r['published_at'].replace('Z','+00:00'))
            age=(now-at).total_seconds()/86400
        except (KeyError,TypeError,ValueError):
            missing.append(match[2]);continue
        if not 3<=age<=30:continue
        if len(out)+len(missing)>=POST_LIMIT:missing.append(match[2]);continue
        pm=tweets.get(match[2],{}).get('public_metrics',{})
        keys=('impression_count','like_count','retweet_count','reply_count','quote_count','bookmark_count')
        if any(type(pm.get(k)) is not int or pm[k]<0 for k in keys):missing.append(match[2]);continue
        attrs=r.get('actual',{})
        p=dict(post_id=match[2],impressions=pm['impression_count'],events=sum(pm[k] for k in keys[1:]),published_at=r['published_at'],source=r['publish_url'])
        p.update({d:attrs.get(d,'unknown') for d in DIMENSIONS});out.append(p)
    return out,missing

def compute(week,account,as_of,posts,*,missing=(),peers=()):
    """Own groups vs the rest; absent attributes never inferred from body/media."""
    rows=[]
    for dim in DIMENSIONS:
        values=sorted({p.get(dim,'unknown') for p in posts}|{p['value'] for p in peers if p.get('dimension')==dim})
        for value in values:
            if len(rows)==GROUP_LIMIT:break
            selected=[p for p in posts if p.get(dim,'unknown')==value];rest=[p for p in posts if p.get(dim,'unknown') not in (value,'unknown','n/a')]
            n,imp,ev,ci,er,eci=stats(selected);on,oi,oe,oci,oer,oeci=stats(rest);weight,basis=1,'neutral'
            if value in ('unknown','n/a'):basis='missing'
            elif not missing and n>=5 and on>=5 and imp>0 and oi>0 and all(p.get(dim,'unknown')!='unknown' for p in posts):
                signs=set()
                for a,b in [(ci,oci),(eci,oeci)]:
                    if a[0]>b[1]:signs.add(1.5)
                    if a[1]<b[0]:signs.add(0.5)
                if len(signs)==1:weight,basis=signs.pop(),'own'
                elif len(signs)>1:basis='conflict'
            if basis=='neutral':
                # Only explicit observed peer properties; no media -> art-style inference.
                hints=[p for p in peers if p.get('dimension')==dim and p.get('value')==value and p.get('mature_n',0)>=5 and p.get('lift',0)>1 and p.get('er',-1)>=p.get('median_er',float('inf')) and p.get('observed') is True and p.get('source')]
                if hints:weight,basis=1.5,'peer'
            if value=='title_card':weight,basis=0,'excluded'
            rows.append([dim,value,weight,ACTIONS[weight],basis,n,imp,ev,ci,er,eci,'own_vs_rest' if basis=='own' else ('peer_links' if basis=='peer' else 'insufficient_or_overlap'),''])
    return dict(schema=SCHEMA,week=str(monday(week)),through=str(monday(week)+timedelta(days=6)),account=account,as_of=as_of,explore=0.2,groups=rows,gaps=list(missing))

def sheet_rows(recipe):
    """Fixed A2:M36: envelope, blank, then <=32 grouped index rows."""
    r=recipe
    rows=[[r['schema'],r['week'],r['through'],r['account'],r['as_of'],str(r['explore'])],['']*13]
    rows += [[json.dumps(v,ensure_ascii=False,separators=(',',':')) if isinstance(v,(list,dict)) else ('' if v is None else str(v)) for v in row] for row in r['groups']]
    rows += [['']*13 for _ in range(35-len(rows))]
    if len(json.dumps({'values':rows,'majorDimension':'ROWS'},ensure_ascii=True).encode())>RECIPE_BYTES:raise ValueError('recipe request exceeds platform64KiB; simplify groups, never split to evade bounds')
    return rows

def read_recipe(response,*,today,account):
    if not isinstance(response,dict) or response.get('truncated') or response.get('ref'):raise ValueError('incomplete recipe')
    rows=response.get('values',[])
    if not rows or len(rows)>35 or len(rows[0])!=6:raise ValueError('recipe envelope missing')
    schema,week,through,actual,as_of,explore=rows[0]
    if (schema!=SCHEMA or week!=str(monday(today)) or through!=str(monday(today)+timedelta(days=6)) or actual!=account or float(explore)!=0.2):raise ValueError('stale/wrong recipe')
    if datetime.fromisoformat(as_of.replace('Z','+00:00')).date()>date.fromisoformat(today[:10]):raise ValueError('future recipe')
    groups=[];seen=set()
    for row in rows[2:]:
        if not row or not any(row):continue
        row=row+['']*(13-len(row))
        if len(row)!=13 or row[0] not in DIMENSIONS or not isinstance(row[1],str) or len(row[1])>48:raise ValueError('bad recipe group')
        row[2]=float(row[2])
        if row[2] not in ACTIONS or row[3]!=ACTIONS[row[2]] or row[4] not in ('own','peer','neutral','missing','excluded','conflict'):raise ValueError('bad weight/basis')
        if row[2]==0 and row[0]=='pillar':raise ValueError('recipe cannot stop pillar')
        key=tuple(row[:2])
        if key in seen:raise ValueError('duplicate group')
        seen.add(key);groups.append(row)
    return dict(schema=schema,week=week,through=through,account=actual,as_of=as_of,explore=0.2,groups=groups)

def load_recipe(call,sheet,*,today,account):
    from content_resources import RECIPE_RANGE
    try:return read_recipe(call('sheets_get_values',{'spreadsheetId':sheet,'range':RECIPE_RANGE}),today=today,account=account),None
    except Exception as e:return None,'recipe_gap:'+str(e)[:120]

def choose(recipe,candidates,*,ordinal,counts=None):
    """Deterministic deficit allocation, only within caller's legal candidates.

    Caller applies facts/quotas/windows before this function. Exploration never
    restores a forbidden/zero-weight candidate. Reuse perf on draft revisions.
    """
    if not candidates:return None
    counts=counts or {};explore=ordinal%5==0
    def weight(c):
        w=1
        for r in recipe['groups']:
            if c.get(r[0])==r[1]:w*=float(r[2])
        return w
    scored=[(c,weight(c)) for c in candidates if all(v not in ('unknown','n/a','title_card') for v in c.values())]
    scored=[(c,w) for c,w in scored if w>0]
    if not scored:return None
    total=sum(w for _,w in scored);assigned=sum(counts.values())
    def key(c):return json.dumps(c,ensure_ascii=False,sort_keys=True,separators=(',',':'))
    if explore:choice=min(scored,key=lambda cw:(counts.get(key(cw[0]),0),key(cw[0])))[0]
    else:choice=max(scored,key=lambda cw:((assigned+1)*cw[1]/total-counts.get(key(cw[0]),0),-counts.get(key(cw[0]),0),key(cw[0])))[0]
    return dict(week=recipe['week'],mode='explore' if explore else 'weighted',**choice)

# Spreadsheet production path: each group row A=dimension, B=value is filled
# from actual labels; all arithmetic is performed by Google, not an LLM.
# Raw performance columns are fixed by PERFORMANCE_COLUMNS in resource source.
def calculation_rows():
    """Fixed formulas for n/imps/events and conservative Poisson intervals.

    The production intervals are widened with post dispersion by SUMPRODUCT.
    No numerical outcome is computed or copied by the model.
    """
    rows=[]
    for r in range(2,34):
        attr=f'INDEX(\'Performance\'!$C$2:$H$201,0,MATCH(A{r},\'Performance\'!$C$1:$H$1,0))'
        imp="IFERROR(VALUE('Performance'!$I$2:$I$201),0)";ev="IFERROR(VALUE('Performance'!$J$2:$J$201),0)"
        mask=f'({attr}=B{r})';other=f'({attr}<>B{r})*({attr}<>"unknown")*({attr}<>"")'
        fs=[]
        for filt in (mask,other):
            n=f'SUMPRODUCT(--({filt}))';iv=f'SUMPRODUCT({filt},{imp})';events=f'SUMPRODUCT({filt},{ev})'
            fs.extend([f'=IFERROR({n},0)',f'=IFERROR({iv},0)',f'=IFERROR({events},0)'])
        # CDE are own, FGH are others. I:P are intervals, Q:T counts/means/ER.
        for n,v,e,filt in [(f'C{r}',f'D{r}',f'E{r}',mask),(f'F{r}',f'G{r}',f'H{r}',other)]:
            for count,exposure,data in [(v,n,imp),(e,v,ev)]:
                den='1' if exposure==n else imp
                variance=f'SUMPRODUCT({filt},({data}-{count}/{exposure}*{den})^2)'
                spread=f'1.96*SQRT({n}/MAX(1,{n}-1)*{variance})/{exposure}'
                lo=f'MAX(0,({count}+1.96^2/2-1.96*SQRT({count}+1.96^2/4))/{exposure})'
                hi=f'({count}+1.96^2/2+1.96*SQRT({count}+1.96^2/4))/{exposure}'
                fs.extend([f'=IFERROR(MIN({lo},MAX(0,{count}/{exposure}-{spread})),"")',f'=IFERROR(MAX({hi},{count}/{exposure}+{spread}),"")'])
        # I/J imp own; K/L ER own; M/N imp others; O/P ER others.
        high=f'OR(I{r}>N{r},K{r}>P{r})';low=f'OR(J{r}<M{r},L{r}<O{r})'
        ok=f'AND(C{r}>=5,F{r}>=5,D{r}>0,G{r}>0,COUNTIF(\'Performance\'!$M$2:$M$201,"?*")=0,COUNTIF({attr},"unknown")=0)'
        fs.extend([f'=IFERROR(D{r}/C{r},"")',f'=IFERROR(E{r}/D{r},"")',f'=IF({ok},IF(AND({high},NOT({low})),1.5,IF(AND({low},NOT({high})),0.5,1)),1)',f'=IF({ok},IF(AND({high},{low}),"conflict",IF(OR({high},{low}),"own","neutral")),"neutral")'])
        rows.append(['','']+fs)
    return rows

if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser();p.add_argument('input');p.add_argument('--output',required=True);a=p.parse_args()
    x=json.load(open(a.input));result=compute(**x);open(a.output,'w').write(json.dumps(result,ensure_ascii=False,indent=2)+'\n')


def producer_write_plan(range_name,values):
    """Chunk using the same exact A1 paths placed in producer operations."""
    from content_resources import range_table,recipe_write_ranges
    v=range_table()[range_name];width=v['endColumnIndex']-v['startColumnIndex'];height=v['endRowIndex']-v['startRowIndex']
    if len(values)>height or any(len(row)>width for row in values):raise ValueError('recipe write spills fixed page')
    rows=[list(row)+['']*(width-len(row)) for row in values]+[['']*width for _ in range(height-len(values))]
    if any(not isinstance(cell,str) or len(cell)>128 for row in rows for cell in row):raise ValueError('producer index cell exceeds128 scalars; simplify once, do not chunk a field')
    plan=[]
    for a1,spec in recipe_write_ranges().items():
        if spec['tab']!=v['tab'] or spec['startColumnIndex']!=v['startColumnIndex'] or spec['endColumnIndex']!=v['endColumnIndex']:continue
        a=spec['startRowIndex']-v['startRowIndex'];z=spec['endRowIndex']-v['startRowIndex']
        body={'values':rows[a:z],'majorDimension':'ROWS'}
        if len(json.dumps(body,ensure_ascii=True).encode())>65536:raise ValueError('producer body exceeds64KiB')
        plan.append(dict(range=a1,valueInputOption='RAW',**body))
    return plan


def producer_rules(sheet_id):
    """Exact native rules for the content-sheet fragment of retro selection.

    Existing metrics/report destinations are merged by owner using their own
    actual IDs; no all_operations or wildcard file grants may be introduced.
    """
    from content_resources import recipe_write_ranges,RECIPE_RANGE,PERFORMANCE_RANGE,RECIPE_CALC_RANGE,RECIPE_KEYS_RANGE,EVENTS_RANGE,ARCHIVE_RANGE
    exact=lambda x:{'type':'exact','value':x}
    reads=[RECIPE_RANGE,PERFORMANCE_RANGE,RECIPE_CALC_RANGE,RECIPE_KEYS_RANGE,EVENTS_RANGE,ARCHIVE_RANGE]
    # Six read names leave capacity for existing metric/report ranges. Writes94
    # remain bound to this one Sheet; Google write receipts and one final
    # named-range readback verify chunks without94 extra GET path grants.
    assert len(reads)<=100
    path=lambda values:{'spreadsheetId':exact(sheet_id),'range':{'type':'one_of','values':values}}
    return {'sheets_get_values':{'path':path(reads),'query':{}},
            'sheets_update_values':{'path':path(list(recipe_write_ranges())),
                'query':{'valueInputOption':{'required':True,'rule':exact('RAW')}},
                'body':{'type':'object','required':['values','majorDimension'],'properties':{
                    'values':{'type':'array','max_items':5,'items':{'type':'array','max_items':13,'items':{'type':'string','max_length':128}}},
                    'majorDimension':exact('ROWS')}}}}


def producer_x_rules(account_id,peer_ids=()):
    """Public catalog path is get_user_tweets, not nonexistent GET/tweets.

    Owner resolves this operation name to the actual service endpoint ID. Only
    the already verified account timeline may be read; post IDs are filtered
    to the publisher's real receipts by public_posts(). Peer priors read only the same profile's explicitly resolved peer IDs.
    """
    if not isinstance(account_id,str) or not re.fullmatch(r'[0-9]{1,32}',account_id):raise ValueError('original verified numeric X account ID required')
    ids=list(dict.fromkeys([account_id]+list(peer_ids)))
    if len(ids)>100 or not all(isinstance(v,str) and re.fullmatch(r'[0-9]{1,32}',v) for v in ids):raise ValueError('native100 verified numeric account IDs required')
    return {'get_user_tweets':{'path':{'id':{'type':'one_of','values':ids}},'query':{
        'max_results':{'required':True,'rule':{'type':'exact','value':'100'}},
        'tweet.fields':{'required':True,'rule':{'type':'exact','value':'public_metrics,created_at'}},
        'pagination_token':{'required':False,'rule':{'type':'max_length','value':512}}}}}
