"""Offline adapter reference for the skill's mandatory schedule reconciliation.

call() accepts already assembled native NyxBot tool responses; no network here.
Never substitute a message or a wait when a schedule is missing or unreadable.
"""
from copy import deepcopy


class IncompleteSetup(ValueError):
    pass


ALLOWED = frozenset(('nyxid__list_schedules', 'nyxid__create_schedule',
                     'nyxid__update_schedule', 'nyxid__run_schedule_now',
                     'sheets_get_values', 'sheets_append_values', 'sheets_update_values'))


def invoke(call, tool, args):
    if tool not in ALLOWED:
        raise IncompleteSetup('unsupported setup action')
    return call(tool, deepcopy(args))


def inventory(call):
    rows, seen, cursor = [], set(), None
    while True:
        args = {'limit': 50}
        if cursor is not None:
            args['cursor'] = cursor
        page = invoke(call, 'nyxid__list_schedules', args)
        if (not isinstance(page, dict) or page.get('ref') or page.get('truncated')
                or 'next_cursor' not in page or not isinstance(page.get('schedules'), list)):
            raise IncompleteSetup('assemble complete schedule pages first')
        rows.extend(page['schedules'])
        cursor = page['next_cursor']
        if cursor is None:
            break
        key = repr(cursor)
        if key in seen:
            raise IncompleteSetup('repeated schedule cursor')
        seen.add(key)
    ids = [r.get('id') for r in rows]
    if None in ids or len(ids) != len(set(ids)):
        raise IncompleteSetup('ambiguous schedule inventory')
    return rows


def belongs(row, spec):
    return (row.get('id') == spec.get('existing_id')
            or spec['marker'] in row.get('delivery', {}).get('instruction', '').splitlines())


def matches(row, spec):
    d = row.get('delivery', {})
    paused = spec.get('paused', False)
    return (row.get('source') == 'schedule' and d.get('agent_id') == spec['agent']
            and row.get('schedule') == spec['schedule'] and row.get('overlap') == 'skip'
            and d.get('thread_policy') == 'dedicated'
            and d.get('deliver_to') == spec.get('deliver_to', {'type': 'thread'})
            and d.get('instruction') == spec['instruction']
            and row.get('status') == ('disabled' if paused else 'active')
            and (paused or bool(row.get('next_runs'))))


ROLE_SETS = {'lite': {'writer', 'studio', 'reviewer', 'publisher'},
             'full': {'scout', 'planner', 'writer', 'studio', 'fact-review', 'voice-review', 'publisher', 'ledger'},
             'growth': {'writer', 'studio', 'reviewer', 'publisher', 'brand-watch'}}


def reconcile(call, specs, *, mode='lite'):
    """Repair missing/wrong worker schedules; complete readback gates success.

    Specs come from the resolved company/member mapping, preserving owner choices.
    existing_id may be used only after confirming this team's table and role.
    Ambiguous writes raise: callers re-inventory next time, never blindly create.
    """
    expected = {specs[0]['role']} if mode == 'single' and len(specs) == 1 else ROLE_SETS.get(mode)
    if expected is None or {s['role'] for s in specs} != expected:
        raise IncompleteSetup('resolve all required team members first')
    if (not specs or len({s['role'] for s in specs}) != len(specs)
            or len({s['agent'] for s in specs}) != len(specs)):
        raise IncompleteSetup('resolve distinct actual employees first')
    for s in specs:
        if (not s.get('agent') or s['agent'] == 'nyxbot'
                or not s.get('marker') or s['marker'] not in s['instruction'].splitlines()):
            raise IncompleteSetup('missing worker identity or instruction')
    rows = inventory(call)  # Never infer absence from truncated/partial results.
    chosen = {}
    for spec in specs:
        own = [r for r in rows if belongs(r, spec)]
        own.sort(key=lambda r: (not matches(r, spec), r['id'] != spec.get('existing_id'), r['id']))
        row = own[0] if own else None
        for duplicate in own[1:]:
            if duplicate.get('status') != 'disabled':
                invoke(call, 'nyxid__update_schedule', {'id': duplicate['id'], 'paused': True})
        args = {k: spec[k] for k in ('agent', 'label', 'instruction', 'schedule')}
        args.update(overlap='skip', thread_policy='dedicated', deliver_to=spec.get('deliver_to', {'type': 'thread'}))
        if row is None:
            result = invoke(call, 'nyxid__create_schedule', args)
            row = result.get('schedule', {})
            if not row.get('id'):
                raise IncompleteSetup('uncertain create; inventory before retry')
            if spec.get('paused', False):
                invoke(call, 'nyxid__update_schedule', {'id': row['id'], 'paused': True})
        elif not matches(row, spec):
            invoke(call, 'nyxid__update_schedule', dict(args, id=row['id'], paused=spec.get('paused', False)))
        chosen[spec['role']] = row['id']
    verified = inventory(call)
    for spec in specs:
        role = spec['role']
        own = [r for r in verified if belongs(r, spec)]
        selected = [r for r in own if r['id'] == chosen[role]]
        if (len(selected) != 1 or not matches(selected[0], spec)
                or any(r['status'] != 'disabled' for r in own if r['id'] != chosen[role])):
            raise IncompleteSetup('worker schedule not fully verified')
    return chosen


def start_request(call, specs, request, *, trigger=True, mode='lite'):
    """Same preflight for urgent/rehearsal; enqueue once without awaiting workers."""
    if request.get('run_mode') not in ('rehearsal', 'production') or not request.get('work_id'):
        raise IncompleteSetup('resolve trusted request first')
    ids = reconcile(call, specs, mode=mode)
    if any(s.get('paused', False) for s in specs):
        raise IncompleteSetup('preserve owner pause; do not enqueue')
    existing = invoke(call, 'sheets_get_values', {'work_id': request['work_id']})
    if not existing.get('found'):
        invoke(call, 'sheets_append_values', {'valueInputOption': 'RAW', 'insertDataOption': 'INSERT_ROWS', 'row': request})
    saved = invoke(call, 'sheets_get_values', {'work_id': request['work_id']})
    if saved.get('row') != request:
        raise IncompleteSetup('request not verified')
    if trigger and not existing.get('found'):
        for spec in specs:
            invoke(call, 'nyxid__run_schedule_now', {'id': ids[spec['role']]})
    return {'scheduled': True, 'schedule_ids': ids, 'completed': False}
