"""Read-only receipt matching. Python 3.10+ with no third-party modules."""
import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
USDC = {8453: '0x833589fcd6edb6e08f4c7c32d4f71b54bda02913',
        42161: '0xaf88d065e77c8cc2239327c5edb3a432268e5831'}
VAULT = '0x4cd00e387622c35bddb9b4c962c136462338bc31'
ACCOUNT = '0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436'
TRANSFER = '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef'
DEPOSIT = '0x49fed1d0b752ce30eee63c7a81133f3363b532fec5d4d7dd1ccfd005de4555e1'

def require(ok, reason):
    if not ok:
        raise ValueError(reason)

def read():
    return json.loads((ROOT / 'observations.json').read_text())

def word(address):
    return address[2:].rjust(64, '0')

def decode(d):
    a, b, c, e = sorted(d['logs'], key=lambda x: x['index'])
    require(len({x['index'] for x in d['logs']}) == 4, 'index')
    require(e['contract'] == VAULT and e['topics'] == [DEPOSIT], 'event')
    raw = e['data'][2:]
    require(len(raw) == 256 and raw[:128] == word(ACCOUNT)+word(USDC[d['chain']]), 'deposit fields')
    value, ref = int(raw[128:192], 16), '0x'+raw[192:]
    require(value > 0 and int(ref,16) != 0, 'zero value or ID')
    src = '0x'+word(ACCOUNT)
    for leg in (a,b,c):
        require(leg['contract'] == USDC[d['chain']] and len(leg['topics']) == 3, 'token')
        require(leg['topics'][:2] == [TRANSFER,src] and int(leg['data'],16) == value, 'route')
        src = leg['topics'][2]
    require(src == '0x'+word(VAULT), 'endpoint')
    return ref,value

def match(raw):
    ds,ps=raw['deposits'],raw['payments']
    require(len(ds)==len(ps)==2 and {x['chain'] for x in ds}==set(USDC), 'scope')
    require(len({x['tx'] for x in ds+ps})==4 and all(x['success']==1 for x in ds+ps), 'receipt')
    results={}
    for d in ds:
        ref,value=decode(d)
        candidates=[p for p in ps if p['reference']==ref and p['chain']==1 and
                    p['recipient']==ACCOUNT and p['sender']==d['sender'] and p['wei']>0]
        require(len(candidates)==1, 'missing or ambiguous match')
        p=candidates[0]
        delta=int((datetime.fromisoformat(p['utc'][:-1])-datetime.fromisoformat(d['utc'][:-1])).total_seconds())
        results[d['chain']]=(value,p['wei'],delta,p['tx'])
    require(len({x[3] for x in results.values()})==2, 'duplicate payment')
    return results

def verify(raw):
    m=match(raw)
    require(m[8453][:3]==(96396399777,60216965684734481575,9), 'Base pair')
    require(m[42161][:3]==(61080076949,38163505867230564850,11), 'Arbitrum pair')
    early,second,late=sorted(raw['arbitrum_receipts'],key=lambda x:x['block'])
    amounts=[]
    for row in (early,second,late):
        l,=row['logs']
        require(row['chain']==42161 and row['success']==1 and l['contract']==USDC[42161], 'source')
        require(l['topics']==[TRANSFER,'0x'+word(VAULT),'0x'+word(ACCOUNT)], 'source route')
        amounts.append(int(l['data'],16))
    states={s['block']:s['units'] for s in raw['arbitrum_states']}
    require(states[538576430]==0 and states[538590430]==sum(amounts[:2])==m[42161][0], 'before')
    require(states[538590431]==0 and states[538596431]==amounts[2]==6341058578, 'after')
    require(sum(r[0] for r in m.values())==157476476726 and
            sum(r[1] for r in m.values())==98380471551965046425, 'totals')
    return m

if __name__=='__main__':
    print(verify(read()))
