# Relay incident · 1 January 2027

**[Volodymyr Stetsenko](https://github.com/VolodymyrStetsenko) · [VS Security Lab](https://github.com/VolodymyrStetsenko/VS-Security-Lab)** · On-chain investigation · All times UTC

I traced the USDC behind two Ethereum payments at 07:36:59 and 07:37:35. I also tracked six later ETH transfers from two reported addresses.

[Ethereum transfers](#ethereum-transfers) · [Six-network timeline](#three-waves-across-six-networks) · [Methods and checks](METHODS.md#reproduction) · [Sources and open questions](#public-claims-and-remaining-questions)

## Four transfers out, two deposits back

I traced **157,476.476726 USDC** from Relay’s depository to one address on Base and Arbitrum One. On each chain, two transfers accounted for the entire native USDC balance that went back into the depository. I matched each deposit ID to the full input of an Ethereum payment to the same address. The two payments totalled **98.380471551965046425 ETH**.

Both payments already appear in my [Ethereum ledger](ethereum-in.csv). Adding the deposits to the payments would count each route twice. The public records leave open what authorised the four initial transfers.

**[Read the full analysis](updates/2027-01-01-solver/README.md)** · [Transaction ledger](updates/2027-01-01-solver/README.md#ledger) · [Reproduce the checks](updates/2027-01-01-solver/README.md#how-to-reproduce)

### Supporting records

| Question | Evidence |
| --- | --- |
| How did I match the first payment? | [Base deposit and Ethereum transaction](updates/2027-01-01-usdc/README.md) |
| Why did the second payment have a different ID? | [Base and Arbitrum One routes compared](updates/2027-01-01-two-routes/README.md) |
| What changed between monitoring checkpoints? | [Balances, nonces and gaps in trace coverage](updates/2027-01-01T18-20-51Z-monitoring-gap-check.md) |
| How did Relay revise its restoration notice? | [Two captures of the same status update](updates/2027-01-01T18-49-01Z-status.md) |

## Ethereum transfers

I followed the two addresses reported in connection with the Relay service interruption. On Ethereum I found six successful transfers to two further addresses between 11:21:11 and 11:26:23. Both routes began with exactly 1 ETH. I measure **6,662.389128690309825315 ETH** in those six transfers. A transfer sum alone cannot establish Relay's net loss.

| Ethereum sender | Ethereum recipient | Transfers | ETH transferred |
|---|---|---:|---:|
| 0x04dea25b8661f1e88b769cf75bd3d33e776d811d | 0xe8d5f06f3b48468ce40a28b352c62bf925c311a6 | 4 | 5,803.583266702948831402 |
| 0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436 | 0xe3e665626c8826df31128d9a6db07350435c7e4d | 2 | 858.805861987360993913 |

At Ethereum block **26,757,906** (14:08:23), the recipients held 5,803.583276890718238768 and 858.805862029515302042 ETH respectively. Each had zero sender nonce and empty code. I reconciled the difference of 0.000010229923715495 ETH to eight other payments. Two further calls carried zero ETH. Four distinct small senders matched the first four and last four hexadecimal characters of the corresponding larger sender. Similarity alone establishes neither intent nor common ownership.

![Ethereum payment routes with full addresses](flow.svg)

## A false credit of 62.555155962393398474 ETH

At 07:25:23 UTC a successful Ethereum transaction included an apparent ETH payment that reverted higher up the call tree. I checked all 110 frames and the historical balance on either side of the block. Of 104 nonzero incoming records for the initial pair on Ethereum, I credited 103. Both accounts reconcile to the wei after fees. I document [the transaction, earlier funding, accounting and limits](METHODS.md) and provide a [live read-only check](recheck.py).

**Follow-up** · At finalized Ethereum block 26,757,969 (14:21:11 UTC), I measured the same recipient balances and zero nonces on two endpoints. The initial pair's Base sample is at 78,112,540 (14:14:43). I record the exact [states and hashes](followup.json).

## What I checked

I used the [two reported addresses](https://cointelegraph.com/news/relay-protocol-halts-services-zachxbt-11m-exploit) as leads. The $10.9 million estimate belongs to ZachXBT. [ChainCatcher, citing PeckShieldAlert](https://www.chaincatcher.com/en/article/2316748), already reported both recipient addresses and 6,662.8 ETH. I cannot reproduce that exact amount from the six transfers. I make no claim of priority.

I compared [Ethereum and Base snapshots](checkpoints.json) on two RPC endpoints per network at matching block hashes. For [each incoming call](distribution.json) I matched transaction, receipt and block position with the Ethereum trace results from blocks 26,757,074 through 26,757,906 inclusive. The six primary receipts also passed a second provider check. I include block hashes, full transaction hashes, timestamps, values in wei and account states. Run `python3 -I verify.py` in this directory to check the saved extracts offline. This is a replay of selected public records. RPC operators may share infrastructure.

The [Relay status page](https://status.relay.link/incidents/01MB841C0G61KF82DE936YAMB6) reports a pause across supported chains and says user funds are safe. The [incident metadata](status.json) distinguishes record creation at 07:57:10 from first display at 08:02:59. Neither establishes the exact second that every service stopped. I have no independent reconciliation of user liabilities, confirmed root cause or verified human identity.

I used AI assistance for data retrieval, code, calculations and writing. I take responsibility for separating measurements from third-party claims. The evidence covers public records only.

## Three waves across six networks

![Three transaction waves across six networks](waves.svg)

I matched **18 successful transactions** from `0x2bb4ec3f433f72ce984eba2b4832209bae151363` to the [Relay V2 depository](registry.json) at `0x4cd00e387622c35bddb9b4c962c136462338bc31`. I counted **160 token Transfer events** from the depository to `0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436`. Block timestamps across different chains give approximate ordering.

| Network | Chain ID | First UTC | Second UTC | Third UTC | Matching events by wave |
|---|---:|---|---|---|---|
| Unichain | 130 | 06:42:17 | 07:20:38 | 07:58:08 | 1 / 1 / 1 |
| ZKsync Era | 324 | 06:42:22 | 07:20:42 | 07:58:12 | 1 / 1 / 1 |
| Ethereum | 1 | 06:42:23 | 07:20:47 | 07:58:11 | 23 / 23 / 23 |
| Robinhood Chain | 4663 | 06:42:25 | 07:20:45 | 07:58:15 | 8 / 8 / 8 |
| Base | 8453 | 06:42:27 | 07:20:48 | 07:58:18 | 18 / 18 / 18 |
| Ink | 57073 | 06:42:33 | 07:20:53 | 07:58:23 | 3 / 3 / 1 |

I found 54 matching events in the first wave alone. The Ethereum and Base transactions each included **1.000196 USDC** and **0.000624570631346562 ETH**, alongside other assets. I cannot infer a test purpose. I count 728,580.900388 USDC across all six Ethereum and Base transactions. I keep those amounts separate from downstream ETH to avoid double counting.

I checked [six receipts](batches.csv), [123 token events](token-events.csv) and [every call frame](call-tree.csv) in those transactions on Ethereum and Base. I checked [12 more receipts](additional.csv) and [37 matching events](additional-events.csv) on the four other chains using narrower windows and a single endpoint per chain. I have no complete chain-wide census. I also recorded [66 outbound transactions](activity.csv) from the initial pair on Ethereum and Base, including six failures. I reconcile sender nonces against the first snapshots. I use attempted values only as transaction fields.

My [historical samples](history.csv) put the initial pair at 5,701.118379604444272661 ETH across Ethereum and Base around 08:54, then 6,053.575258780663846428 ETH around 09:05. These are time-specific balances. I cannot assign every unit to the depository or determine which liabilities remained unsettled from those balances.

I used [Relay's chain registry](https://api.relay.link/chains) and [description of depository settlement](https://docs.relay.link/references/protocol/components/depository). Run `python3 -B audit.py` to replay both sections with Python 3.10 or newer.

## Public claims and remaining questions

I credit [ZachXBT's reported alert](https://t.me/investigations/382) for the initial lead via the secondary coverage above. I could not independently verify the exact first publication time or the original CyberSIXT account of the early transfers. I treat the reported dollar value as an estimate. [PeckShieldAlert](https://x.com/PeckShieldAlert/status/2138963410155176274) had already identified the later pair. The numerical difference between 6,662.8 and the six transfers is 0.410871309690174685 ETH. The scope, timing and rounding of that external estimate may differ.

Relay reported a pause, said user funds were safe and subsequently described restoration as an estimate at 13:11:46 UTC. I do not equate a status update with execution on every network. The first displayed notice followed the last observed third-wave transaction by 4 minutes 36 seconds. The incident record itself predates that transaction. I cannot infer when the team learned of an issue.

To establish a user shortfall I would need a reconciliation of deposits against fills, repayments, refunds and outstanding obligations. I have no evidence identifying a particular person, a compromised key, the precise failure mechanism or a confirmed recovery. I have not established priority for any finding.

I provide [methods and reproduction steps](METHODS.md), [integrity hashes](SHA256SUMS) and [six negative controls](controls.py). All times refer to 1 January 2027 UTC.
