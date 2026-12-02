"""Offline v0.78 approval plan; no credentials, network or mutations."""
import argparse
import copy
import json
from pathlib import Path
import re


def plan_policy(before, global_mode, sheet_ids):
    """Add only fixed-sheet POST append / PUT values exceptions.

    Existing rule order is retained. Materialize legacy fallback semantics before
    adding rules because v0.78 defaults unmatched requests to auto_allow once a
    nonempty rule list exists.
    """
    if global_mode not in ('writes_only', 'all', 'off'):
        raise ValueError('unknown global approval mode')
    sheet_ids=list(dict.fromkeys(sheet_ids))
    if not sheet_ids or any(not re.fullmatch(r'[A-Za-z0-9_-]{1,128}',v) for v in sheet_ids):
        raise ValueError('use verified literal sheet IDs')
    current=copy.deepcopy(before)
    old_rules=current.get('rules',[]) if current else []
    if any(r.get('mandatory_review') for r in old_rules):
        raise ValueError('mandatory organization review requires its administrator')
    if current is None:
        fallback='auto_allow' if global_mode=='off' else 'require_approval'
        old_rules=([{'methods':[],'resource_pattern':'*','verbs':['read'],
                     'effect':'auto_allow','mode':'per_request'}]
                   if global_mode=='writes_only' else [])
        mode='per_request'
        required=global_mode!='off'
    else:
        mode=current['approval_mode']
        required=current['approval_required']
        fallback=current.get('default_effect')
        if fallback is None:
            fallback=('auto_allow' if old_rules or not required else 'require_approval')
    new_rules=[]
    for sheet in sheet_ids:
        for method,suffix in [('POST','*:append'),('PUT','*')]:
            rule={'methods':[method], 'resource_pattern':f'/v4/spreadsheets/{sheet}/values/{suffix}',
                  'verbs':[], 'effect':'auto_allow','mode':mode}
            new_rules.append(rule)
    # First match wins: move exact duplicates ahead of any broader older rule.
    # Keep every other old rule and its relative order; repeated planning is stable.
    rules=new_rules+[rule for rule in old_rules if rule not in new_rules]
    if len(rules)>50:raise ValueError('v0.78 permits at most 50 approval rules')
    if any(len(r['resource_pattern'])>256 for r in rules):raise ValueError('resource pattern exceeds 256 characters')
    return {'approval_required':required,'approval_mode':mode,'rules':rules,'default_effect':fallback}


def cli_rule_arguments(body):
    """Return argv elements, not shell code; preserve all supported old rule fields."""
    args=['--require-approval',str(body['approval_required']).lower(),
          '--approval-mode',body['approval_mode'],'--default-effect',body['default_effect']]
    for r in body['rules']:
        if r.get('mandatory_review'):raise ValueError('cannot encode mandatory review in this CLI')
        values=[r.get('resource_pattern','*'), *r.get('methods',[]), *r.get('verbs',[]), r.get('mode','per_request')]
        if any(';' in v or '\n' in v for v in values):raise ValueError('use structured REST body for this existing rule')
        args += ['--rule',';'.join(['effect='+r.get('effect','require_approval'),
                                  'methods='+','.join(r.get('methods',[])),
                                  'path='+r.get('resource_pattern','*'),
                                  'verbs='+','.join(r.get('verbs',[])),
                                  'mode='+r.get('mode','per_request')])]
    return args


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--before',type=Path,help='one full config JSON; omit only if verified absent')
    p.add_argument('--global-mode',required=True,choices=['writes_only','all','off'])
    p.add_argument('--sheet-id',action='append',required=True)
    a=p.parse_args();before=json.loads(a.before.read_text()) if a.before else None
    body=plan_policy(before,a.global_mode,a.sheet_id)
    print(json.dumps({'restBody':body,'cliArguments':cli_rule_arguments(body),'executesWrites':False},ensure_ascii=False,indent=2))
