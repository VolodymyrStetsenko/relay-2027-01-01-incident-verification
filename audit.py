"""Replay selected January 1 observations offline with integer arithmetic."""
import csv
from collections import Counter
from datetime import datetime
from verify import audit, read, Path

def records(name):
    with Path(__file__).with_name(name+'.csv').open() as f:
        return list(csv.DictReader(f))

def check():
    state=read('checkpoints')
    audit(read('distribution'),state)
    main,extra,trans,other,frames,history,activity=map(records,
        ('batches','additional','token-events','additional-events','call-tree','history','activity'))
    reg=read('registry')
    a,b,*_=next(iter(state.values()))['accounts']
    txs=main+extra
    assert len(txs)==len(set(x['tx'] for x in txs))==18
    assert Counter(x['chain'] for x in txs)=={k:3 for k in reg}
    assert {x['sender'] for x in txs}=={'0x2bb4ec3f433f72ce984eba2b4832209bae151363'}
    assert len(trans)==123 and len(other)==37 and len(frames)==204
    assert len({(x['tx'],x['log_index']) for x in trans+other})==160
    for r in txs:
        h=r['tx']
        assert r['success']=='1' and reg[r['chain']]['depository']==r['recipient']
        events=[x for x in trans+other if x['tx']==h]
        assert len(events)==int(r['token_events'])
        assert all(x['chain']==r['chain'] and x['sender']==r['recipient'] and
                   x['recipient']==b and int(x['raw'])>0 for x in events)
        if r in main:
            tree={x['path']:x for x in frames if x['tx']==h}
            assert len(tree)==int(r['frames']) and tree['root']['sender']==r['sender']
            for path,x in tree.items():
                assert not x['error'] and all(path+'/'+str(j) in tree for j in range(int(x['children'])))
            native,=[x for x in tree.values() if int(x['wei'])]
            assert native['sender']==r['recipient'] and native['recipient']==r['native_recipient']==b
            assert native['wei']==r['native_wei']
    for start,n,delta in [('06:42',54,16),('07:20',54,15),('07:58',52,15)]:
        wave=[r for r in txs if r['utc'][11:16]==start]
        assert {x['chain'] for x in wave}==set(reg)
        assert sum(int(r['token_events']) for r in wave)==n
        dates=[datetime.fromisoformat(x['utc'].replace('Z','+00:00')) for x in wave]
        assert (max(dates)-min(dates)).total_seconds()==delta
    assert sum(int(x['raw']) for x in trans if x['symbol']=='USDC' and x['decimals']=='6')==728580900388
    for minute,total in [('06:41',0),('08:5',5701118379604444272661),('09:0',6053575258780663846428)]:
        rows=[x for x in history if x['utc'][11:].startswith(minute)]
        assert len(rows)==4 and sum(int(x['wei']) for x in rows)==total
    assert len(activity)==66 and sum(int(x['success']) for x in activity)==60
    for data in state.values():
        for s in [a,b]:
            nonces=sorted(int(x['nonce']) for x in activity if x['sender']==s and
                          x['chain']==('1' if data['chain']=='Ethereum' else '8453'))
            assert nonces==list(range(int(data['accounts'][s]['TransactionCount'],16)))
    print('18 transactions, 160 transfer logs, 204 trace frames across six transactions, 66 sender records.')

if __name__=='__main__':
    check()
