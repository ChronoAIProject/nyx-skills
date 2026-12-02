# -*- coding: utf-8 -*-
"""Pure reference fold for the nine-column booking request/event ledger.

No network calls. Call only with complete, header-mapped rows and verified
capacities. Physical row order, never timestamps, resolves competing writes.
"""
import json


def fold(rows, capacities):
    records, seen, codes = {}, set(), set()

    def allocation():
        used = {s: 0 for s in capacities}
        accepted, rejected, names = set(), set(), set()
        for code, row in sorted(records.items(), key=lambda x: x[1]['order']):
            session, name = row['session'], row['name']
            if session not in capacities or not isinstance(capacities[session], int) or capacities[session] < 0:
                raise ValueError('Unknown capacity')
            amount = row['size']
            if row['kind'] == 'hold':
                old = records.get(row['from'])
                if not old or old['kind'] != 'active' or old['name'] != name:
                    rejected.add(code)
                    continue
                if old['session'] == session:
                    amount = max(0, amount - old['size'])
            if row['kind'] == 'active' and (name, session) in names:
                rejected.add(code)
                continue
            if used[session] + amount > capacities[session]:
                rejected.add(code)
                continue
            used[session] += amount
            accepted.add(code)
            if row['kind'] == 'active':
                names.add((name, session))
        return used, accepted, rejected

    intents = set()
    for order, raw in enumerate(rows):
        if not raw or not any(raw):
            continue
        cells = list(raw) + [''] * max(0, 9 - len(raw))
        request, _, _, name, session, size, status, code, note = cells[:9]
        if not request or not name or not code:
            raise ValueError('Incomplete ledger row')
        name = name.strip()
        # Legacy notes may be prose; newly appended event notes are JSON.
        try:
            meta = json.loads(note) if note else {}
        except (TypeError, ValueError):
            meta = {}
        if not isinstance(meta, dict):
            raise ValueError('Invalid note object')
        if request in seen:
            continue
        seen.add(request)
        intent = meta.get('intent')
        if intent and (intent, status) in intents:
            continue
        if intent:
            intents.add((intent, status))
        if status in ('有效', '改约预留'):
            if code in codes:
                raise ValueError('Booking code reused')
            codes.add(code)
            try:
                count = int(size)
            except (TypeError, ValueError):
                raise ValueError('Invalid party size')
            if count <= 0:
                raise ValueError('Invalid party size')
            records[code] = dict(name=name, session=session, size=count,
                                 kind='hold' if status == '改约预留' else 'active',
                                 order=order, intent=intent, test=bool(meta.get('test')) or '测试' in str(note),
                                 **{'from': meta.get('from')})
        elif status in ('取消事件', '补偿事件', '已取消'):
            if status == '已取消' and code not in records:
                codes.add(code)  # Legacy cancelled reservation is inactive.
            row = records.get(code)
            if row and row['name'] == name:
                # Never compensate a completed amendment based on an old timeout.
                if status == '补偿事件' and row.get('committed'):
                    continue
                records.pop(code)
        elif status == '改约提交':
            new_code = meta.get('to')
            old, new = records.get(code), records.get(new_code)
            _, accepted, _ = allocation()
            if (old and new and old['kind'] == 'active' and new['kind'] == 'hold'
                    and new['from'] == code and old['name'] == name == new['name']
                    and new_code in accepted and code in accepted
                    and intent == new['intent']):
                records.pop(code)
                new['kind'], new['committed'] = 'active', True
        else:
            raise ValueError('Unknown booking status')
    used, accepted, rejected = allocation()
    active = {code: row for code, row in records.items()
              if code in accepted and row['kind'] == 'active'}
    return {'active': active, 'holds': {c:r for c,r in records.items() if r['kind']=='hold'},
            'rejected': rejected, 'used': used,
            'remaining': {s:capacities[s]-used[s] for s in capacities}}
