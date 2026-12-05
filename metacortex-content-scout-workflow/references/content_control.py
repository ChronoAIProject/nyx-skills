"""Offline owner control-account write/readback and employee binding reference.

Uses the existing Google tools, not a new platform endpoint. All opaque account
values come from get_me; only the owner writes this control record.
"""
import copy,json
from content_resources import CONTROL_RANGE,CONTROL_COLUMNS,CONTROL_INDEX,COLUMN_INDEX
from content_connections import confirmed_account

def account_record(account):
    account=confirmed_account(account)
    return {k:account[k] for k in ('service_id','id','username')}

def control_row(call,resources):
    result=call('sheets_get_values',dict(spreadsheetId=resources['sheet_id'],range=CONTROL_RANGE))
    rows=result.get('values') if isinstance(result,dict) else None
    if (not isinstance(rows,list) or len(rows)>1 or result.get('ref') or result.get('truncated')
            or (rows and not isinstance(rows[0],list))):
        raise ValueError('complete ContentControl row required')
    row=copy.deepcopy(rows[0] if rows else [])
    if len(row)>len(CONTROL_COLUMNS):raise ValueError('unexpected control columns')
    return row+['']*(len(CONTROL_COLUMNS)-len(row))

def read_x_account(call,resources,expected=None):
    row=control_row(call,resources)
    try:account=json.loads(row[CONTROL_INDEX['verified_account']])
    except (TypeError,ValueError):raise ValueError('verified X account missing from ContentControl')
    if not isinstance(account,dict) or set(account)!={'service_id','id','username'}:
        raise ValueError('invalid control X account')
    confirmed_account(dict(account,confirmed=True))
    if expected is not None and account!=account_record(expected):
        raise ValueError('control X account differs from get_me')
    return account

def persist_x_account(call,resources,account):
    """Read, replace this one field, RAW write, compare EVERY control cell.

    Reusing an old fourteen-column range fails readback rather than sealing a
    ready checkpoint. Setup must reconcile range_table before this operation.
    """
    expected=account_record(account);row=control_row(call,resources)
    row[CONTROL_INDEX['verified_account']]=json.dumps(expected,ensure_ascii=False,separators=(',',':'))
    call('sheets_update_values',dict(spreadsheetId=resources['sheet_id'],range=CONTROL_RANGE,
        valueInputOption='RAW',majorDimension='ROWS',values=[row]))
    if control_row(call,resources)!=row:raise ValueError('control X account readback differs; no schedules')
    return copy.deepcopy(expected)

def bind_account(control,work):
    """Canonical display account is derived once; raw identity remains in control.

    Owner slot reservation uses COLUMNS[input_binding], never hand-built N/P
    offsets. This function consumes decoded control and slot metadata objects.
    """
    account=control.get('verified_account')
    if not isinstance(account,dict):raise ValueError('control account required')
    confirmed_account(dict(account,confirmed=True));value='@'+account['username']
    result=copy.deepcopy(work)
    if result.get('account') not in (None,'',value):raise ValueError('slot X account differs from control')
    result['account']=value
    if 'input_binding' in result:
        binding=result['input_binding']
        if not isinstance(binding,dict) or binding.get('account') not in (None,'',value):
            raise ValueError('input_binding X account differs from control')
        binding['account']=value
    return result
