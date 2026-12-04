"""Turn-local reader for immutable native tool results. No operation replay.

Create one instance per (turn, credential). Persist decoded evidence separately;
never persist these expiring refs as a cross-turn checkpoint.
"""
from copy import deepcopy
from operations_validator import load_unique


class ResultParts:
    def __init__(self, call):
        self.call=call; self.parts={}; self.results={}

    @staticmethod
    def decode(value):
        if isinstance(value,dict) and 'content' in value and isinstance(value['content'],list):
            if value.get('isError'):raise ValueError('native tool refused; do not treat error as evidence')
            blocks=value['content']
            if len(blocks)!=1 or blocks[0].get('type')!='text':raise ValueError('complete structured result required')
            return load_unique(blocks[0]['text'])
        return value

    def resolve(self, value):
        value=self.decode(value)
        if not isinstance(value,dict) or not value.get('ref'):return value
        ref=value['ref']
        if ref in self.results:return deepcopy(self.results[ref])
        if value.get('part')!=0 or value.get('encoding')!='utf-8' or type(value.get('parts')) is not int or value['parts']<1:
            raise ValueError('invalid first tool result part')
        count=value['parts']; total=value.get('total_bytes'); chunks=[]
        for number in range(count):
            key=(ref,number)
            if number==0:self.parts.setdefault(key,deepcopy(value))
            if key not in self.parts:
                self.parts[key]=self.decode(self.call('nyxid__read_tool_result',{'ref':ref,'part':number}))
            part=self.parts[key]
            if (not isinstance(part,dict) or part.get('ref')!=ref or part.get('part')!=number
                    or part.get('parts')!=count or part.get('total_bytes')!=total
                    or part.get('encoding')!='utf-8' or not isinstance(part.get('content'),str)
                    or part.get('complete')!=(number==count-1)
                    or part.get('next_part')!=(number+1 if number+1<count else None)):
                raise ValueError('tool result part identity/completeness changed')
            chunks.append(part['content'])
        text=''.join(chunks)
        if len(text.encode('utf-8'))!=total:raise ValueError('tool result byte count mismatch')
        self.results[ref]=load_unique(text)
        return deepcopy(self.results[ref])

    def __call__(self, tool, args):
        return self.resolve(self.call(tool,args))
