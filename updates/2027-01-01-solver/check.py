"""Run from the complete checkout. No network or wallet access."""
from datetime import datetime
from pathlib import Path
import json
import unittest

HERE=Path(__file__).resolve().parent
SOLVER='0xf70da97812cb96acdf810712aa562db8dfa3dbef'
BENEFICIARY='0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436'
DEPOSITORY='0x4cd00e387622c35bddb9b4c962c136462338bc31'
CREDIT_SENDER='0x2bb4ec3f433f72ce984eba2b4832209bae151363'

def load():
    return [json.loads((HERE/file).read_bytes()) for file in
            ('funds.json','registry.json','../2027-01-01-two-routes/observations.json')]

def require(test):
    if not test:
        raise ValueError('Evidence mismatch')

def verify(funds,registry,links):
    require(len(funds)==2 and {f['chain'] for f in funds}=={8453,42161})
    require(registry['docs']['evm_solver']==SOLVER and len(registry['samples'])==2)
    for s in registry['samples']:
        require(all(s['chains'][k]['solver']==SOLVER for k in ('1','8453','42161')))
    require(len(links['deposits'])==len(links['payments'])==2)
    notice=datetime.fromisoformat(registry['status']['display_at'].replace('Z','+00:00'))
    require(registry['status']['incident_id']=='01MB841C0G61KF82DE936YAMB6')
    require(registry['status']['display_at']=='2027-01-01T08:02:59Z')
    used=set()
    totals=[0,0]
    for flow in funds:
        chain=str(flow['chain'])
        first,before,after=flow['states']
        a,b,out=flow['transfers']
        require(first['units']==after['units']==0)
        require(first['block']<a['block']<b['block']<=before['block']==after['block']-1)
        require(after['block']==out['block'] and out['block_hash']==after['hash'])
        require(all(x['chain']==flow['chain'] and x['success']==1 for x in (a,b,out)))
        require(all(x['sender']==CREDIT_SENDER and x['recipient']==DEPOSITORY and
                    x['token_from']==DEPOSITORY and x['token_to']==BENEFICIARY for x in (a,b)))
        require(a['units']+b['units']==before['units']==out['units'])
        require(out['token_from']==BENEFICIARY and out['sender']==SOLVER)
        d,=[x for x in links['deposits'] if x['tx']==out['tx'] and x['chain']==flow['chain']]
        require(d['sender']==SOLVER and d['success']==1 and d['block_hash']==after['hash'])
        require(all(out[k]==d[k] for k in ('utc','position','block')))
        require(after['utc']==out['utc'])
        logs=sorted(d['logs'],key=lambda x:x['index'])
        require(logs[0]['index']==out['index'] and logs[-1]['contract']==DEPOSITORY)
        for snapshot in registry['samples']:
            info=snapshot['chains'][chain]
            require(info['depository']==DEPOSITORY)
            route=[BENEFICIARY,info['v3']['approvalProxy'],info['v3']['erc20Router'],DEPOSITORY]
            require(d['recipient']==out['recipient']==out['token_to']==route[1])
            require(len(logs)==4)
            for n,l in enumerate(logs[:3]):
                require(l['topics'][0]=='0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef')
                require(l['contract']==flow['token'] and int(l['data'],16)==out['units'])
                require(['0x'+v[-40:] for v in l['topics'][1:]]==route[n:n+2])
        require(logs[-1]['topics']==['0x49fed1d0b752ce30eee63c7a81133f3363b532fec5d4d7dd1ccfd005de4555e1'])
        encoded=logs[-1]['data'][2:]
        require(len(encoded)==256 and encoded[:64]==BENEFICIARY[2:].zfill(64))
        require(encoded[64:128]==flow['token'][2:].zfill(64) and int(encoded[128:192],16)==out['units'])
        ref='0x'+logs[-1]['data'][-64:]
        pay,=[p for p in links['payments'] if p['reference']==ref]
        require(pay['sender']==SOLVER and pay['recipient']==BENEFICIARY and pay['success']==1)
        require(pay['chain']==1 and pay['tx'] not in used)
        used.add(pay['tx'])
        delta=notice-datetime.fromisoformat(pay['utc'].replace('Z','+00:00'))
        require(delta.total_seconds()=={'8453':1560,'42161':1524}[chain])
        totals[0]+=out['units']
        totals[1]+=pay['wei']
    require(totals==[157476476726,98380471551965046425])
    return totals

class Controls(unittest.TestCase):
    def test_original(self):
        verify(*load())

    def test_perturbed(self):
        for field in ('units','token_from','sender','opening','registry','timing','payment','router'):
            with self.subTest(field=field):
                f,r,l=load()
                if field=='opening': f[0]['states'][0]['units']=1
                elif field=='registry': r['samples'][0]['chains']['1']['solver']=CREDIT_SENDER
                elif field=='router': r['samples'][0]['chains']['8453']['v3']['erc20Router']=SOLVER
                elif field=='timing': r['status']['display_at']=r['status']['created_at']
                elif field=='payment': l['payments'][0]['sender']=BENEFICIARY
                elif field=='units': f[1]['transfers'][1][field]+=1
                else: f[0]['transfers'][0][field]=SOLVER
                with self.assertRaises(ValueError):
                    verify(f,r,l)

if __name__=='__main__':
    print('USDC base units and ETH wei',verify(*load()))
    unittest.main()
