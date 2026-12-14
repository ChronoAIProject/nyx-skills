"""Single source for native Google paths, named ranges and setup coverage.

This is an offline reference, not an employee impersonation or network tool.
Runtime uses canonical named aliases; their A1 coordinates are generated here.
"""
from copy import deepcopy
from datetime import datetime
import re

GATE_RANGE = 'ContentGate'
CONTROL_RANGE = 'ContentControl'
MEMBERS_RANGE = 'ContentMembers'
SCHEDULES_RANGE = 'ContentSchedules'
EVENTS_RANGE = 'ContentEvents'
MEDIA_RANGE = 'ContentMedia'
ARCHIVE_RANGE = 'ContentArchive'
RECIPE_RANGE = 'ContentRecipe'
PERFORMANCE_RANGE = 'ContentPerformance'
RECIPE_CALC_RANGE = 'ContentRecipeCalc'
RECIPE_KEYS_RANGE = 'ContentRecipeKeys'
PERFORMANCE_LEFT_RANGE = 'ContentPerformanceLeft'
PERFORMANCE_RIGHT_RANGE = 'ContentPerformanceRight'
PERFORMANCE_COLUMNS = ('post_id','published_at','pillar','hook','image_format','art_style','slot','hashtag','impressions','events','source','collected_at','gap','run_mode','work_id','like_count','retweet_count','reply_count','quote_count','bookmark_count')
RECIPE_ROLES = {'planner','writer','studio'}
# One column source for schemas, role write plans, A1 transport and operations.
COLUMNS = ('slot','doc_id','work_id','revision','state','state_version',
           'claim_role','claim_actor','claim_token','lease_until','attempts',
           'draft_ref','media_ref','input_binding','last_event_id','not_before')
COLUMN_INDEX = {name: i for i, name in enumerate(COLUMNS)}

# L/draft_ref schema shares the physical COLUMNS source; no new worksheet column.
# revisionId is original provenance/local CAS only. Same manuscript compares
# doc_id + the exact server modifiedTime; version is diagnostic, never a gate.
DRAFT_REF_FIELDS = ('doc_id','revisionId','modifiedTime')
DRAFT_IDENTITY_FIELDS = ('doc_id','modifiedTime')
DRAFT_REF_MAX_LENGTHS = {'doc_id':128,'revisionId':256,'modifiedTime':35}

