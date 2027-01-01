# How I reconciled the Ethereum balances

**1 January 2027 · Volodymyr Stetsenko · VS Security Lab**

## A payment that disappeared from the final state

At **07:25:23 UTC** I found an apparent payment of **62.555155962393398474 ETH** to `0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436`. The [Ethereum transaction](https://etherscan.io/tx/0x7066df81f0ff1a3bb0d6b12f75e92669418406dccd6e56a80709eb1c8718f0fe) succeeded. Even the call sending ETH returned without an error. Counting it would overstate incoming ETH by that entire amount.

I checked the [110 frames](reverted.json) for transaction `0x7066df81f0ff1a3bb0d6b12f75e92669418406dccd6e56a80709eb1c8718f0fe` in block 26,755,905 at position 77 (zero-based). Frame `[0,0,1,0,2,6,2]` shows that value coming from `0x399740157391a9f1bf4e9921a8834f9bc8f2678e`. Its parents at paths `[0,0,1]`, `[0,0]` and `[0]` reverted. [EIP-140](https://eips.ethereum.org/EIPS/eip-140) explains the rollback. I assigned **zero** to the credited amount. The preceding and following block-end balances at heights 26,755,904 and 26,755,905 both equal 111.597295049257781190 ETH. An unchanged balance alone would be inconclusive because offsetting transfers can cancel.

## Cash flow, in ETH

I started at the end of Ethereum block 26,755,691, with both balances at zero. My closing block is 26,757,906. I checked each nonzero incoming call and its ancestry. I used receipt status for root calls and charged gas even on failed transactions. I found 104 nonzero incoming call records, of which 103 survived. I counted 27 outgoing transactions including three failures. Each row reconciles in integer wei.

| Address | Credited | Sent successfully | Execution fees | Closing |
|---|---:|---:|---:|---:|
| 0x04dea25b8661f1e88b769cf75bd3d33e776d811d | 5804.285609115086104221 | 5804.283269587693077002 | 0.002339524993027219 | 0.000000002400000000 |
| 0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436 | 858.827471904781470772 | 858.825861987360993913 | 0.001609912820476859 | 0.000000004600000000 |

I include [incoming calls](ethereum-in.csv), [outgoing transactions](activity.csv) and [Ethereum fees](ethereum-fees.csv). These totals include ordinary third-party transfers. I cannot assign all credits to a common source. The arithmetic does not establish an exploit mechanism or quantify victim loss.

## Before the first wave

I used explorer funding links for discovery and checked each transaction against its block and two receipts. The [funding records](funding.csv) show two transfers to the transaction sender `0x2bb4ec3f433f72ce984eba2b4832209bae151363`.

* [05:57:23 Ethereum](https://etherscan.io/tx/0x62f494d92af8446bde7c2bc5f2aa861cc91793e61bc2c475262920fc1989a5bb) — 0.19992944 ETH from `0xdd1127ea9c17e24e1c1ea8f3682ebac39408afaa`.
* [06:24:49 Base](https://basescan.org/tx/0x57de77ffce10311e86ab3d9f53c094a733f70e54603443eb59d89c75477fe86b) — 0.000279622996444092 ETH from `0x370a7e2d300c14d79d4a7ee07aaca46c4b3012cf`.

At 06:41:59 the sending account already had a nonce of 39 on Ethereum and zero on Base. A transaction sender can submit operations for another party. I draw no inference about the identities or intent of either funder or the sender.

## Links between the reported addresses

The earliest native ETH credit I observed for `0x04dea25b8661f1e88b769cf75bd3d33e776d811d` in my Ethereum window was [311.005254354940213257 ETH at 07:57:47](https://etherscan.io/tx/0xe3e323fc7c9072fa1b0e405a537993b87046a15f443ec5dead02d315b4e85d74) from `0x2cff890f0378a11913b6129b2e97417a2c302680`. On Base, I found a [direct payment of 0.4 ETH at 08:02:25](https://basescan.org/tx/0xbe4bffcbd09f50454508042de8910688dc36fb556b9804fb6e9e29e6844bd344) from `0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436` to `0x04dea25b8661f1e88b769cf75bd3d33e776d811d`. I have no complete cross-chain settlement mapping between these credits and the six later Ethereum payments.

## How I checked the data

I used Python 3.12.16 with standard library integers and Decimal, public RPC reads and AI assistance for retrieval, analysis, code and writing. I publish selected fields, including every path for the six Ethereum and Base depository transactions and the separate reverted-payment case. I omitted executable inputs and return bytes. This is an evidence extract. A hash manifest binds the saved files to this version and cannot attest to provider independence.

1. I selected the two reported addresses before comparing balances. I took candidate transaction hashes from Etherscan and BaseScan and checked receipts, sender nonces and positions against block headers. I used historical nonce queries to find one missing Base failure at nonce 1. `activity.csv` covers both addresses through the initial snapshots. I counted only transactions from those addresses there.
2. I used [Relay's registry](https://api.relay.link/chains) field `protocol.v2.depository`. I matched the three-topic Transfer event `0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef`, indexed sender and recipient, then read unsigned raw values. I compared all ordered log addresses, topics, data and log indices on two endpoints for each of the six main receipts. I paired the transfer logs with subsequent [Relay events](https://docs.relay.link/references/protocol/contracts/evm-depository) and checked the final native transfer in each trace. I read token symbols and decimals at the snapshot blocks. Symbols alone cannot identify assets.
3. I used `eth_getLogs` on four additional networks in short windows around the observed waves. I checked chain ID, receipt status, indexed fields and block position. The RPC URLs are in [additional.csv](additional.csv). I used block estimates from [DeFiLlama](https://coins.llama.fi/) only to locate windows. Other search attempts on Optimism, Arbitrum, BNB Chain, Polygon and World Chain encountered access, parameter or coverage limits. A narrow HyperEVM query yielded no match. I cannot rule out activity elsewhere. I include matching logs only for these four additional chains.
4. For Ethereum I used `trace_filter` by recipient from block 26,755,692 through 26,757,906. I checked `trace_transaction` on internal payments, including ancestors, and compared with `eth_getTransactionReceipt`, `eth_getBlockByNumber` and `eth_getBalance`. Gas equals gasUsed times effectiveGasPrice in this sample. For the two later recipients my trace interval starts at 26,757,074. I used Ethereum and Base PublicNode, Ethereum and Base dRPC, and mainnet.base.org in different roles. I checked the disputed balance pair through eth.drpc.org and eth-mainnet.public.blastapi.io. Some providers throttled queries or lacked historical data. A wide Base trace request exceeded the endpoint range. I make no equivalent Base cash-flow claim.
5. I used `finalized` heights and re-read the same blocks across two endpoints per chain for the [first](checkpoints.json) and [second](followup.json) account samples. Matching samples alone cannot exclude every intervening movement. For any independent check, compare block hashes before amounts.

## Reproduction

Run in a clean checkout at a fixed commit with Python 3.10 or newer and assertions enabled.

```sh
sha256sum --strict -c SHA256SUMS
python3 -B ledger.py
python3 -B controls.py
python3 -B recheck.py
```

The first three commands work offline. I use six in-memory negative controls covering a dropped record, duplicate, false credit, missing parent error, fee change and changed historical balance. Only the last command uses the network. It requires curl and access to eth.drpc.org for the disputed receipt, full trace and two block states. A provider error leaves that live check incomplete. The other checks recalculate saved observations and cannot independently establish unseen transactions.
