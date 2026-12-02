"""Offline reference checks for profile refresh and onboarding continuation.

No API client or writes. NyxBot follows the same rules with existing tools;
these functions let authoring tests exercise rendered values and checkpoints.
"""
import json
import re


def render_update(subagent, template, facts):
    fields = {}
    for section, field, limit in (('Role', 'description', 2048), ('Persona', 'persona', 2000)):
        match = re.search(r'^## '+section+r'\n\n```text\n(.*?)\n```', template, re.M | re.S)
        if not match:
            raise ValueError('missing '+section)
        def substitute(match):
            key = match[1]
            value = facts.get(key)
            if not isinstance(value, str) or not value.strip() or '{{' in value:
                raise ValueError('missing verified company value: '+key)
            return value.strip()
        value = re.sub(r'\{\{([^{}]+)\}\}', substitute, match[1])
        if '{店名}' in value:
            store = facts.get('店名', '').strip()
            if not store:
                raise ValueError('missing verified company value: 店名')
            value = value.replace('{店名}', store)
        if not value.strip() or '{{' in value or len(value) > limit:
            raise ValueError(field+' exceeds '+str(limit)+' or has unresolved values')
        fields[field] = value.strip()
    return dict(subagent=subagent, **fields)



def select_profile(payload, agent_id):
    """Accept a complete exact-ID profile; never repair clipped JSON or invent a tool.

    Shapes mirror the real REST single-agent and native roster responses.
    This offline checker cannot make either path callable from NyxBot.
    """
    if isinstance(payload, str):
        payload = json.loads(payload)
    if not isinstance(payload, dict) or any(payload.get(k) for k in
            ('truncated', 'isError', 'result_unavailable', 'error')):
        raise ValueError('incomplete profile response')
    rows = payload.get('subagents') if 'subagents' in payload else [payload.get('agent')]
    if not isinstance(rows, list):
        raise ValueError('missing complete profile')
    matches = [r for r in rows if isinstance(r, dict) and r.get('id') == agent_id]
    if len(matches) != 1:
        raise ValueError('expected one exact employee ID')
    row = matches[0]
    if row.get('can_maintain') is False or any(row.get(k) for k in ('truncated', 'description_truncated', 'persona_truncated')):
        raise ValueError('incomplete or unreadable profile')
    if any(k not in row or not isinstance(row[k], str) for k in ('description', 'persona')):
        raise ValueError('missing complete profile fields')
    return row


def verify_profile(before, after, expected):
    """An update response alone omits description; require the complete exact-ID profile readback."""
    for field in ('description', 'persona'):
        if after.get(field) != expected[field]:
            raise ValueError('profile readback mismatch: '+field)
    for field in ('id', 'name', 'display_name', 'model', 'guest_access', 'services',
                  'operations', 'voice_instructions', 'access_mode_override'):
        if field in before and before[field] != after.get(field):
            raise ValueError('unrequested profile/authority change: '+field)
    return True


def opening_allowed(owner_requested, configuration_ready, customer_test_ready):
    return bool(owner_requested or (configuration_ready and customer_test_ready))


def continuation_action(config, checkpoint, event=None):
    """Choose what the owner run does next, without fabricating readiness.

    owner-done advances the question, never business evidence or open consent.
    A persisted choice is reused across binding events, retries and upgrades.
    """
    choice = checkpoint.get('reporting_choice')
    if choice is not None:
        return 'keep-no-report' if choice == 'none' else 'reuse-report-choice'
    trigger = config['continuation']['role_trigger']
    due = checkpoint.get('reporting_due', False) or event == 'owner-done'
    due = due or (trigger == 'real-guest-check-passed' and checkpoint.get('guest_check_passed', False))
    due = due or (trigger == 'first-draft-accepted' and checkpoint.get('first_draft_accepted', False))
    due = due or (trigger == 'first-result-verified' and checkpoint.get('first_result_verified', False))
    if due:
        return 'defer-combination-report' if checkpoint.get('combination_member') else 'ask-report-choice'
    if config['role'] in ('front-desk', 'community-support') and checkpoint.get('owner_check_passed'):
        if not opening_allowed(checkpoint.get('owner_requested_open'), checkpoint.get('configuration_ready'), checkpoint.get('guest_check_passed')):
            return 'keep-owner-only'
        return 'run-real-guest-check' if checkpoint.get('channel_open') else 'continue-owner-open-request'
    return 'continue-business-check'


def can_create_report(checkpoint):
    return bool(checkpoint.get('business_result_ready') and checkpoint.get('reporting_choice') not in (None, 'none'))
