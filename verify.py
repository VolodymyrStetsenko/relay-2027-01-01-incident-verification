"""Offline checks of the public evidence extracts. Requires Python 3.10 or newer."""
from pathlib import Path
from decimal import Decimal
import json

if not __debug__:
    raise SystemExit("Run without -O")

def read(file):
    return json.loads(Path(__file__).with_name(file + ".json").read_bytes())

def audit(rows, state):
    eth, second, base, alt = state.values()
    assert eth == second and base == alt
    assert int(eth["block"]["number"],16) == 26757906
    assert int(base["block"]["number"],16) == 78108685
    a,b,c,d = eth["accounts"]
    assert len(rows) == len({x["tx"] for x in rows}) == 16
    for x in rows:
        assert x["recipient"] in (c,d) and x["status"] == "0x1" and not x["path"]
        assert Decimal(x["ETH"]) * 10**18 == int(x["wei"])
    primary = [x for x in rows if x["sender"] in (a,b)]
    assert len(primary) == 6
    for src, dst, n in [(a,c,4),(b,d,2)]:
        assert sum(x["sender"] == src and x["recipient"] == dst for x in primary) == n
        account = eth["accounts"][dst]
        assert account["Code"] == "0x" and int(account["TransactionCount"],16) == 0
        assert sum(int(x["wei"]) for x in rows if x["recipient"] == dst) == int(account["Balance"],16)
    similar = [x for x in rows if x["sender"] not in (a,b) and int(x["wei"]) and
               any(x["sender"][:6] == s[:6] and x["sender"][-4:] == s[-4:] for s in (a,b))]
    assert len(similar) == len({x["sender"] for x in similar}) == 4
    assert sum(int(x["wei"]) for x in primary) == 6662389128690309825315
    assert sum(int(x["wei"]) for x in rows) == 6662389138920233540810
    print("Six transfers and ten other calls reconciled. Four distinct lookalikes.")

if __name__ == "__main__":
    audit(read("distribution"), read("checkpoints"))
