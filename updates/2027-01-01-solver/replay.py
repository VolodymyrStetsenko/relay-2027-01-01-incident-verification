"""Read-only historical RPC checks. Python 3.10+ and curl. No secrets."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import sys
import check

sys.path.insert(0, str(Path(__file__).resolve().parent.parent/'2027-01-01-two-routes'))
import recheck
import verify

def compare(flow):
    host=flow['log_provider']
    chain=flow['chain']
    token=verify.USDC[chain]
    check.require(token==flow['token'] and host in recheck.HOSTS[chain])
    account='0x'+verify.word(check.BENEFICIARY)
    start,_,end=flow['states']
    for s in flow['states']:
        block=hex(s['block'])
        header=recheck.rpc(host,'eth_getBlockByNumber',[block,False])
        stamp=datetime.fromtimestamp(int(header['timestamp'],16),timezone.utc)
        check.require(header['hash']==s['hash'] and stamp.strftime('%Y-%m-%dT%H:%M:%SZ')==s['utc'])
        for url in flow['balance_providers']:
            check.require(url in recheck.HOSTS[chain]+['https://arbitrum-one.public.blastapi.io'])
            value=recheck.rpc(url,'eth_call',[dict(to=token,data='0x70a08231'+account[2:]),block])
            check.require(int(value,16)==s['units'])
    for topics,rows in (([verify.TRANSFER,None,account],flow['transfers'][:2]),
                        ([verify.TRANSFER,account],flow['transfers'][2:])):
        query=dict(fromBlock=hex(start['block']+1),toBlock=hex(end['block']),address=token,topics=topics)
        logs=recheck.rpc(host,'eth_getLogs',[query])
        check.require(len(logs)==len(rows))
        for event,row in zip(sorted(logs,key=lambda item:int(item['blockNumber'],16)),rows):
            check.require(event.get('removed',False) is False)
            check.require(event['transactionHash']==row['tx'] and event['blockHash']==row['block_hash'])
            check.require(int(event['logIndex'],16)==row['index'] and event['address']==token)
            check.require(event['topics']==[verify.TRANSFER,'0x'+verify.word(row['token_from']),
                                           '0x'+verify.word(row['token_to'])])
            check.require(int(event['data'],16)==row['units'])
            selected=dict(row,logs=[dict(contract=token,index=row['index'],
                                         topics=event['topics'],data=event['data'])])
            for url in recheck.HOSTS[chain]:
                recheck.validate((selected,url))
    return chain

if __name__=='__main__':
    funds,registry,links=check.load()
    check.verify(funds,registry,links)
    verify.verify(links)
    with ThreadPoolExecutor(2) as pool:
        for chain in pool.map(compare,funds):
            print('Transfer history, balances and receipts matched on chain',chain,flush=True)
        jobs=[(r,h) for r in links['payments']+links['deposits'] for h in recheck.HOSTS[r['chain']]]
        for tx,host in pool.map(recheck.validate,jobs):
            print(tx,host)
    print('All eight unique transactions matched. The two deposits are checked in both steps.')
