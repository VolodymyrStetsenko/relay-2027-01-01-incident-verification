"""Read-only online cross-check of a reverted payment. Python 3.10+. No wallet."""
import json
import subprocess
from verify import read

def rpc(host, method, params):
    body=json.dumps(dict(jsonrpc="2.0",id=1,method=method,params=params)).encode()
    result=subprocess.run(["curl","-qfsS","--max-time","30","--retry","2",
                           "--proto","=https","-H","Content-Type: application/json",
                           "--data-binary","@-",host],input=body,check=True,stdout=subprocess.PIPE)
    return json.loads(result.stdout)["result"]

def main():
    data=read("reverted")
    url="https://eth.drpc.org"
    h=data["tx"]
    receipt=rpc(url,"eth_getTransactionReceipt",[h])
    assert receipt["status"]=="0x1" and receipt["blockHash"]==data["block_hash"]
    frames=rpc(url,"trace_transaction",[h])
    assert len(frames)==len(data["trace"])
    saved={tuple(x["path"]):x for x in data["trace"]}
    for x in frames:
        a=x["action"]
        y=saved[tuple(x["traceAddress"])]
        assert x["blockHash"]==data["block_hash"] and x["transactionHash"]==h
        assert a["from"]==y["sender"] and a.get("to")==y["recipient"]
        assert int(a.get("value","0x0"),16)==y["wei"] and x.get("error")==y["error"]
    for sample in data["balances"]:
        number=hex(sample["block"])
        assert rpc(url,"eth_getBlockByNumber",[number,False])["hash"]==sample["hash"]
        assert int(rpc(url,"eth_getBalance",[sample["account"],number]),16)==sample["wei"]
    print("Live archive matched",len(frames),"frames and two block-end balances.")

if __name__=="__main__":
    main()
