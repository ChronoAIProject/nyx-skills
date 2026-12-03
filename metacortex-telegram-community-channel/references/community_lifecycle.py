"""Offline evidence checks for group onboarding. Does not call or add platform tools."""


def memory_saved(request, receipt):
    if request != {'agent':'nyxbot','text':'对老板不提版本号、技能名、Ornn，只说结果'}:
        raise ValueError('wrong memory target or preference')
    if not isinstance(receipt,dict) or receipt.get('isError') or receipt.get('error'):
        raise ValueError('memory not confirmed')
    note=receipt.get('remembered')
    if not isinstance(note,str) or not note.strip():
        raise ValueError('missing remembered receipt')
    return note


def group_setup_stage(chat, bot_id, agent_id, admin_evidence, guest_answer=False, model_ready=False):
    """Read real chat DTO fields; admin evidence remains explicitly external/attested."""
    if not isinstance(chat,dict) or chat.get('channel_agent_id')!=bot_id or chat.get('kind')!='group' or not chat.get('id') or chat.get('registration_evidence')!='authenticated_inbound':
        return 'add-bot-and-mention'
    source=admin_evidence.get('source') if isinstance(admin_evidence,dict) else None
    verified=(source=='authorized-platform-read' and admin_evidence.get('status')=='administrator') or (source=='owner-confirmation' and admin_evidence.get('confirmed') is True)
    if not verified or admin_evidence.get('chat_id')!=chat['id'] or admin_evidence.get('channel_agent_id')!=bot_id:
        return 'confirm-administrator'
    if chat.get('owner_seen') is not True:
        return 'owner-mentions-bot'
    if chat.get('agent_id')!=agent_id or chat.get('members')!='everyone' or chat.get('reply_mode')!='mention':
        return 'enable-selected-group'
    if not model_ready or not guest_answer:
        return 'verify-real-member-answer'
    return 'group-ready'


def public_community_text(text, cross_timezone=False):
    import re
    if re.search(r'试试我的回复|试答|测试引导|/start@|预约以前台确认为准|前台确认|Conversation Routes|View messages',text,re.I):
        raise ValueError('private setup or incorrect booking message in group')
    if not cross_timezone and re.search(r'北京时间|(?:UTC|GMT)[+-]?\d',text,re.I):
        raise ValueError('unneeded local timezone suffix')
    return True
