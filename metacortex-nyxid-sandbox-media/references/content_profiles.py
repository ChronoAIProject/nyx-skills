"""Content-team v0.78 write receipts; no fictional complete-profile read tool.

Successful native writes acknowledge submitted Role/Persona. Missing echoes
are explicitly not represented as independent full-profile reads. Checkpoints
are stored in the owner's existing setup record, never employee business Docs.
"""
import copy

POLICY='content-profile-write-receipt-v078'
PLATFORM='898fdf24'
TOOLS=('nyxid__spawn_subagent','nyxid__update_subagent')


def rendered_profile(profile):
    result={}
    for key,limit in (('description',2048),('persona',2000)):
        value=profile.get(key)
        if not isinstance(value,str) or not value.strip() or len(value.strip())>limit or '{{' in value:
            raise ValueError('complete bounded rendered Role/Persona required')
        # assistant_team_service::style_value trims and dequotes triple quotes.
        result[key]=value.strip().replace('"""','"') if key=='persona' else value.strip()
    return result


def profile_write_receipt(tool,args,receipt,*,agent_id=None):
    """Check real native success shape and every field it actually echoes.

    spawn omits both fields; update omits description. The full submitted pair
    plus successful receipt is the approved v0.78 proof, not a roster readback.
    """
    if tool not in TOOLS:raise ValueError('native profile write required')
    expected=rendered_profile(args)
    if not isinstance(receipt,dict) or any(receipt.get(k) for k in
            ('error','isError','truncated','result_unavailable','pending','outcome_unknown')):
        raise ValueError('complete successful profile write receipt required')
    if tool==TOOLS[0]:
        row=receipt.get('subagent',{})
        if (not isinstance(row,dict) or row.get('name')!=args.get('name')
                or row.get('services')!=[] or row.get('account_read') is not False
                or receipt.get('task',{}).get('status')!='idle'):
            raise ValueError('real idle creation receipt required')
    else:
        row=receipt
        if not agent_id or args.get('subagent')!=agent_id:
            raise ValueError('exact update target required')
        if row.get('persona')!=expected['persona']:
            raise ValueError('profile write echo mismatch: persona')
    actual_id=row.get('id')
    if not isinstance(actual_id,str) or not actual_id or (agent_id and agent_id!=actual_id):
        raise ValueError('exact profile write employee ID required')
    echoed=[]
    for key,value in expected.items():
        if key in row:
            if row[key]!=value:raise ValueError('profile write echo mismatch: '+key)
            echoed.append(key)
    return dict(policy=POLICY,platform=PLATFORM,agent_id=actual_id,tool=tool,
                submitted={k:args[k] for k in ('description','persona')},
                request_identity={k:args[k] for k in ('name','subagent') if k in args},
                receipt=copy.deepcopy(receipt),echoed_fields=echoed,
                verification='write-acknowledged')


def verify_profile_write(proof,agent_id,expected=None):
    if not isinstance(proof,dict):raise ValueError('profile write checkpoint required')
    args=dict(proof.get('request_identity',{}),**proof.get('submitted',{}))
    checked=profile_write_receipt(proof.get('tool'),args,proof.get('receipt'),agent_id=agent_id)
    if checked!=proof:raise ValueError('profile write checkpoint mismatch')
    if expected is not None and rendered_profile(proof['submitted'])!=rendered_profile(expected):
        raise ValueError('profile write target changed')
    return True


def update_profile(call,agent_id,profile):
    """Upgrade writes both fields once; validates response before checkpointing."""
    rendered_profile(profile)
    args=dict(subagent=agent_id,**{k:profile[k] for k in ('description','persona')})
    receipt=call('nyxid__update_subagent',args)
    return profile_write_receipt('nyxid__update_subagent',args,receipt,agent_id=agent_id)


def verify_profile_writes(members,proofs):
    ids={m['subagent'] for m in members}
    if not isinstance(proofs,dict) or set(proofs)!=ids:
        raise ValueError('complete team profile write checkpoints required')
    for agent in ids:verify_profile_write(proofs[agent],agent)
    return True
