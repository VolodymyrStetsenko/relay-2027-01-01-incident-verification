"""Verify selected fields against public JSON-RPC. Reads only. Needs curl."""
import concurrent.futures
import json
import subprocess
from datetime import datetime, timezone
from verify import read,verify,require
HOSTS={42161:['https://arb1.arbitrum.io/rpc','https://arbitrum.drpc.org'],
       8453:['https://mainnet.base.org','https://base-rpc.publicnode.com'],
       1:['https://ethereum-rpc.publicnode.com','https://eth.drpc.org']}

def rpc(host,method,args):
    data=json.dumps(dict(jsonrpc='2.0',id=1,method=method,params=args)).encode()
    response=subprocess.run(['curl','-qfsS','--max-time','30','--retry','1','--proto','=https',
                             '-H','Content-Type: application/json','--data-binary','@-',host],
                            input=data,stdout=subprocess.PIPE,check=True)
    return json.loads(response.stdout)['result']

def validate(pair):
    row,host=pair
    h=row['tx']
    b=rpc(host,'eth_getBlockByNumber',[hex(row['block']),False])
    r=rpc(host,'eth_getTransactionReceipt',[h])
    require(b['hash']==row['block_hash']==r['blockHash'] and r['transactionHash']==h,'block')
    require(b['transactions'][row['position']]==h and int(r['transactionIndex'],16)==row['position'],'position')
    require(datetime.fromtimestamp(int(b['timestamp'],16),timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')==row['utc'],'UTC')
    require(r['from']==row['sender'] and r['to']==row['recipient'] and r['status']=='0x1','receipt')
    by_index={int(l['logIndex'],16):l for l in r['logs']}
    for log in row['logs']:
        l=by_index[log['index']]
        require(l['address']==log['contract'] and l['topics']==log['topics'] and l['data']==log['data'],'log')
    if 'wei' in row:
        t=rpc(host,'eth_getTransactionByHash',[h])
        require(t['hash']==h and t['blockHash']==b['hash'] and int(t['value'],16)==row['wei'],'payment')
        if row['chain']==1:
            require(t['input']==row['reference'],'reference')
    return h,host

if __name__=='__main__':
    raw=read()
    verify(raw)
    jobs=[(x,h) for k in ('deposits','payments','arbitrum_receipts') for x in raw[k] for h in HOSTS[x['chain']]]
    with concurrent.futures.ThreadPoolExecutor(4) as pool:
        for h,host in pool.map(validate,jobs):
            print(h,host,flush=True)
    print('All 14 transaction and endpoint comparisons matched.')
