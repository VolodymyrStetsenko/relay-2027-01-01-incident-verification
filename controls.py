"""Falsification checks on temporary, in-memory copies of the published records."""
from ledger import inputs, reconcile

def reject(case):
    ins,fees,txs,proof=inputs()
    if case==0:
        ins.pop()
    elif case==1:
        ins[1]=ins[0]
    elif case==2:
        next(x for x in ins if x["reverted_depths"])["credited_wei"]="62555155962393398474"
    elif case==3:
        next(x for x in proof["trace"] if x["path"]==[0])["error"]=None
    elif case==4:
        fees[0]["fee_wei"]=str(int(fees[0]["fee_wei"])+1)
    elif case==5:
        proof["balances"][1]["wei"]+=1
    try:
        reconcile(ins,fees,txs,proof)
    except AssertionError:
        return
    raise RuntimeError("Mutation accepted",case)

if __name__=="__main__":
    reconcile(*inputs())
    for i in range(6):
        reject(i)
    print("All six altered extracts rejected")
