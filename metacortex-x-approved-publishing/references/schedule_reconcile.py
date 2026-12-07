"""Offline adapter reference for the skill's mandatory schedule reconciliation.

call() accepts already assembled native NyxBot tool responses; no network here.
Never substitute a message or a wait when a schedule is missing or unreadable.
建班前清理已完成的本团队旧班，完整分页计算100条上限；不足则零创建；补不齐就结束，绝不消息派活。
班次建完、读回确认后就结束；NyxBot不给自己建任何核对、收尾或汇报日程，结果由日报员写进日报。
"""
from copy import deepcopy
from content_resources import GATE_RANGE, SCHEDULES_RANGE


class IncompleteSetup(ValueError):
    pass


ALLOWED = frozenset(('nyxid__list_schedules', 'nyxid__create_schedule',
                     'nyxid__update_schedule', 'nyxid__delete_schedule',
                     'sheets_get_values', 'sheets_append_values', 'sheets_update_values'))


def invoke(call, tool, args):
    if tool not in ALLOWED:
        raise IncompleteSetup('unsupported setup action')
    try:
        return call(tool, deepcopy(args))
    except IncompleteSetup:
        raise
    except ValueError as error:
        raise IncompleteSetup('complete native result required; no replay') from error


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
    return row.get('schedule', {}).get('kind') != 'at' and (row.get('id') == spec.get('existing_id')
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

# The owner writes this compact identity into the fixed N/input_binding cell
# before any one-shot employee schedule is created. It is deliberately a
# scheduler identity record, separate from the richer content_contract binding
# used by review events. Every action must carry the same work_id as column C.
INPUT_BINDING_FIELDS = ('work_id', 'slot', 'doc_id', 'revision', 'run_id', 'run_mode')
INPUT_BINDING_OPTIONAL = ('account', 'urgent', 'dispatch_action', 'policy_revision',
                          'planned_at', 'publish_window_end', 'image_event_id', 'image_sha')


def input_binding_for(request, slot, doc_id):
    """Build the complete owner request binding from trusted request fields."""
    if not isinstance(request, dict) or any(not request.get(k) for k in ('work_id', 'revision', 'run_id', 'run_mode')):
        raise IncompleteSetup('complete request identity required for input_binding')
    # Preserve owner topic/title and other recorded requirements when repairing
    # the existing N cell; overwrite only identity from trusted row fields.
    value = request.get('input_binding')
    binding = deepcopy(_decode_input_binding(value)) if value not in (None, '') else {}
    binding.update({
        'work_id': str(request['work_id']),
        'slot': int(slot),
        'doc_id': str(doc_id),
        'revision': request['revision'],
        'run_id': str(request['run_id']),
        'run_mode': request['run_mode'],
    })
    for key in INPUT_BINDING_OPTIONAL:
        if key in request and request[key] not in (None, ''):
            binding[key] = deepcopy(request[key])
    return binding


def _decode_input_binding(value):
    if isinstance(value, str):
        import json
        try:
            value = json.loads(value)
        except (TypeError, ValueError) as error:
            raise IncompleteSetup('input_binding is not valid JSON') from error
    if not isinstance(value, dict):
        raise IncompleteSetup('complete input_binding object required')
    return value


def validate_input_binding(value, expected):
    """Require every scheduler identity field and exact C-column work_id."""
    actual = _decode_input_binding(value)
    if set(INPUT_BINDING_FIELDS) - set(actual):
        raise IncompleteSetup('input_binding missing required scheduler identity')
    for key in INPUT_BINDING_FIELDS:
        if actual.get(key) != expected.get(key):
            raise IncompleteSetup('input_binding '+key+' differs from work row')
    # Optional fields are copied from the trusted request when present; they
    # may never be silently changed by a retry.
    for key in INPUT_BINDING_OPTIONAL:
        if key in expected and actual.get(key) != expected[key]:
            raise IncompleteSetup('input_binding '+key+' differs from request')
    return actual


def _binding_cell(binding):
    import json
    return json.dumps(binding, ensure_ascii=False, separators=(',', ':'))


def validate_specs(specs, *, mode='lite', owner_agent_id=None):
    expected = {specs[0]['role']} if mode == 'single' and len(specs) == 1 else ROLE_SETS.get(mode)
    if expected is None or {s['role'] for s in specs} != expected:
        raise IncompleteSetup('resolve all required team members first')
    if (not specs or len({s['role'] for s in specs}) != len(specs)
            or len({s['agent'] for s in specs}) != len(specs)):
        raise IncompleteSetup('resolve distinct actual employees first')
    for s in specs:
        if (not s.get('agent') or s['agent'] in ('nyxbot', owner_agent_id)
                or not s.get('marker') or s['marker'] not in s['instruction'].splitlines()):
            raise IncompleteSetup('missing worker identity or instruction')


def require_capacity(rows, missing):
    # v0.78 counts every source=schedule, including disabled and consumed at.
    used = sum(r.get('source') == 'schedule' for r in rows)
    if used + missing > 100:
        raise IncompleteSetup('schedule capacity insufficient; zero creation; owner chooses obsolete business tasks to delete')
    return {'existing': used, 'missing': missing, 'limit': 100}


def missing_regular(rows, specs):
    return sum(not any(belongs(r, s) for r in rows) for s in specs)


def team_label_prefix(specs):
    """Persisted owner team prefix, not guessed from instruction/run grammar."""
    prefixes={s.get('team_label_prefix') for s in specs}
    if len(prefixes)!=1 or not next(iter(prefixes)) or not next(iter(prefixes)).endswith('｜'):
        raise IncompleteSetup('resolve one exact team label prefix from owner mapping')
    return next(iter(prefixes))


def run_token(text, value):
    import re
    return bool(value and re.search(r'(?<![A-Za-z0-9_/-])'+re.escape(value)+r'(?![A-Za-z0-9_-])',text))


def cleanup_finished_shifts(call, specs, *, now, current_run_id, prior_runs=(), rows=None, current_schedule_ids=()):
    """Use only native list_schedules completion + employee + exact label prefix.

    No historical ContentSchedules row, strict instruction marker or max_runs
    requirement. Protect current-run receipts on retry; status=active is irrelevant.
    """
    rows=inventory(call) if rows is None else deepcopy(rows)
    prefix=team_label_prefix(specs);workers={s['agent'] for s in specs}
    deleted=[];clock=instant(now);protected=set(current_schedule_ids)
    for row in rows:
        spec=row.get('schedule') or {};d=row.get('delivery') or {};run=row.get('last_run') or {}
        if (row.get('source')!='schedule' or spec.get('kind')!='at'
                or d.get('agent_id') not in workers or not row.get('label','').startswith(prefix)
                or 'next_run_at' not in row or row['next_run_at'] is not None
                or row.get('next_runs')!=[] or not run.get('finished_at')
                or run.get('outcome') not in ('completed','failed','skipped')):
            continue
        try:
            if instant(run['finished_at'])>clock:continue
        except (ValueError,TypeError):continue
        text=row.get('label','')+'\n'+d.get('instruction','')
        if row['id'] in protected or run_token(text,current_run_id):continue
        result=invoke(call,'nyxid__delete_schedule',{'id':row['id']})
        if not isinstance(result,dict) or result.get('deleted')!=row['id']:
            raise IncompleteSetup('uncertain cleanup; inventory before any create')
        deleted.append(row['id'])
    verified=inventory(call) if deleted else rows
    remaining={r['id'] for r in verified}
    if remaining.intersection(deleted) or not ({r['id'] for r in rows}-set(deleted)).issubset(remaining):
        raise IncompleteSetup('cleanup readback incomplete; no creation')
    return verified,deleted


def reconcile(call, specs, *, mode='lite', owner_agent_id=None, rows=None, readback=None):
    """Repair missing/wrong worker schedules; complete readback gates success.

    Specs come from the resolved company/member mapping, preserving owner choices.
    existing_id may be used only after confirming this team's table and role.
    Ambiguous writes raise: callers re-inventory next time, never blindly create.
    """
    validate_specs(specs, mode=mode, owner_agent_id=owner_agent_id)
    # rows may only be the fully assembled inventory from this same setup pass.
    rows = inventory(call) if rows is None else deepcopy(rows)
    changed = False  # Any schedule mutation invalidates the shared inventory.
    require_capacity(rows, missing_regular(rows, specs))
    chosen = {}
    for spec in specs:
        own = [r for r in rows if belongs(r, spec)]
        own.sort(key=lambda r: (not matches(r, spec), r['id'] != spec.get('existing_id'), r['id']))
        row = own[0] if own else None
        for duplicate in own[1:]:
            if duplicate.get('status') != 'disabled':
                changed = True
                invoke(call, 'nyxid__update_schedule', {'id': duplicate['id'], 'paused': True})
        args = {k: spec[k] for k in ('agent', 'label', 'instruction', 'schedule')}
        args.update(overlap='skip', thread_policy='dedicated', deliver_to=spec.get('deliver_to', {'type': 'thread'}))
        if row is None:
            changed = True
            result = invoke(call, 'nyxid__create_schedule', args)
            row = result.get('schedule', {})
            if not row.get('id'):
                raise IncompleteSetup('uncertain create; inventory before retry')
            if spec.get('paused', False):
                invoke(call, 'nyxid__update_schedule', {'id': row['id'], 'paused': True})
        elif not matches(row, spec):
            changed = True
            invoke(call, 'nyxid__update_schedule', dict(args, id=row['id'], paused=spec.get('paused', False)))
        chosen[spec['role']] = row['id']
    verified = inventory(call) if changed else rows
    for spec in specs:
        role = spec['role']
        own = [r for r in verified if belongs(r, spec)]
        selected = [r for r in own if r['id'] == chosen[role]]
        if (len(selected) != 1 or not matches(selected[0], spec)
                or any(r['status'] != 'disabled' for r in own if r['id'] != chosen[role])):
            raise IncompleteSetup('worker schedule not fully verified')
    if readback is not None:readback['rows']=deepcopy(verified)
    return chosen


# One-shot shifts are scoped to one immutable row context, not a runtime relay.
from datetime import datetime, timedelta, timezone

SHIFT_ROLES = {
    'lite': ('writer', 'studio', 'reviewer', 'publisher'),
    'full': ('scout', 'planner', 'writer', 'studio', 'fact-review', 'voice-review', 'publisher', 'ledger'),
    'growth': ('writer', 'studio', 'reviewer', 'publisher'),
}


ROLE_MINUTES = {'scout': 10, 'planner': 10, 'writer': 10, 'studio': 30,
                'fact-review': 10, 'voice-review': 10, 'reviewer': 10,
                'publisher': 10, 'ledger': 10, 'brand-watch': 10}

def role_offsets(order):
    offsets, elapsed = {}, 0
    for role in order:
        offsets[role] = elapsed
        elapsed += ROLE_MINUTES[role]
    return offsets, elapsed


def instant(value):
    at = datetime.fromisoformat(value.replace('Z', '+00:00'))
    if at.tzinfo is None:
        raise IncompleteSetup('timezone offset required')
    return at.astimezone(timezone.utc)


def shift_plan(specs, request, base_at, *, mode='lite'):
    """Two finite rounds; no specialist create/update permission is invented."""
    base = instant(base_at)
    if request.get('state_range')!=GATE_RANGE or request.get('slot') not in range(1,13) or not request.get('doc_id'):
        raise IncompleteSetup('verified fixed slot required')
    order = SHIFT_ROLES.get(mode)
    if order is None:
        if mode != 'single' or len(specs) != 1:
            raise IncompleteSetup('unknown team mode')
        order = (specs[0]['role'],)
    by_role = {s['role']: s for s in specs}
    batch = request['shift_batch_id']
    plan = []
    offsets, cycle = role_offsets(order)
    for round_ in (1, 2):
        roles = list(enumerate(order))
        if mode == 'growth':
            roles.append((0, 'brand-watch'))  # Independent topic-only sidecar.
        for index, role in roles:
            spec = by_role[role]
            offset = (round_ - 1) * cycle + (offsets[role] if role in offsets else 0)
            at = (base + timedelta(minutes=offset)).isoformat().replace('+00:00', 'Z')
            key = f'content-shift:{batch}:{role}:{round_}'
            context = {k: request[k] for k in ('work_id', 'run_id', 'run_mode', 'shift_batch_id', 'slot', 'doc_id')}
            context['initial_revision']=request['revision']
            context['input_binding']=input_binding_for(request, request['slot'], request['doc_id'])
            context['shift_end_at']=(base+timedelta(minutes=2*cycle)).isoformat().replace('+00:00','Z')
            context.update(shift_id=key, role=role, round=round_, state_range=request['state_range'])
            import json
            from content_gate import role_gate_markdown
            instruction = ((role_gate_markdown(role)+'\n' if role!='brand-watch' else '')+'先判断再加载：先sheets_get_values只读'+request['state_range']+'；未轮到本岗立即结束，不读references、不全表扫描、不写等待事件。\n'+key + '\n' + spec['instruction']
                           + '\n限定上下文=' + json.dumps(context, ensure_ascii=False, sort_keys=True)
                           + '\n本槽 input_binding 必须完整，且其中 work_id 必须逐字等于工作单 C 列；不一致立即记 blocked 原因。'
                           + '\n仅处理此行；按本槽当前状态处理本岗位的事，initial_revision只作起始下界，退改不退出。'
                           + '第二轮与后续常规班次接续当前编辑轮次；revise由写手改稿，重登draft_ref、工作室重绑、审稿重审、发布重核。'
                           + '真无本岗工作才静默结束，不写waiting-upstream事件，第二轮已预建。'
                           + '只复用同work/run/当前编辑轮次及draft_ref的本岗事件，旧稿通过不算新稿通过；非账房终态跳过；账房仅对已有实际结果对账。控制/成员/日程及N列只读，只写认领槽的两格范围。'
                           + ('彩排工作室只加载studio-rehearsal.md及占位清单，不读Doc或正式配图资料，只写回执/绑定media_ref/推进checked。' if role == 'studio' and request['run_mode'] == 'rehearsal' else '')
                           + '暂停只拦正式生产，run_mode=rehearsal照常接力，不真上传、不真发帖，不恢复正式生产；撤回仍停止。'
                           + '不建改日程、不派活、不等通知。')
            plan.append(dict(context, offset_minutes=offset, marker=key, args={
                'agent': spec['agent'], 'label': f"{team_label_prefix(specs)}{batch}｜{role} {round_}"[:128],
                'instruction': instruction, 'schedule': {'kind': 'at', 'at': at, 'max_runs': 1, 'grace_seconds': 240},
                'overlap': 'skip', 'thread_policy': 'dedicated', 'deliver_to': {'type': 'thread'}}))
    return plan


def shift_matches(row, item):
    args = item['args'];d = row.get('delivery', {});spec = row.get('schedule', {})
    return (row.get('source') == 'schedule' and spec.get('kind') == 'at'
            and instant(spec['at']) == instant(args['schedule']['at'])
            and spec.get('max_runs') == 1 and spec.get('grace_seconds') == 240
            and d.get('agent_id') == args['agent'] and d.get('instruction') == args['instruction']
            and d.get('thread_policy') == 'dedicated' and d.get('deliver_to') == {'type': 'thread'}
            and row.get('overlap') == 'skip')


def verify_new_at_workers(before_ids, rows, specs, expected_ids, *, owner_agent_id=None):
    """Reject any new at assigned to owner/outsiders or outside this finite plan.

    Owner resolves its real ID before setup; no self-check/report cleanup task.
    Pre-existing unrelated schedules are not changed or treated as this request.
    """
    workers = {s['agent'] for s in specs}
    if not workers or 'nyxbot' in workers or owner_agent_id in workers:
        raise IncompleteSetup('team member mapping contains owner')
    new_owner = [r for r in rows if r['id'] not in before_ids and r.get('delivery',{}).get('agent_id') in ('nyxbot',owner_agent_id) and r.get('delivery',{}).get('agent_id') is not None]
    if new_owner:raise IncompleteSetup('no new owner schedule of any kind')
    checked = [r for r in rows if r.get('schedule', {}).get('kind') == 'at'
               and (r['id'] not in before_ids or r['id'] in expected_ids)]
    for row in checked:
        actor = row.get('delivery', {}).get('agent_id')
        if actor not in workers or actor == owner_agent_id or row['id'] not in expected_ids:
            raise IncompleteSetup('new at must be a planned team employee shift; no NyxBot check or report')
    if not expected_ids.issubset({r['id'] for r in checked}):
        raise IncompleteSetup('missing planned employee shift')
    return True


def final_schedule_fence(call,before_ids,specs,plan,ids,request,*,owner_agent_id=None):
    """Last I/O of the action turn. Repair only evidenced current-run self checks.

    Never delete pre-existing owner reports or other concurrently created work.
    New unknown extras fail closed. All planned worker details remain mandatory.
    """
    rows=inventory(call);removed=[];prefix=team_label_prefix(specs)
    for row in rows:
        d=row.get('delivery') or {}
        if row['id'] in before_ids or d.get('agent_id') not in (owner_agent_id,'nyxbot') or d.get('agent_id') is None:
            continue
        text=row.get('label','')+'\n'+d.get('instruction','')
        if (row.get('source')=='schedule' and row.get('schedule',{}).get('kind')=='at'
                and row.get('label','').startswith(prefix)
                and any(run_token(text,request[k]) for k in ('run_id','work_id'))):
            result=invoke(call,'nyxid__delete_schedule',{'id':row['id']})
            if result.get('deleted')!=row['id']:raise IncompleteSetup('self-check removal uncertain; no success reply')
            removed.append(row['id'])
    if removed:
        previous={r['id'] for r in rows};rows=inventory(call);remaining={r['id'] for r in rows}
        if remaining.intersection(removed) or not (previous-set(removed)).issubset(remaining):
            raise IncompleteSetup('self-check removal not verified')
    verify_new_at_workers(before_ids,rows,specs,set(ids.values()),owner_agent_id=owner_agent_id)
    for item in plan:
        found=[r for r in rows if r['id']==ids[item['shift_id']]]
        if len(found)!=1 or not shift_matches(found[0],item):raise IncompleteSetup('final employee shift differs')
    return removed


def verified_regular(rows,specs):
    """Stage-2 gate, zero writes. Missing/changed regulars require Stage 1."""
    chosen={}
    for spec in specs:
        own=[r for r in rows if belongs(r,spec)]
        good=[r for r in own if matches(r,spec)]
        if len(good)!=1 or any(r['status']!='disabled' for r in own if r['id']!=good[0]['id']):
            raise IncompleteSetup('regular schedule checkpoint changed; upgrade in another turn')
        chosen[spec['role']]=good[0]['id']
    return chosen


def start_request(call, specs, request, *, base_at, now, mode='lite', owner_agent_id=None, prior_runs=(), require_existing_regular=False):
    """Legacy setup helper; the 1.19 action phase always requires existing regulars.

    Repair regular schedules, append once, configure two at rounds, then exit.

    Sheets arguments below are adapter operations on the company-mapped range,
    not the native Google tool schema. The Sheets adapter derives state_range
    from the verified fixed slot and work ID lookup; schedule args are native v0.78.
    Logical readbacks join the slot with owner-only ContentSchedules by work ID.
    owner_schedule_map writes MUST update that control cell, never a slot/N field.
    """
    from operations_result_parts import ResultParts
    call=call if isinstance(call,ResultParts) else ResultParts(call)
    required = ('work_id', 'revision', 'run_id', 'run_mode')
    if any(not request.get(k) for k in required) or request['run_mode'] not in ('rehearsal', 'production'):
        raise IncompleteSetup('resolve trusted request first')
    validate_specs(specs, mode=mode, owner_agent_id=owner_agent_id)
    if request['run_mode']!='rehearsal' and any(s.get('paused', False) for s in specs):
        raise IncompleteSetup('preserve owner pause')
    # Stage 2 checks regulars BEFORE even deleting a finished old shift.
    initial=inventory(call) if require_existing_regular else None
    regular_ids=verified_regular(initial,specs) if require_existing_regular else None
    rows, deleted = cleanup_finished_shifts(call, specs, now=now,
                    current_run_id=request['run_id'], prior_runs=prior_runs, rows=initial)
    before_ids = {r['id'] for r in rows}
    order = SHIFT_ROLES.get(mode, (specs[0]['role'],))
    if mode == 'growth': order = order + ('brand-watch',)
    keys = [f"content-shift:{request['run_id']}/shifts:{role}:{round_}"
            for round_ in (1, 2) for role in order]
    missing_at = sum(not any(key in r.get('delivery', {}).get('instruction', '').splitlines()
                            for r in rows) for key in keys)
    # Include regular repairs before ANY create; paused/finished schedules count.
    capacity = require_capacity(rows, missing_regular(rows, specs) + missing_at)
    if not require_existing_regular:
        shared_inventory={}
        regular_ids = reconcile(call, specs, mode=mode, owner_agent_id=owner_agent_id,rows=rows,readback=shared_inventory)
        rows=shared_inventory['rows']
    existing = invoke(call, 'sheets_get_values', {'work_id': request['work_id']})
    if existing.get('found'):
        saved = existing['row']
        if not request.get('urgent') and (any(saved.get(k) != request[k] for k in required)
                or saved.get('dispatch_mode') != 'at-shifts'):
            raise IncompleteSetup('request context differs')
        if request.get('urgent') and any(saved.get(k)!=request.get(k) for k in ('work_id','slot','doc_id','run_mode','revision')):
            raise IncompleteSetup('urgent existing-work identity differs')
        if request.get('urgent') and saved.get('shift_batch_id')!=request['run_id']+'/shifts':
            from content_state import _epoch
            lease=_epoch(saved.get('lease_until') or 0)
            if lease is None or (saved.get('claim_token') and lease>instant(now).timestamp()):
                raise IncompleteSetup('active or unknown lease; preserve worker, do not relay or wait')
            saved=dict(saved,urgent=True,run_id=request['run_id'],dispatch_mode='at-shifts',shift_batch_id=request['run_id']+'/shifts',
                       shift_start_at=base_at,shift_status='planning',shift_plan_json=[],shift_ids_json={},state_range=GATE_RANGE)
            invoke(call,'sheets_update_values',{'work_id':request['work_id'],'slot':saved['slot'],'reserve':True,'row':saved,'valueInputOption':'RAW'})
            invoke(call,'sheets_update_values',{'work_id':request['work_id'],'range':SCHEDULES_RANGE,'owner_schedule_map':True,
                'patch':{k:saved[k] for k in ('shift_start_at','shift_status','shift_plan_json','shift_ids_json')},'valueInputOption':'RAW'})
        # N/input_binding is part of the same owner reservation. Repair a
        # missing legacy value only after checking that no worker lease is
        # active; never let a shift run with an unbound request.
        expected_binding = input_binding_for(dict(request, input_binding=saved.get('input_binding')), saved['slot'], saved['doc_id'])
        try:
            validate_input_binding(saved.get('input_binding'), expected_binding)
        except IncompleteSetup:
            from content_state import _epoch
            lease = _epoch(saved.get('lease_until') or 0)
            if lease is None or (saved.get('claim_token') and lease > instant(now).timestamp()):
                raise IncompleteSetup('input_binding missing or changed while worker lease is active')
            saved = dict(saved, input_binding=_binding_cell(expected_binding))
            invoke(call, 'sheets_update_values', {'work_id': request['work_id'], 'slot': saved['slot'],
                'reserve': True, 'row': saved, 'valueInputOption': 'RAW'})
        base_at = saved['shift_start_at']
    else:
        if instant(base_at) <= instant(now):
            raise IncompleteSetup('choose a future base before creating shifts')
        free=invoke(call,'sheets_get_values',{'free_slot':True})
        if free.get('slot') not in range(1,13) or not free.get('doc_id') or free.get('state')!='free':
            raise IncompleteSetup('no verified free slot; do not create a file or work row')
        binding = input_binding_for(request, free['slot'], free['doc_id'])
        saved = dict(request,slot=free['slot'],doc_id=free['doc_id'],input_binding=_binding_cell(binding),
                     dispatch_mode='at-shifts',shift_batch_id=request['run_id']+'/shifts',
                     shift_start_at=base_at,shift_status='planning',shift_plan_json=[],shift_ids_json={},state_range=GATE_RANGE)
        row = {k:v for k,v in saved.items() if k not in ('shift_start_at','shift_status','shift_plan_json','shift_ids_json')}
        invoke(call,'sheets_update_values',{'work_id':request['work_id'],'slot':saved['slot'],'reserve':True,'row':row,'valueInputOption':'RAW'})
        mapping = {k:saved[k] for k in ('shift_start_at','shift_status','shift_plan_json','shift_ids_json')}
        invoke(call,'sheets_update_values',{'work_id':request['work_id'],'range':SCHEDULES_RANGE,'owner_schedule_map':True,'patch':mapping,'valueInputOption':'RAW'})
    actual = invoke(call, 'sheets_get_values', {'work_id': request['work_id']})
    if not actual.get('found') or actual['row'] != saved:
        raise IncompleteSetup('request not verified')
    validate_input_binding(actual['row'].get('input_binding'), input_binding_for(saved, saved['slot'], saved['doc_id']))
    state_range=actual.get('state_range')
    if state_range!=GATE_RANGE or (saved.get('state_range') and state_range!=saved['state_range']):
        raise IncompleteSetup('verify actual appended range before shift creation')
    saved['state_range']=state_range
    plan = shift_plan(specs, saved, base_at, mode=mode)
    if not saved['shift_plan_json']:
        patch={'state_range':state_range,'shift_plan_json':plan,
               'shift_end_at':(max(instant(p['args']['schedule']['at']) for p in plan)
                               + timedelta(minutes=10)).isoformat().replace('+00:00','Z')}
        invoke(call,'sheets_update_values',{'work_id':request['work_id'],'range':SCHEDULES_RANGE,'owner_schedule_map':True,'patch':patch,'valueInputOption':'RAW'})
        saved.update(patch)
        check=invoke(call,'sheets_get_values',{'work_id':request['work_id']})
        if not check.get('found') or check['row']!=saved:
            raise IncompleteSetup('shift plan and actual row range not verified')
    if saved['shift_plan_json'] != plan:
        raise IncompleteSetup('do not change an existing shift plan')
    # No schedule mutation since regular readback; reuse that complete view.
    ids = {}
    require_capacity(rows, sum(not any(item['marker'] in r.get('delivery', {}).get('instruction', '').splitlines()
                                      for r in rows) for item in plan))
    try:
        for item in plan:
            own = [r for r in rows if item['marker'] in r.get('delivery', {}).get('instruction', '').splitlines()]
            if len(own) > 1:
                raise IncompleteSetup('ambiguous shift; no duplicate create')
            if own:
                if not shift_matches(own[0], item):
                    raise IncompleteSetup('existing shift differs; do not reuse')
                row = own[0]
            else:
                if instant(item['args']['schedule']['at']) <= instant(now):
                    raise IncompleteSetup('uncreated slot missed; do not reset used plan')
                response = invoke(call, 'nyxid__create_schedule', item['args']);row = response.get('schedule', {})
                if not row.get('id'):
                    raise IncompleteSetup('uncertain shift create; inventory before retry')
            ids[item['shift_id']] = row['id']
    except Exception as error:
        # A tool may have committed before timing out. Re-inventory once, keep
        # original T0/shift IDs, save only verified receipts, then stop; no relay.
        try:
            partial = inventory(call)
            known = {}
            for item in plan:
                own = [r for r in partial if item['marker'] in r.get('delivery', {}).get('instruction', '').splitlines()]
                if len(own) == 1 and shift_matches(own[0], item):
                    known[item['shift_id']] = own[0]['id']
            invoke(call, 'sheets_update_values', {'work_id': request['work_id'], 'range': SCHEDULES_RANGE,
                   'owner_schedule_map': True, 'patch': {'shift_ids_json': known, 'shift_status': 'incomplete'}, 'valueInputOption': 'RAW'})
        except Exception:
            pass  # Durable schedule markers still allow safe next-turn recovery.
        raise IncompleteSetup('shift creation incomplete; preserve receipts, repair missing only, end without delegation') from error
    verified = inventory(call)
    for item in plan:
        row = [r for r in verified if r['id'] == ids[item['shift_id']]]
        if len(row) != 1 or not shift_matches(row[0], item):
            raise IncompleteSetup('shift readback incomplete')
    # All planned employees are checked above. New extras are handled only at
    # the terminal fence, after every create and mapping write has finished.
    patch = {'shift_ids_json': ids, 'shift_status': 'scheduled'}
    invoke(call, 'sheets_update_values', {'work_id': request['work_id'], 'range': SCHEDULES_RANGE, 'owner_schedule_map': True, 'patch': patch, 'valueInputOption': 'RAW'})
    check = invoke(call, 'sheets_get_values', {'work_id': request['work_id']})
    if not check.get('found') or any(check['row'].get(k) != v for k, v in patch.items()):
        raise IncompleteSetup('shift mapping not verified')
    validate_input_binding(check['row'].get('input_binding'), input_binding_for(saved, saved['slot'], saved['doc_id']))
    try:
        removed_self_checks=final_schedule_fence(call,before_ids,specs,plan,ids,request,owner_agent_id=owner_agent_id)
    except Exception:
        # Do not leave a durable success receipt when the terminal gate failed.
        invoke(call,'sheets_update_values',{'work_id':request['work_id'],'range':SCHEDULES_RANGE,'owner_schedule_map':True,'patch':{'shift_status':'incomplete'},'valueInputOption':'RAW'})
        inventory(call)
        raise
    # FINAL ACTION: return/end turn. No create, remember, polling or owner report follows.
    return {'end_turn':True,'removed_self_checks':removed_self_checks,'scheduled': True, 'schedule_ids': regular_ids, 'shift_ids': ids, 'completed': False, 'cleanup_ids': deleted, 'capacity': capacity}
