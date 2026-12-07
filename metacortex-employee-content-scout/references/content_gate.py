"""One source for root-visible role routing and observable due-work failures.

No hidden model reasoning can be inferred from a completed empty reply. This
adapter makes every *due* gate failure explicit without mutating a foreign row.
"""
import json
from datetime import datetime,timezone
from content_state import ROUTES
from content_resources import EVENTS_RANGE


def role_gate_markdown(role):
    routes=[]
    for mode in ('full','lite'):
        states=[s for s,(r,_) in ROUTES[mode].items() if r==role]
        if role=='ledger':states=['done:published','done:rehearsal','done:skipped','blocked','unknown']
        if states:routes.append(('完整' if mode=='full' else '精简')+'：'+','.join(states))
    return ('本岗='+role+'；E列路由：'+'；'.join(routes)+'。G/H是历史认领者；I/J空或到期不匹配G/H。'
            '轮到本岗先加载资料，其他门禁受阻须追加并读回ContentEvents的failed实际原因，不静默；'
            '仅非本岗状态、非本班请求/槽或无到期工作静默，不读references/Doc、不写等待事件。')



def gate_failure(call,entry,row,reason,now,detail=''):
    """Append an idempotent failed gate conclusion; never claim or repair a row.

    Failure to record is returned visibly. It is never represented as idle/success.
    Names follow the existing 18-column event schema, not an invented endpoint.
    """
    from content_output import sanitize_output
    actor=entry.get('actor_id');work=row.get('work_id') or entry.get('work_id')
    result=dict(reason=reason,work_id=work,role=entry['role'],event_recorded=False)
    if not actor or not work:
        return dict(result,record_error='missing registered actor or work identity',reply='本岗工作受阻，未能保存原因记录')
    event_id='/'.join(str(x) for x in ('gate',work,row.get('revision',0),entry['role'],row.get('state_version',''),entry.get('shift_id','regular'),reason))
    at=datetime.fromtimestamp(now,timezone.utc).isoformat().replace('+00:00','Z')
    advice=sanitize_output(reason+(': '+detail if detail else ''))[:400]
    values=[event_id,work,str(row.get('revision',0)),entry['role'],actor,'failed',at,
            entry.get('run_mode',''),entry.get('run_id',''),'false','',str(row.get('state','')),advice,'','','',str(row.get('state_version','')),'gate-blocked']
    args=dict(spreadsheetId=entry['spreadsheetId'],range=EVENTS_RANGE)
    try:
        before=call('sheets_get_values',args)
        if before.get('truncated') or before.get('ref'):raise ValueError('incomplete failure readback')
        old=[r for r in before.get('values',[]) if r and r[0]==event_id]
        if not old:
            call('sheets_append_values',dict(args,valueInputOption='RAW',insertDataOption='INSERT_ROWS',majorDimension='ROWS',values=[values]))
            after=call('sheets_get_values',args)
            if after.get('truncated') or after.get('ref'):raise ValueError('incomplete failure readback')
            old=[r for r in after.get('values',[]) if r and r[0]==event_id]
        # Timestamp differs on a retry; all identity/reason columns must match.
        if len(old)!=1 or old[0][:6]!=values[:6] or old[0][7:]!=values[7:]:raise ValueError('failure event not verified')
        return dict(result,event_id=event_id,event_recorded=True,reply='本岗工作受阻，原因已记入工作记录')
    except (ValueError,TypeError,KeyError) as error:
        return dict(result,record_error=str(error),reply='本岗工作受阻，未能确认原因记录已保存')
