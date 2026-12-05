"""Rehearsal studio adapter: after gate/claim; no Doc, image service or X calls."""
REHEARSAL_SHA = '21f2c19ee24680602803deed5ef2aea8e2e6d5c8bc5d50a87b16189175b66c18'
from content_resources import MEDIA_RANGE, EVENTS_RANGE

def rehearsal_studio(call, item, *, owns, advance):
    required = ('spreadsheetId', 'slot', 'work_id', 'revision', 'run_id', 'account', 'claim_token', 'draft_ref', 'actor_id')
    if any(not item.get(k) for k in required) or item.get('run_mode') != 'rehearsal' or not owns():
        raise ValueError('verified current rehearsal claim required')
    # A fresh dict copied from the slot, never reconstructed opaque values.
    ref = dict(item['draft_ref'])
    from content_docs import verify_binding
    canonical = dict(item,doc_id=item.get('doc_id',ref.get('doc_id')))
    verify_binding(canonical,*item.get('binding_refs',()))
    if set(ref) != {'doc_id', 'revisionId', 'drive_version'} or not all(ref.values()): raise ValueError('upstream draft_ref required')
    eid = f"{item['work_id']}/{item['revision']}/{item['run_id']}/image/studio"
    receipt = dict(event_id=eid, rehearsal=True, runtime='rehearsal-placeholder', run_id=item['run_id'],
        account=item['account'], sha256=REHEARSAL_SHA, asset='package:references/rehearsal-placeholder.png.b64',
        media_id=None, expires_at=None, ocr='not-run-rehearsal', visual='not-run-rehearsal', draft_ref=ref)
    import json
    # The same canonical object feeds BOTH independent receipt rows.
    media = [eid, item['work_id'], str(item['revision']), json.dumps(ref), 'not-run-rehearsal', receipt['asset'], REHEARSAL_SHA, 'not-run-rehearsal', 'not-run-rehearsal', item['account'], '', '', 'rehearsal-placeholder', 'rehearsal', item['run_id']]
    event = [eid, item['work_id'], str(item['revision']), 'studio', item['actor_id'], 'image', str(item.get('at','')), 'rehearsal', item['run_id'], '', '', '', '', json.dumps(ref), '', item['claim_token'], str(item.get('state_version','')), json.dumps({'media_ref':eid,'rehearsal':True})]
    def read_rows(rng):
        result = call('sheets_get_values', {'spreadsheetId': item['spreadsheetId'], 'range': rng})
        if not isinstance(result, dict) or result.get('truncated') or result.get('ref') or not isinstance(result.get('values', []), list):
            raise ValueError('complete receipt readback required')
        return result.get('values', [])
    verify_binding(canonical,json.loads(media[3]),json.loads(event[13]))
    from content_limits import validate_call
    from operations_validator import guard_request
    # Validate both complete rows before either append, so a compact event can
    # never fail after its media receipt solely because of a known size limit.
    for row in (media,event):
        validate_call('studio','sheets_append_values',{'values':[row]})
    for rng, row in ((MEDIA_RANGE, media), (EVENTS_RANGE, event)):
        saved = read_rows(rng)
        previous = [r for r in saved if r and r[0] == eid]
        if len(previous) > 1: raise ValueError('duplicate media/event receipt')
        if previous:
            stable = range(len(row)) if rng == MEDIA_RANGE else (0,1,2,3,4,5,7,8,13,17)
            if any(len(previous[0]) <= i or previous[0][i] != row[i] for i in stable): raise ValueError('conflicting media/event receipt')
        if not previous:
            if not owns(): raise ValueError('claim lost')
            args={'spreadsheetId': item['spreadsheetId'], 'range': rng,
                'valueInputOption': 'RAW', 'insertDataOption': 'INSERT_ROWS', 'majorDimension': 'ROWS', 'values': [row]}
            guard_request('sheets_append_values',args)
            call('sheets_append_values',args)
            saved = read_rows(rng)
            if [r for r in saved if r and r[0] == eid] != [row]: raise ValueError('receipt not verified')
    if not owns(): raise ValueError('claim lost before state')
    advance(media_ref=eid, last_event_id=eid, state='checked', receipt=receipt)
    return receipt