def valid_modified_time(value):
    # RFC3339 returned by Drive, up to 9 fractional digits and an explicit zone.
    # Validate only: retain the exact original string, never parse/reformat it.
    if not isinstance(value,str) or len(value)>DRAFT_REF_MAX_LENGTHS['modifiedTime']:
        return False
    if re.fullmatch(r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(?:\.\d{1,9})?(?:Z|[+-]\d{2}:\d{2})',value) is None:
        return False
    try:datetime.fromisoformat(value.replace('Z','+00:00'))
    except ValueError:return False
    return True

def validate_draft_reference(ref,doc_id=None):
    if (not isinstance(ref,dict) or set(ref)!=set(DRAFT_REF_FIELDS)
            or any(not isinstance(ref[k],str) or not 0<len(ref[k])<=DRAFT_REF_MAX_LENGTHS[k] for k in DRAFT_REF_FIELDS)
            or (doc_id is not None and ref['doc_id']!=doc_id) or not valid_modified_time(ref['modifiedTime'])):
        raise ValueError('complete original document/modifiedTime reference required; legacy refs need a new writer round')
    return dict(ref)

def draft_reference_from_results(document,metadata=None):
    # Native callers bind BOTH raw responses. Offline stable_document carries
    # the raw metadata field forward in its result, without model transcription.
    metadata=document if metadata is None else metadata
    if any(not isinstance(v,dict) or v.get('truncated') or v.get('ref') for v in (document,metadata)):
        raise ValueError('complete original Docs and Drive results required')
    did=document.get('documentId')
    if metadata is not document and metadata.get('id')!=did:
        raise ValueError('Docs and Drive refer to different fixed slots')
    return validate_draft_reference(dict(doc_id=did,revisionId=document.get('revisionId'),modifiedTime=metadata.get('modifiedTime')))

# Control layout shares this source too; original fourteen positions never move.
CONTROL_COLUMNS = ('company','mode','policy_revision','daily_target','image_budget',
    'owner_report_choice','report_destination','members','run_mode','run_id',
    'schedules','state_contract','timezone','last_report_window','verified_account')
CONTROL_HEADERS = ('公司','模式','规则修订','每日期望条数','图片预算','老板汇报选择',
    '汇报位置','成员JSON','运行模式','运行编号','日程映射JSON','状态契约','时区',
    '最后汇报窗口','X账号JSON')
CONTROL_INDEX = {name: i for i, name in enumerate(CONTROL_COLUMNS)}
# All employee PUTs span two cells; none crosses owner-only N.
PART_COLUMNS = {'identity': ('work_id','revision'), 'state': ('state','state_version'),
    'claim': ('claim_role','claim_actor'), 'lease': ('claim_token','lease_until'),
    'attempts': ('lease_until','attempts'), 'refs': ('draft_ref','media_ref'),
    'outcome': ('last_event_id','not_before')}
WORKER_PARTS = {part: (COLUMN_INDEX[first], COLUMN_INDEX[last]+1)
                for part,(first,last) in PART_COLUMNS.items()}
# Native one_of: 1..100 per value rule; reserve ten values for growth.
NATIVE_ONE_OF_LIMIT = 100
RULE_HEADROOM = 10
RULE_VALUE_BUDGET = NATIVE_ONE_OF_LIMIT - RULE_HEADROOM
LOG_RANGES = (EVENTS_RANGE, MEDIA_RANGE, ARCHIVE_RANGE)
OWNER_ONLY_RANGES = (CONTROL_RANGE, MEMBERS_RANGE, SCHEDULES_RANGE)
ENDPOINTS = {
    'sheets_get_values': ('GET', '/v4/spreadsheets/{spreadsheetId}/values/{range}'),
    'sheets_update_values': ('PUT', '/v4/spreadsheets/{spreadsheetId}/values/{range}'),
    'sheets_append_values': ('POST', '/v4/spreadsheets/{spreadsheetId}/values/{range}:append'),
    'docs_get_document': ('GET', '/v1/documents/{documentId}'),
    'docs_batch_update_document': ('POST', '/v1/documents/{documentId}:batchUpdate'),
    'drive_get_file': ('GET', '/drive/v3/files/{fileId}'),
    'drive_update_file': ('PATCH', '/drive/v3/files/{fileId}'),
    'drive_copy_file': ('POST', '/drive/v3/files/{fileId}/copy'),
}


def slot_range(slot, part='order'):
    if not isinstance(slot, int) or isinstance(slot, bool) or not 1 <= slot <= 12:
        raise ValueError('fixed slot 1..12 required')
    stem = {'order': 'ContentOrder', 'tail': 'ContentOrderTail', **{p: 'ContentOrder'+p.title() for p in WORKER_PARTS}}[part]
    return f'{stem}{slot:02d}'


def write_a1(slot, part):
    """A1 diagnostic coordinate; transport uses its generated named alias."""
    slot_range(slot)
    start, end = WORKER_PARTS[part]
    return "'工作单'!%s%d:%s%d" % (chr(65+start), slot+1, chr(64+end), slot+1)


def write_range_table():
    return {write_a1(slot, part): dict(tab='工作单', startRowIndex=slot,
        endRowIndex=slot+1, startColumnIndex=a, endColumnIndex=b)
        for slot in range(1,13) for part,(a,b) in WORKER_PARTS.items()}


def range_table():
    rows = {
        GATE_RANGE: ('工作单', 1, 13, 0, COLUMN_INDEX['attempts']+1),
        CONTROL_RANGE: ('控制', 1, 2, 0, len(CONTROL_COLUMNS)),
        MEMBERS_RANGE: ('控制', 1, 2, 7, 8),
        SCHEDULES_RANGE: ('控制', 1, 2, 10, 11),
        EVENTS_RANGE: ('事件', 0, None, 0, 18),
        MEDIA_RANGE: ('媒体回执', 0, None, 0, 15),
        ARCHIVE_RANGE: ('归档', 0, None, 0, 4),
        RECIPE_RANGE: ('Recipe', 1, 36, 0, 13),
        PERFORMANCE_RANGE: ('Performance', 1, 201, 0, 20),
        PERFORMANCE_LEFT_RANGE: ('Performance', 1, 201, 0, 9),
        PERFORMANCE_RIGHT_RANGE: ('Performance', 1, 201, 10, 20),
        RECIPE_CALC_RANGE: ('RecipeCalc', 1, 33, 0, 20),
        RECIPE_KEYS_RANGE: ('RecipeCalc', 1, 33, 0, 2),
    }
    for slot in range(1, 13):
        for part, (start, end) in {'order': (0, len(COLUMNS)), 'tail': (COLUMN_INDEX['draft_ref'], len(COLUMNS)), **WORKER_PARTS}.items():
            rows[slot_range(slot, part)] = ('工作单', slot, slot + 1, start, end)
    return {name: dict(tab=tab, startRowIndex=sr, endRowIndex=er,
                       startColumnIndex=sc, endColumnIndex=ec)
            for name, (tab, sr, er, sc, ec) in rows.items()}


def recipe_write_ranges():
    """Literal Google A1 blocks, also the exact allowed producer path values.

    The producer can advance an offset without rewriting the start of a named
    range. No extra named aliases or employee state permissions are introduced.
    40 blocks per performance half +7 recipe +7 group-key blocks =94 values,
    within native100; each block max5 rows,13cols,128scalars/cell ->49920 bytes.
    """
    result={}
    for name in (RECIPE_RANGE,PERFORMANCE_LEFT_RANGE,PERFORMANCE_RIGHT_RANGE,RECIPE_KEYS_RANGE):
        v=range_table()[name]
        for start in range(v['startRowIndex'],v['endRowIndex'],5):
            end=min(start+5,v['endRowIndex'])
            a1="'%s'!%s%d:%s%d"%(v['tab'],chr(65+v['startColumnIndex']),start+1,chr(64+v['endColumnIndex']),end)
            result[a1]=dict(tab=v['tab'],startRowIndex=start,endRowIndex=end,startColumnIndex=v['startColumnIndex'],endColumnIndex=v['endColumnIndex'])
    assert len(result)==94 and len(result)<=NATIVE_ONE_OF_LIMIT
    return result

def named_range_requests(sheet_ids):
    """Owner-only sheets_batch_update_spreadsheet requests; never worker scope."""
    requests = []
    for name, spec in range_table().items():
        grid = {k: v for k, v in spec.items() if k != 'tab' and v is not None}
        grid['sheetId'] = sheet_ids[spec['tab']]
        requests.append({'addNamedRange': {'namedRange': {'name': name, 'range': grid}}})
    return requests


def ranges_for(role, tool):
    if tool == 'sheets_get_values':
        return [GATE_RANGE, CONTROL_RANGE, MEMBERS_RANGE, SCHEDULES_RANGE, EVENTS_RANGE, MEDIA_RANGE] + [
            slot_range(s) for s in range(1, 13)
        ] + ([ARCHIVE_RANGE] if role == 'ledger' else []) + ([RECIPE_RANGE] if role in RECIPE_ROLES else [])
    if tool == 'sheets_update_values':
        # A/B and N are owner-only; precise two-cell writes only.
        return [slot_range(s, part) for s in range(1, 13) for part in WORKER_PARTS]
    if tool == 'sheets_append_values':
        return [EVENTS_RANGE] + ([MEDIA_RANGE] if role == 'studio' else []) + ([ARCHIVE_RANGE] if role == 'ledger' else [])
    raise ValueError('not a Sheets operation')


def check_input_budget(rules):
    """Check every native value rule, not a per-employee summed allowance."""
    largest = 0
    def walk(value):
        nonlocal largest
        if isinstance(value, dict):
            if value.get('type') == 'one_of':
                values = value.get('values')
                if not isinstance(values, list) or not 1 <= len(values) <= RULE_VALUE_BUDGET:
                    raise ValueError('one_of exceeds 90-value project budget (native 100, reserve 10)')
                if len({repr(v) for v in values}) != len(values):
                    raise ValueError('duplicate one_of values')
                largest = max(largest, len(values))
            elif value.get('type') == 'exact':
                if 'value' not in value: raise ValueError('exact requires one literal value')
                largest = max(largest, 1)
            for child in value.values(): walk(child)
        elif isinstance(value, list):
            for child in value: walk(child)
    walk(rules)
    return {'nativeLimit': NATIVE_ONE_OF_LIMIT, 'reserved': RULE_HEADROOM, 'budget': RULE_VALUE_BUDGET, 'largest': largest}


def validate_resources(resources):
    slots = resources.get('slot_doc_ids', [])
    ids = slots + [resources.get('daily_doc_id'), resources.get('archive_folder_id'), resources.get('sheet_id')]
    if len(slots) != 12 or len(set(ids)) != 15 or not all(isinstance(v, str) and v and len(v)<=128 and '{{' not in v for v in ids):
        raise ValueError('twelve distinct real slots, daily Doc, folder and Sheet required')


def shape_matches(shape, value):
    """Conservative matcher for the generated subset of native InputRules."""
    kind = shape.get('type')
    if kind == 'exact': return value == shape['value']
    if kind == 'one_of': return value in shape['values']
    if kind == 'string': return isinstance(value, str) and len(value) <= shape['max_length']
    if kind == 'integer': return type(value) is int and shape['minimum'] <= value <= shape['maximum']
    if kind == 'array': return isinstance(value, list) and len(value) <= shape['max_items'] and all(shape_matches(shape['items'], v) for v in value)
    if kind == 'object':
        return isinstance(value, dict) and set(value) <= set(shape['properties']) and set(shape.get('required', [])) <= set(value) and all(shape_matches(shape['properties'][k], v) for k, v in value.items())
    return False


def matches_input(rule, call):
    """call is split into native path/query/body, after URL decoding once."""
    if any(k not in call.get('path', {}) or not shape_matches(v, call['path'][k]) for k, v in rule.get('path', {}).items()): return False
    if 'query' in rule:
        query = call.get('query', {})
        if set(query) - set(rule['query']): return False
        for key, spec in rule['query'].items():
            if key not in query:
                if spec.get('required'): return False
            elif 'rule' not in spec or not shape_matches(spec['rule'], query[key]): return False
    return 'body' not in rule or shape_matches(rule['body'], call.get('body'))


def runtime_calls(role, resources):
    """Exhaust every range and every Doc/file ID, including readback paths.

    Sample bodies cover each concrete operation variant; arbitrary text length
    remains checked by native InputRules at runtime, not inferred from examples.
    """
    from content_docs import ROLE_OPS, META_FIELDS, READ_FIELDS, REV_FIELDS
    validate_resources(resources)
    calls = []
    def add(tool, path, query=None, body=None):
        row = {'tool': tool, 'path': path, 'query': query or {}}
        if body is not None: row['body'] = body
        calls.append(row)
    for tool in sorted(ROLE_OPS[role]):
        if tool.startswith('sheets_'):
            for name in ranges_for(role, tool):
                query = {} if tool == 'sheets_get_values' else {'valueInputOption': 'RAW'}
                if tool == 'sheets_append_values': query['insertDataOption'] = 'INSERT_ROWS'
                add(tool, {'spreadsheetId': resources['sheet_id'], 'range': name}, query,
                    None if tool == 'sheets_get_values' else {'values': [['sample', '1']], 'majorDimension': 'ROWS'})
                if tool=='sheets_update_values' and 'Lease' in name:
                    add(tool, {'spreadsheetId': resources['sheet_id'], 'range': name}, query, {'values': [['', '']], 'majorDimension': 'ROWS'})
        elif tool == 'docs_get_document':
            for doc in resources['slot_doc_ids'] + ([resources['daily_doc_id']] if role == 'ledger' else []):
                for fields in (META_FIELDS, READ_FIELDS, REV_FIELDS):
                    add(tool, {'documentId': doc}, {'fields': fields, 'suggestionsViewMode': 'SUGGESTIONS_INLINE'})
        elif tool == 'docs_batch_update_document':
            for doc in resources['slot_doc_ids'] + ([resources['daily_doc_id']] if role == 'ledger' else []):
                if role == 'publisher':
                    edits = [{'createNamedRange': {'name': 'publish-intent/work/r1/token', 'range': {'startIndex': 1, 'endIndex': 2}}}]
                else:
                    edits = ([{'deleteContentRange': {'range': {'startIndex': 12, 'endIndex': 14}}}, {'deleteNamedRange': {'namedRangeId': 'old-intent'}}] if role=='ledger' else [{'deleteContentRange': {'range': {'startIndex': 12, 'endIndex': 14}}}, {'insertText': {'location': {'index': 12}, 'text': '正文\n'}}])
                add(tool, {'documentId': doc}, body={'requests': edits, 'writeControl': {'requiredRevisionId': 'native-revision'}})
        elif tool == 'drive_get_file':
            from content_docs import DRIVE_FIELDS
            for doc in resources['slot_doc_ids']+([resources['daily_doc_id']] if role=='ledger' else []):
                add(tool, {'fileId': doc}, {'fields': DRIVE_FIELDS})
        elif tool == 'drive_update_file':
            for doc in resources['slot_doc_ids']:
                add(tool, {'fileId': doc}, {'fields': 'id,name'}, {'name': '社媒运营｜稿件｜槽01（空）'})
        elif tool == 'drive_copy_file':
            for doc in resources['slot_doc_ids']:
                add(tool, {'fileId': doc}, {'fields': 'id,name,parents,webViewLink'}, {'name': '稿件归档', 'parents': [resources['archive_folder_id']]})
    return calls


def check_coverage(role, resources, actual_rules):
    from content_docs import operation_inputs
    expected = operation_inputs(role, resources)
    budget = check_input_budget(actual_rules)
    check_worker_writes(role, resources, actual_rules)
    calls = runtime_calls(role, resources)
    errors = [f'{c["tool"]}:{c["path"]}' for c in calls if c['tool'] not in actual_rules or not matches_input(actual_rules[c['tool']], c)]
    # Matching examples alone cannot prove least privilege. Require canonical
    # closed scopes too; extra/absent constraints and broad paths fail setup.
    if actual_rules != expected: errors.append('readback differs from generated exact role selection')
    if errors: raise ValueError('operations coverage failed: ' + '; '.join(errors[:5]))
    return {'role': role, 'callsChecked': len(calls), 'passed': True, 'mode': 'operations-readback-simulation', 'valueBudget': budget}


def check_worker_writes(role, resources, rules):
    """Independent negative checks, including values spilling past named ranges."""
    table = write_range_table() | range_table()
    for tool in ('sheets_update_values', 'sheets_append_values'):
        rule = rules.get(tool)
        if not rule: raise ValueError('missing worker write rules')
        path = rule.get('path', {})
        if path.get('spreadsheetId') != {'type': 'exact', 'value': resources['sheet_id']}:
            raise ValueError('worker write must bind exact company Sheet')
        shape = path.get('range', {})
        if shape.get('type') != 'one_of' or not shape.get('values') or set(shape['values']) != set(ranges_for(role, tool)):
            raise ValueError('employee may not write owner controls or unlisted ranges')
        body = rule.get('body', {}).get('properties', {}).get('values', {})
        width = 2 if tool == 'sheets_update_values' else 18
        if body.get('max_items') != 1 or body.get('items', {}).get('max_items') != width:
            raise ValueError('worker values may spill beyond permitted range')
        for name in shape['values']:
            spec = table[name]
            if spec['tab'] == '控制': raise ValueError('owner-only control mapping')
            if tool == 'sheets_update_values':
                if (spec['tab'] != '工作单' or spec['endRowIndex'] - spec['startRowIndex'] != 1
                    or spec['endColumnIndex'] - spec['startColumnIndex'] != 2
                    or spec['startColumnIndex'] < 2
                    or spec['startColumnIndex'] <= 13 < spec['endColumnIndex']):
                    raise ValueError('employee write overlaps fixed IDs or owner input')
    return True


def selected_rules(selection):
    """Map only selected IDs, not every catalog operation, to stable names."""
    if selection.get('all_operations') or selection.get('rules'):
        raise ValueError('only exact endpoint selections allowed')
    catalog = {op['endpoint_id']: op for op in selection['operations']}
    names = {v: k for k, v in ENDPOINTS.items()}
    result = {}
    ids = selection['endpoint_ids']
    if len(ids) != len(set(ids)): raise ValueError('duplicate selected endpoint')
    for eid in ids:
        op = catalog.get(eid, {})
        name = names.get((op.get('method'), op.get('path')))
        if not name or eid not in selection.get('inputs', {}) or name in result:
            raise ValueError('missing/extra endpoint or input rules')
        result[name] = deepcopy(selection['inputs'][eid])
    if set(selection.get('inputs', {})) != set(ids): raise ValueError('unexpected input endpoint')
    return result


def verify_setup(role, resources, actual_rules, gate_rows, named_ranges, sheet_ids, documents, sheet_row_counts=None):
    """Read-only setup gate. Inputs must be complete owner readbacks.

    No native impersonation tool exists at 898fdf24. This fallback checks exact
    persisted operations and owner GETs; it never claims an employee tool ran.
    """
    validate_resources(resources)
    if len(gate_rows) != 12: raise ValueError('all twelve slot rows required')
    for slot, row in enumerate(gate_rows, 1):
        if len(row) < 2 or str(row[0]) != str(slot) or row[1] != resources['slot_doc_ids'][slot-1]:
            raise ValueError('fixed slot mapping mismatch')
    expected = {r['addNamedRange']['namedRange']['name']: r['addNamedRange']['namedRange']['range'] for r in named_range_requests(sheet_ids)}
    actual = {r['name']: r['range'] for r in named_ranges}
    if len(actual) != len(named_ranges): raise ValueError('duplicate named ranges')
    # Sheets can return an explicit current grid end for a whole-column name.
    # Preserve exact sheet/columns and slot rows; only log ends use grid semantics.
    for name, grid in expected.items():
        got = dict(actual.get(name, {}))
        if name in LOG_RANGES and 'endRowIndex' in got:
            rows = (sheet_row_counts or {}).get(range_table()[name]['tab'])
            if type(rows) is not int or rows < 1 or got['endRowIndex'] != rows:
                raise ValueError('log range does not cover verified current grid')
            got.pop('endRowIndex')
        # Omitted zero starts are equivalent under Google GridRange semantics.
        for key in ('startRowIndex', 'startColumnIndex'):
            if grid.get(key) == 0: got.setdefault(key, 0)
        if got != grid: raise ValueError('named range missing, shifted or aliases not canonical: ' + name)
    for did in resources['slot_doc_ids'] + ([resources['daily_doc_id']] if role == 'ledger' else []):
        doc = documents.get(did, {})
        if doc.get('documentId') != did or not doc.get('revisionId') or doc.get('truncated'):
            raise ValueError('actual fixed Doc GET/revision missing')
    return check_coverage(role, resources, actual_rules)


def setup_then_schedule(readbacks, schedule):
    """Fail closed before any work schedule, using every member's readback.

    readbacks maps actual employee IDs to the named verify_setup arguments.
    schedule is the existing schedule-reconciliation adapter, called once only
    after every gate passes. A missing member must be rejected by the caller's
    existing distinct-role/team inventory before assembling these readbacks.
    """
    if not readbacks: raise ValueError('complete team readbacks required')
    reports = {}
    for actor, arguments in readbacks.items():
        if not actor: raise ValueError('actual employee ID required')
        reports[actor] = verify_setup(**arguments)
    return {'gates': reports, 'schedules': schedule()}


def read_operation_pages(call, subagent, service_id, first_page=None):
    """Native get_agent_operations cursor pages; never treat partial as absent."""
    selected, seen, cursor, revision = None, set(), None, None
    snapshot, offset, total = None, 0, None
    while True:
        args = {'subagent': subagent, 'service_id': service_id, 'limit': 50}
        if cursor: args['cursor'] = cursor
        page = first_page if first_page is not None else call('nyxid__get_agent_operations', args)
        first_page = None
        if not isinstance(page, dict) or page.get('ref') or type(page.get('complete')) is not bool:
            raise ValueError('complete operations readback required')
        # Native discovery deliberately sets truncated=!complete on valid pages.
        # Merge those pages using snapshot/offset; a truncated final result fails.
        if not page.get('snapshot') or page.get('offset') != offset or type(page.get('count')) is not int:
            raise ValueError('missing page identity or offset')
        if snapshot is not None and (snapshot != page['snapshot'] or total != page.get('total')):
            raise ValueError('scope snapshot changed; restart readback')
        snapshot, total = page['snapshot'], page.get('total')
        offset += page['count']
        if type(total) is not int or page['count'] <= 0 or offset > total:
            raise ValueError('invalid page size')
        for service in page.get('services', []):
            if service['service_id'] != service_id: raise ValueError('wrong connection')
            if revision is not None and revision != service['revision']: raise ValueError('scope changed; restart readback')
            revision = service['revision']
            if selected is None: selected = dict(service, endpoint_ids=[], rules=[], inputs={}, operations=[])
            for key in ('endpoint_ids', 'rules', 'operations'):
                for item in service.get(key, []):
                    if item not in selected[key]: selected[key].append(deepcopy(item))
            for key, val in service.get('inputs', {}).items():
                if key in selected['inputs'] and selected['inputs'][key] != val: raise ValueError('conflicting input pages')
                selected['inputs'][key] = deepcopy(val)
        if page['complete'] is True:
            if page.get('next_cursor') or page.get('truncated') or offset != total or selected is None:
                raise ValueError('invalid final operations page')
            selected['_discovery']={'snapshot':snapshot,'revision':revision,'total':total}
            return selected
        cursor = page.get('next_cursor')
        if not cursor or cursor in seen: raise ValueError('incomplete/repeated cursor')
        seen.add(cursor)


def _migrate_from_readback(call, role, resources, subagent, service_id, old):
    """Reuse the one fully read preflight view; expected_revision fences changes."""
    from content_docs import operation_inputs
    expected=operation_inputs(role,resources)
    try:
        if selected_rules(old)==expected:
            return old,check_coverage(role,resources,selected_rules(old))
    except (ValueError,KeyError):
        pass
    catalog={(op['method'],op['path']):op['endpoint_id'] for op in old['operations']}
    if any(ENDPOINTS[name] not in catalog for name in expected):
        raise ValueError('required endpoint missing from complete catalog; no partial migration')
    from operations_validator import build_payload
    native=[dict(op,service_id=service_id,is_active=True) for op in old['operations']]
    payload=build_payload(role,resources,subagent,service_id,old['revision'],native)
    receipt=call('nyxid__set_agent_operations',payload)
    # Native success only returns actor/service/revision; never infer saved inputs
    # from the submitted payload. One complete post-write read remains mandatory.
    if receipt and (receipt.get('agent_id')!=subagent or receipt.get('service_id')!=service_id
                    or receipt.get('revision')!=old['revision']+1):
        raise ValueError('operation replacement refused or receipt identity/revision differs')
    fresh=read_operation_pages(call,subagent,service_id)
    if fresh['revision']!=old['revision']+1:raise ValueError('migration revision changed; stop and reread')
    return fresh,check_coverage(role,resources,selected_rules(fresh))


def migrate_operations(call, role, resources, subagent, service_id):
    """Standalone one-read preflight, one revision-checked replace, one readback."""
    from operations_result_parts import ResultParts
    call=call if isinstance(call,ResultParts) else ResultParts(call)
    old=read_operation_pages(call,subagent,service_id)
    return _migrate_from_readback(call,role,resources,subagent,service_id,old)[1]


def _target_digest(role,resources):
    # Computed by Python from the permission contract, never by the model and
    # never from manuscript text. Detect changed role/resources/limits on resume.
    import hashlib,json
    from content_docs import operation_inputs
    return hashlib.sha256(json.dumps(operation_inputs(role,resources),sort_keys=True,
                                    ensure_ascii=False,separators=(',',':')).encode()).hexdigest()


def _save_checkpoint(member,resources,saved,report):
    meta=saved.get('_discovery',{})
    return {'passed':True,'proof_version':1,'role':member['role'],
            'service_id':member['service_id'],'revision':saved['revision'],
            'snapshot':meta.get('snapshot'),'target':_target_digest(member['role'],resources),
            'coverage':report}


def _valid_checkpoint(member,resources,checkpoint):
    return (checkpoint.get('passed') is True and checkpoint.get('proof_version')==1
            and checkpoint.get('role')==member['role'] and checkpoint.get('service_id')==member['service_id']
            and checkpoint.get('target')==_target_digest(member['role'],resources)
            and isinstance(checkpoint.get('coverage'),dict) and checkpoint['coverage'].get('passed') is True
            and isinstance(checkpoint.get('snapshot'),str) and bool(checkpoint['snapshot']))


def _probe_matches(page,member,checkpoint):
    services=page.get('services',[]) if isinstance(page,dict) else []
    return (isinstance(page,dict) and page.get('snapshot')==checkpoint['snapshot']
            and page.get('offset')==0 and page.get('count')==1
            and type(page.get('total')) is int and page['total']>=1
            and type(page.get('complete')) is bool
            and page.get('complete')==(page['total']==1)
            and page.get('truncated')==(page['total']!=1)
            and bool(page.get('next_cursor'))==(page['total']!=1)
            and len(services)==1 and services[0].get('service_id')==member['service_id']
            and services[0].get('revision')==checkpoint['revision'])


def _probe(call,member):
    return call('nyxid__get_agent_operations',{'subagent':member['subagent'],
                'service_id':member['service_id'],'limit':1})


def verify_team_checkpoint(call,members,resources,checkpoint):
    """Stage 2 is light-only: any stale proof stops, never pages or migrates.

    The native full-view snapshot is bound to caller/key/thread/catalog/scopes;
    exact equality reuses only a previously COMPLETE Stage-1 proof. A different
    caller/thread must upgrade again, not silently transfer that proof.
    """
    from operations_result_parts import ResultParts
    call=call if isinstance(call,ResultParts) else ResultParts(call)
    if any(not _valid_checkpoint(m,resources,checkpoint.get(m['subagent'],{})) for m in members):
        raise ValueError('upgrade checkpoint missing or target changed; upgrade in another turn')
    for member in members:
        saved=checkpoint[member['subagent']]
        if not _probe_matches(_probe(call,member),member,saved):
            raise ValueError('upgrade checkpoint changed; upgrade in another turn')
    return True


def _read_checkpoint(call,member,resources,checkpoint):
    """Stage 1 may fall back to full paging; reuse the changed first page."""
    if not _valid_checkpoint(member,resources,checkpoint):
        return read_operation_pages(call,member['subagent'],member['service_id']),None
    page=_probe(call,member)
    if _probe_matches(page,member,checkpoint):
        return None,dict(checkpoint['coverage'],verification='unchanged-full-native-snapshot')
    return read_operation_pages(call,member['subagent'],member['service_id'],first_page=page),None


class MigrationStopped(ValueError):
    """Internal checkpoint only. Do not expose IDs/errors to merchant replies."""
    def __init__(self,failed,completed,reason):
        super().__init__('operations migration stopped; no schedules: '+str(reason))
        self.failed=failed;self.completed=list(completed)


def migrate_team_operations(call,members,resources,checkpoint=None):
    """Preflight once per member, replace from it, verify once, checkpoint safely.

    Tool-result fragments are consumed once per ref/part in this turn. A previous
    complete success gets one live snapshot+revision probe, not another full scan.
    All writes remain revision-fenced; changed snapshots are fully revalidated.
    """
    from operations_validator import build_payload
    from operations_result_parts import ResultParts
    call=call if isinstance(call,ResultParts) else ResultParts(call)
    checkpoint={} if checkpoint is None else checkpoint
    completed=[];pending={}
    def verify(member):
        key=member['subagent']
        saved,light=_read_checkpoint(call,member,resources,checkpoint.get(key,{}))
        if light:return light
        report=check_coverage(member['role'],resources,selected_rules(saved))
        checkpoint[key]=_save_checkpoint(member,resources,saved,report)
        return report
    try:
        # All complete payloads are checked before any replacement. The exact
        # preflight view is reused; no second full old-scope scan before set.
        for member in members:
            key=member['subagent']
            old,light=_read_checkpoint(call,member,resources,checkpoint.get(key,{}))
            if light:
                completed.append(key);continue
            native=[dict(op,service_id=member['service_id'],is_active=True) for op in old['operations']]
            build_payload(member['role'],resources,key,member['service_id'],old['revision'],native)
            pending[key]=old
        for member in members:
            key=member['subagent']
            if key in completed:continue
            saved,result=_migrate_from_readback(call,member['role'],resources,key,member['service_id'],pending[key])
            checkpoint[key]=_save_checkpoint(member,resources,saved,result)
            completed.append(key)
    except Exception as error:
        failed=member['subagent'];readback_errors=[]
        for prior in members:
            if prior['subagent'] in completed:
                try:verify(prior)
                except Exception as e:readback_errors.append(str(e));checkpoint[prior['subagent']]={'passed':False}
        checkpoint['failed']=failed;checkpoint['readback_errors']=readback_errors
        raise MigrationStopped(failed,completed,error) from error
    checkpoint.pop('failed',None);checkpoint.pop('readback_errors',None)
    # Expose the exact rule sets for verify_setup without a second tool read.
    # Reconstructing the target is justified only AFTER this call proved native
    # full readback equality, or matched a trusted full-view snapshot live.
    # This is not an echo of an unverified set payload. Resource GETs remain live.
    from content_docs import operation_inputs
    evidence={m['subagent']:{'rules':operation_inputs(m['role'],resources),
                            'snapshot':checkpoint[m['subagent']]['snapshot'],
                            'revision':checkpoint[m['subagent']]['revision'],
                            'target':checkpoint[m['subagent']]['target'],
                            'mode':'native-proof'} for m in members}
    return {'passed':True,'members':completed,'schedulesCreated':0,'operationsEvidence':evidence}


def bootstrap_team_operations(call,members,resources,checkpoint=None):
    """Fresh idle specialists only: native grant precedes per-role narrowing.

    No work, ingress or schedules may exist (verified by the setup adapter).
    grant_subagent is additive and does not dispatch. It is not an atomic scope
    grant: finish this role's revision-fenced narrowing/readback before granting
    the next. Native GET proves the service grant; no invented grants tool or
    extra Google account. Previously verified roles are probed, not re-granted.
    """
    from operations_result_parts import ResultParts
    call=call if isinstance(call,ResultParts) else ResultParts(call)
    checkpoint={} if checkpoint is None else checkpoint
    completed=[];evidence={}
    try:
        for member in members:
            key=member['subagent']
            if not checkpoint.get(key,{}).get('passed'):
                receipt=call('nyxid__grant_subagent',dict(subagent=key,services=[member['service_id']],account_read=False))
                if receipt.get('error') or receipt.get('not_granted'):
                    raise ValueError('existing Google connection was not granted')
            result=migrate_team_operations(call,[member],resources,checkpoint)
            evidence.update(result['operationsEvidence']);completed.append(key)
    except Exception as error:
        # Preserve already narrowed roles; recheck their live revisions before
        # saving the stop. Never create a task/schedule or fall back to dispatch.
        for prior in members:
            if prior['subagent'] in completed:
                try:migrate_team_operations(call,[prior],resources,checkpoint)
                except Exception:checkpoint[prior['subagent']]={'passed':False}
        checkpoint['failed']=member['subagent']
        raise MigrationStopped(member['subagent'],completed,error) from error
    checkpoint.pop('failed',None)
    return dict(passed=True,members=completed,schedulesCreated=0,operationsEvidence=evidence)
