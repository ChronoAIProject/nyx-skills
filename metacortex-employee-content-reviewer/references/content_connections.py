"""Offline X setup/probe and evidence-based report choices; no network/runtime.

Native callers supply the selected connection and complete source readbacks.
No new API fields/tools, implicit mobile readiness, or current-web-chat route.
"""
import copy
from content_resources import read_operation_pages
from operations_result_parts import ResultParts

X_ME=('GET','/users/me')

def confirmed_account(account):
    if (not isinstance(account,dict) or account.get('confirmed') is not True
            or not all(isinstance(account.get(k),str) and account[k] for k in ('service_id','id','username'))):
        raise ValueError('confirm the real connected X account during account connection')
    return account

def _x_selected(view):
    return (view.get('all_operations') is False and len(view.get('endpoint_ids',[]))==1
            and not view.get('rules') and not view.get('inputs')
            and any(op.get('endpoint_id')==view['endpoint_ids'][0] and
                    (op.get('method'),op.get('path'))==X_ME for op in view['operations']))

def configure_publisher_x(call,member,account,checkpoint):
    """Same idle grant->narrow order as Google; separate connection checkpoint.

    Rehearsal setup selects ONLY native catalog GET /users/me (get_me).
    Formal posting is a separate approved production gate, never granted here.
    A success receipt alone is not saved proof: read the complete native view.
    """
    account=confirmed_account(account);call=call if isinstance(call,ResultParts) else ResultParts(call)
    actor=member['subagent'];service=account['service_id']
    if checkpoint.get('passed'):
        try:
            verify_publisher_x(call,member,account,checkpoint);return checkpoint
        except ValueError:pass  # Setup/upgrade may repair; action phase may NOT.
    call('nyxid__grant_subagent',dict(subagent=actor,services=[service]))
    old=read_operation_pages(call,actor,service)
    matches=[op['endpoint_id'] for op in old['operations'] if (op['method'],op['path'])==X_ME]
    if len(matches)!=1:raise ValueError('one real X GET /users/me endpoint required')
    if not (_x_selected(old) and old['endpoint_ids']==matches):
        payload=dict(subagent=actor,service_id=service,selection=dict(expected_revision=old['revision'],all_operations=False,endpoint_ids=matches,inputs={}))
        from operations_validator import validate_payload
        catalog=[dict(op,service_id=service,is_active=True) for op in old['operations']]
        validate_payload(payload,catalog,dict(current_revision=old['revision']))
        receipt=call('nyxid__set_agent_operations',payload)
        if (receipt.get('agent_id')!=actor or receipt.get('service_id')!=service or receipt.get('revision')!=old['revision']+1):
            raise ValueError('X permission write not verified')
        fresh=read_operation_pages(call,actor,service)
        if fresh['revision']!=old['revision']+1:raise ValueError('X revision changed')
    else:fresh=old
    if not _x_selected(fresh):raise ValueError('publisher read-only X grant missing or broader than setup contract')
    checkpoint.clear();checkpoint.update(passed=True,actor=actor,account=copy.deepcopy(account),
        revision=fresh['revision'],snapshot=fresh['_discovery']['snapshot'])
    return checkpoint

def verify_publisher_x(call,member,account,checkpoint):
    """One live native snapshot/revision probe; never repairs or asks owner."""
    account=confirmed_account(account)
    if (checkpoint.get('passed') is not True or checkpoint.get('actor')!=member['subagent']
            or checkpoint.get('account')!=account or not checkpoint.get('snapshot')):
        raise ValueError('publisher X checkpoint missing; finish setup in a separate turn')
    page=call('nyxid__get_agent_operations',dict(subagent=member['subagent'],service_id=account['service_id'],limit=1))
    from content_resources import _probe_matches
    if not _probe_matches(page,dict(member,service_id=account['service_id']),dict(checkpoint,service_id=account['service_id'])):
        raise ValueError('publisher X checkpoint changed; finish setup in a separate turn')
    return True

