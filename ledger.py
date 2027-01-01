"""Recompute the native Ethereum ledger for the two original addresses."""
from audit import records, read, check
from decimal import Decimal

def reconcile(ins,fees,activity,proof):
    state=read('checkpoints')
    first=next(iter(state.values()))
    a,b,*_=first['accounts']
    assert len(ins)==len({(x['tx'],x['path']) for x in ins})==104
    excluded,=[x for x in ins if x['reverted_depths']]
    assert proof['tx']==excluded['tx'] and proof['success']==1 and proof['block']==26755905
    tree={tuple(x['path']):x for x in proof['trace']}
    path=tuple(map(int,excluded['path'].split('/')[1:]))
    assert len(tree)==110 and tree[path]['wei']==int(excluded['attempted_wei'])==62555155962393398474
    assert tree[path]['recipient']==excluded['recipient']==b and not tree[path]['error']
    assert [k for k in range(len(path)+1) if tree[path[:k]]['error']]==[1,2,3]
    assert excluded['reverted_depths']=='1|2|3' and int(excluded['credited_wei'])==0
    before,after=proof['balances']
    assert before['block']+1==after['block']==proof['block']
    assert before['account']==after['account']==b and before['wei']==after['wei']==111597295049257781190
    assert all(int(x['credited_wei'])==(0 if x['reverted_depths'] else int(x['attempted_wei'])) for x in ins)
    assert {x['recipient'] for x in ins}=={a,b}
    assert len(fees)==len(set(x['tx'] for x in fees))==27
    for s in (a,b):
        outgoing=[x for x in activity if x['sender']==s and x['chain']=='1']
        charges=[x for x in fees if x['sender']==s]
        assert {x['tx'] for x in outgoing}=={x['tx'] for x in charges}
        assert all(int(x['fee_wei'])==int(x['gas'])*int(x['effective_gas_price_wei']) for x in charges)
        incoming=sum(int(x['credited_wei']) for x in ins if x['recipient']==s)
        debit=sum(int(x['attempted_wei'])*int(x['success']) for x in outgoing)
        cost=sum(int(x['fee_wei']) for x in charges)
        closing=int(first['accounts'][s]['Balance'],16)
        assert incoming-debit-cost==closing
        print(s,*(format(Decimal(n)/10**18,'f') for n in (incoming,debit,cost,closing)))
    for url,sample in read('followup').items():
        assert sample['accounts']==state[url]['accounts']
        assert int(sample['block']['number'],16)>int(state[url]['block']['number'],16)

def inputs():
    return [records('ethereum-in'),records('ethereum-fees'),records('activity'),read('reverted')]

if __name__=='__main__':
    check()
    reconcile(*inputs())
