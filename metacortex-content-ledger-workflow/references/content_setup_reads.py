"""Offline fresh-setup read cache; native tools remain the only API adapters.

No writes, no installed runtime counter and no fake profile endpoint. Persist
decoded pins/profile evidence, not this cache or expiring result refs.
"""
import copy
from operations_result_parts import ResultParts

class SetupReads:
    def __init__(self,call):
        self.call=ResultParts(call);self.previews={};self.sources={}
    def preview(self,skill,version):
        key=(skill,version)
        if key not in self.previews:
            value=self.call('nyxid__preview_agent_skill',dict(skill=skill,version=version))
            ref=value.get('reference',{})
            if ref.get('skill_id')!=skill or ref.get('version')!=version or not ref.get('sha256'):
                raise ValueError('complete exact preview reference required')
            self.previews[key]=value
        return copy.deepcopy(self.previews[key])
    def source(self,args):
        # offset + fingerprint belong to the identity; never skip continuation.
        key=tuple(sorted(args.items()))
        if key not in self.sources:self.sources[key]=self.call('nyxid__skill_read',args)
        return copy.deepcopy(self.sources[key])


def skill_proof(value,agent,skill):
    """Normalize the real SkillsResponse, never a submitted selection.

    A normalized fixture is also accepted by the offline authoring adapters.
    Native fields are agent_id/revision/skills, not a fabricated complete/pin.
    """
    if value.get('agent_id') is not None:
        if value.get('agent_id')!=agent or any(value.get(k) for k in ('truncated','isError','error')):
            raise ValueError('incomplete exact skill readback')
        matches=[r for r in value.get('skills',[]) if r.get('skill_id')==skill]
        if len(matches)!=1:raise ValueError('exact installed root required')
        ref=matches[0]
        if not ref.get('version') or len(ref.get('sha256',''))!=64:raise ValueError('exact installed pin required')
        return dict(complete=True,pin=skill+'@'+ref['version']+':'+ref['sha256'],revision=value['revision'])
    if value.get('complete') is not True:raise ValueError('complete skill readback required')
    return value


def build_members(call,checkpoint,plans,persist):
    """Offline creation-only replay using native tools and verified templates.

    Profile proof uses native write receipts, not the truncated team roster.
    Persist real spawn receipts immediately so retry does not create duplicates.
    Uncertain spawn without a receipt requires reconciliation before retry.
    """
    from content_profiles import profile_write_receipt,verify_profile_write,update_profile
    reader=SetupReads(call);members=[];pins={};profiles={}
    for plan in plans:
        role=plan['role'];entry=checkpoint.setdefault(role,{})
        expected=plan['profile']
        if (not expected.get('description') or len(expected['description'])>2048
                or not expected.get('persona') or len(expected['persona'])>2000):
            raise ValueError('complete bounded rendered Role/Persona required')
        if 'id' not in entry:
            if entry.get('spawn_pending'):raise ValueError('reconcile uncertain spawn before retry')
            entry['spawn_pending']=True;persist(checkpoint)
            args=dict(name=plan['name'],services=[],account_read=False,**expected)
            receipt=reader.call('nyxid__spawn_subagent',args)
            agent=receipt.get('subagent',{}).get('id')
            if not agent:raise ValueError('real idle spawn receipt required')
            entry.update(id=agent,spawn_pending=False);persist(checkpoint)
            entry['profile_write']=profile_write_receipt('nyxid__spawn_subagent',args,receipt,agent_id=agent)
            persist(checkpoint)
        agent=entry['id'];root=plan['root_skill_id']
        if not entry.get('profile_write'):
            entry['profile_write']=update_profile(reader.call,agent,expected);persist(checkpoint)
        verify_profile_write(entry['profile_write'],agent,expected)
        if not entry.get('pin'):
            ref=reader.preview(root,plan['version'])['reference']
            before=reader.call('nyxid__get_agent_skills',dict(agent=agent))
            if before.get('agent_id')!=agent or 'revision' not in before or 'skills' not in before:
                raise ValueError('complete before skill revision required')
            current=[r for r in before['skills'] if r['skill_id']!=root]
            if not any(r==ref for r in before['skills']):
                reader.call('nyxid__set_agent_skills',dict(agent=agent,selection=dict(expected_revision=before['revision'],skills=current+[ref])))
            after=reader.call('nyxid__get_agent_skills',dict(agent=agent,skill_id=root))
            proof=skill_proof(after,agent,root)
            if proof['pin']!=root+'@'+ref['version']+':'+ref['sha256']:raise ValueError('installed pin mismatch')
            entry['pin']=proof;persist(checkpoint)
        members.append(dict(role=role,subagent=agent,service_id=plan['service_id'],root_skill_id=root))
        pins[agent]=entry['pin'];profiles[agent]=copy.deepcopy(entry['profile_write'])
    return dict(members=members,pins=pins,profile_writes=profiles)
