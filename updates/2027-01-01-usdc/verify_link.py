"""Python 3.10+. Offline by default. --live reads only the three public records."""
import csv
import json
from datetime import datetime
from pathlib import Path
import subprocess
import sys

if not __debug__:
    raise SystemExit("Assertions required")
root = Path(__file__).resolve().parent
def rows(file):
    with (root / file).open() as f:
        return list(csv.DictReader(f))

base, payment, control = json.loads((root / "pair.json").read_text())
state = json.loads((root / "state.json").read_text())
deposit = base["deposit"]
user = deposit["account"]
vault = deposit["contract"]
assert user == "0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436"
assert vault == "0x4cd00e387622c35bddb9b4c962c136462338bc31"
assert deposit["units"] == 96396399777
assert [x["log_index"] for x in base["transfers"]] == [76,77,80]
prev = user
for leg in base["transfers"]:
    assert leg["sender"] == prev and leg["units"] == deposit["units"]
    prev = leg["recipient"]
assert prev == vault
assert list(base["account_balances"].values()) == [[96396399777,0]]*2
assert all(x["success"] == 1 and all(not t["error"] for t in x["trace"]) for x in (base,payment,control))
assert [len(x["trace"]) for x in (base,payment,control)] == [17,1,1]
assert payment["sender"] == base["sender"] == control["sender"]
assert payment["recipient"] == control["recipient"] == user
assert payment["reference"] == deposit["id"] != control["reference"]
assert payment["wei"] == 60216965684734481575 and control["wei"] == 38163505867230564850
def seconds(x):
    return datetime.fromisoformat(x["utc"].replace("Z","+00:00")).timestamp()
assert seconds(payment)-seconds(base) == 9 and seconds(control)-seconds(base) == 45
events = rows("events.csv")
assert len(events) == len({(x["chain"],x["tx"],x["log_index"]) for x in events}) == 16
for chain,expected in [(1,(613119924111,30440826432,643560750543)),(8453,(115460976277,0,115460976277))]:
    one,two = [x for x in state if x["network"]==chain]
    for k in ("opening_block","closing_block","closing_hash","native","opening_raw","closing_raw"):
        assert one[k]==two[k]
    assert one["opening_raw"] == one["closing_raw"] == 0
    amount = direct = other = debit = 0
    selection = [x for x in events if int(x["chain"])==chain]
    for event in sorted(selection,key=lambda x:(int(x["block"]),int(x["log_index"]))):
        value = int(event["units"])
        assert event["success"]=="1" and event["sender"]!=user
        if event["token_from"]==user:
            debit+=value
            amount-=value
        else:
            assert event["token_to"]==user
            amount+=value
            if event["token_from"]==vault:
                direct+=value
            else:
                other+=value
        assert amount==int(event["running_units"]) and amount>=0
    assert amount==0 and (direct,other,debit)==expected
    pairs=[x for x in rows("paired-values.csv") if int(x["chain"])==chain]
    assert sorted((x["tx"],x["usdc_units"]) for x in pairs)==sorted((x["tx"],x["units"]) for x in selection if x["token_from"]==user)
    assert sum(int(x["native_wei"]) for x in pairs)=={1:402570628786658472016,8453:11911602507075745792}[chain]
    print(chain, "USDC base units, direct / other / debit", direct,other,debit)
print("One reference match. Adjacent payment excluded.")

def rpc(host,method,args):
    body=json.dumps(dict(jsonrpc="2.0",id=1,method=method,params=args)).encode()
    response=subprocess.run(["curl","-qfsS","--proto","=https","--max-time","30","--retry","2",
                             "-H","Content-Type: application/json","--data-binary","@-",host],
                            input=body,stdout=subprocess.PIPE,check=True)
    return json.loads(response.stdout)["result"]

def live(item):
    h=item["tx"]
    for host in item["providers"]:
        t=rpc(host,"eth_getTransactionByHash",[h])
        r=rpc(host,"eth_getTransactionReceipt",[h])
        b=rpc(host,"eth_getBlockByNumber",[hex(item["block"]),False])
        assert b["hash"]==item["block_hash"]==r["blockHash"]==t["blockHash"]
        assert b["transactions"][item["position"]]==t["hash"]==r["transactionHash"]==h
        assert int(b["timestamp"],16)==seconds(item)
        assert t["from"]==item["sender"] and t["to"]==item["recipient"]
        assert int(t["value"],16)==item["wei"] and r["status"]=="0x1"
        if item is base:
            logs={int(l["logIndex"],16):l for l in r["logs"]}
            e=logs[deposit["log_index"]]
            assert e["address"]==vault and e["topics"]==[deposit["topic"]]
            words=[user,deposit["token"],hex(deposit["units"]),deposit["id"]]
            assert e["data"]=="0x"+"".join(x[2:].zfill(64) for x in words)
            for leg in base["transfers"]:
                l=logs[leg["log_index"]]
                assert l["address"]==deposit["token"] and int(l["data"],16)==leg["units"]
                assert l["topics"]==["0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef"]+["0x"+leg[k][2:].zfill(64) for k in ("sender","recipient")]
        else:
            assert t["input"]==item["reference"]
    print("Confirmed on two endpoints",h)

if sys.argv[1:]==["--live"]:
    for record in (base,payment,control):
        live(record)
