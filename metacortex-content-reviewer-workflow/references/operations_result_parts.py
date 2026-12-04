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


class TurnBudget:
    """Count actual source AND unique result-reader calls, never continuations.

    The caller includes already-spent discovery/context calls in spent. Reserved
    fragments are reduced by actual reader calls, not counted twice. Recovery
    is bounded readback/preservation, never blind write retry. The remaining
    40 calls below the deployment's 200 are NOT normal-work capacity.
    """
    def __init__(self, call, *, spent=0, fragments=12, recovery=7, target=160):
        if any(type(n) is not int or n<0 for n in (spent,fragments,recovery,target)) or spent>target:
            raise ValueError('invalid phase call budget')
        self.call=call;self.used=spent;self.fragments=fragments;self.reader_calls=0
        self.recovery=recovery;self.target=target;self.recovering=False

    @property
    def reserved(self):
        return max(0,self.fragments-self.reader_calls)+self.recovery

    def fits(self, remaining_sources):
        return self.used+remaining_sources+self.reserved<=self.target

    def __call__(self, tool, args):
        ceiling=self.target if self.recovering else self.target-self.recovery
        if self.used>=ceiling:raise ValueError('phase budget exhausted; preserve checkpoint and end, no replay')
        self.used+=1
        if tool=='nyxid__read_tool_result':self.reader_calls+=1
        return self.call(tool,args)