def report_options(channels,chats,executor,*,mobile_evidence=None):
    """Lists may come from list_channel_agents/list_channel_chats (complete).

    A Telegram chat must be the owner's private chat, allow proactive posts,
    use an active bot, and resolve to THIS report employee. Native create also
    validates its ACL. get_settings has preferences but no registered-device
    readiness: do not offer notification from that response alone. Optional
    mobile evidence is a real successful notification delivery for this owner,
    with current enabled preference/device evidence supplied by an authorized
    adapter, never an invented native tool or a caller's passed=true boolean.
    """
    bots={b['id']:b for b in channels if b.get('status')=='active'};options=[]
    for chat in chats:
        bot=bots.get(chat.get('channel_agent_id'))
        if (not bot or chat.get('platform')!='telegram' or chat.get('kind')!='private'
                or chat.get('owner') is not True or chat.get('allow_posts') is not True
                or (chat.get('agent_id') or bot.get('agent_id'))!=executor or not chat.get('id')):continue
        # Human labels are ordinal, no account/chat ID leaks in owner messages.
        label='Telegram私聊'+str(len(options)+1)
        options.append(dict(label=label,deliver_to=dict(type='chat',chat_id=chat['id']),executor=executor))
    e=mobile_evidence or {}
    if (e.get('preference_enabled') is True and e.get('registered_device_ids')
            and e.get('notification_delivery',{}).get('state')=='accepted'
            and e.get('owner_evidence') and e.get('current_verified') is True):
        options.append(dict(label='NyxID手机推送',deliver_to=dict(type='notification'),executor=executor))
    options.append(dict(label='不用汇报',deliver_to=None,executor=executor))
    return options


def discover_report_options(call,executor):
    """Only real native response fields; shared ResultParts decodes once.

    Channel tools are lists, not schedule cursors: never invent pagination
    arguments. Truncated/failed evidence cannot produce a destination option.
    Lack of a device-readiness source intentionally does not offer mobile push.
    """
    shared=call if isinstance(call,ResultParts) else ResultParts(call)
    try:
        agents=shared('nyxid__list_channel_agents',{})
        chats=shared('nyxid__list_channel_chats',{})
        if agents.get('truncated') or chats.get('truncated'):raise ValueError('incomplete channel evidence')
        if not isinstance(agents.get('channel_agents'),list) or not isinstance(chats.get('chats'),list):
            raise ValueError('native channel metadata shape required')
        return report_options(agents['channel_agents'],chats['chats'],executor)
    except (ValueError,KeyError):
        return report_options([],[],executor)

def reporting_question(options):
    choices=[o for o in options if o['deliver_to'] is not None]
    if not choices:return '目前没有可用的汇报位置，先不用汇报好吗？回我「不用汇报」就行。'
    example='每天21点，发到'+choices[0]['label']
    return '你想什么时候、多久收到一次汇报？可选'+ '、'.join(o['label'] for o in choices)+'；回我「'+example+'」就行，也可以回「不用汇报」。'

def choose_report(text,options):
    if text.strip()=='不用汇报':return dict(next(o for o in options if o['deliver_to'] is None),choice=text)
    matches=[o for o in options if o['deliver_to'] is not None and o['label'] in text]
    if len(matches)!=1:raise ValueError('choose only an offered deliverable location')
    # The existing schedule adapter parses the explicit time/frequency.
    if not any(x in text for x in ('点',':','时')):raise ValueError('explicit report time required')
    return dict(matches[0],choice=text)

def bind_report_delivery(specs,selection):
    """Schedule adapter resolves timing; native reconciliation checks destination.

    Worker business runs always save silently to their own thread. Only the
    real report executor receives the chosen destination. No owner schedule.
    """
    result=copy.deepcopy(specs)
    for spec in result:
        spec['deliver_to']=copy.deepcopy(selection['deliver_to'] if spec['agent']==selection['executor'] and selection['deliver_to'] else dict(type='thread'))
    if selection['deliver_to'] and not any(s['agent']==selection['executor'] for s in result):
        raise ValueError('report executor missing from employee schedules')
    return result
