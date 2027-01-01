# Relay incident · Where did the USDC behind two ETH payments come from?

**Volodymyr Stetsenko · VS Security Lab · 1 January 2027 · UTC**

I traced two payments totalling **98.380471551965046425 ETH** to a single Ethereum address. On Base and Arbitrum One, the same address received **157,476.476726 USDC** in four transfers from Relay’s depository. The full balance on each chain then moved back into that depository. Each deposit ID matched the full input of one Ethereum payment.

I started with the two [previously matched routes](../2027-01-01-two-routes/). My question was whether another USDC source contributed to either deposit. I found no other native USDC credits to this address in the two windows below. The two ETH payments and the USDC deposits describe opposite sides of the routes. Counting both as losses would double count the flow.

## Ledger

All times are block timestamps. I count each deposit once across its three USDC Transfer events. The address that submitted each deposit transaction differs from the address from which the tokens moved.

| UTC | Chain | Movement | Amount | Block |
|---|---|---|---:|---:|
| 06:42:27 | Base | Depository to tracked address | 1.000196 USDC | 77,976,861 |
| 06:42:28 | Arbitrum One | Depository to tracked address | 1.000196 USDC | 538,580,013 |
| 07:20:48 | Base | Depository to tracked address | 96,395.399581 USDC | 77,988,364 |
| 07:20:49 | Arbitrum One | Depository to tracked address | 61,079.076753 USDC | 538,587,261 |
| 07:36:50 | Base | Full balance deposited | 96,396.399777 USDC | 77,993,173 |
| 07:36:59 | Ethereum | Payment matching Base ID | 60.216965684734481575 ETH | 26,755,963 |
| 07:37:24 | Arbitrum One | Full balance deposited | 61,080.076949 USDC | 538,590,431 |
| 07:37:35 | Ethereum | Payment matching Arbitrum One ID | 38.163505867230564850 ETH | 26,755,966 |

I measured balances after the opening block, after the block preceding each deposit and after the deposit block. I searched in both directions from opening block + 1 through the deposit block inclusive.

| Chain | Opening block · USDC | Before deposit · USDC | After deposit · USDC |
|---|---:|---:|---:|
| Base | 77,976,721 · 0 | 77,993,172 · 96,396.399777 | 77,993,173 · 0 |
| Arbitrum One | 538,576,430 · 0 | 538,590,430 · 61,080.076949 | 538,590,431 · 0 |

A later 6,341.058578 USDC credit on Arbitrum One at 07:58:18 falls outside these windows. The zeroes describe two block ends only.

## Which address did what?

| Role | Full address |
|---|---|
| USDC recipient, subsequent token source and ETH recipient | `0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436` |
| Transaction sender for the four initial credits | `0x2bb4ec3f433f72ce984eba2b4832209bae151363` |
| Transaction sender for both deposits and both ETH payments | `0xf70da97812cb96acdf810712aa562db8dfa3dbef` |
| V3 approval proxy | `0xccc88a9d1b4ed6b0eaba998850414b24f1c315be` |
| V3 ERC-20 router | `0xb92fe925dc43a0ecde6c8b1a2709c170ec4fff4f` |
| V2 depository | `0x4cd00e387622c35bddb9b4c962c136462338bc31` |
| Base USDC | `0x833589fcd6edb6e08f4c7c32d4f71b54bda02913` |
| Arbitrum One USDC | `0xaf88d065e77c8cc2239327c5edb3a432268e5831` |

On both chains I followed the USDC through the approval proxy and router to the depository. I checked the [Circle registry](https://developers.circle.com/stablecoins/usdc-contract-addresses), [Relay documentation](https://docs.relay.link/references/api/api_resources/contract-addresses#solver-addresses) and [Relay chain registry](https://api.relay.link/chains). Relay lists the sender of both ETH payments as an EVM solver. The two registry captures at 14:26:04 and 19:47:08 list that address on all three networks. Both captures postdate the transactions. A listing cannot establish historical key control, an exclusive operator or intent.

## When was the pause announced?

The [Relay incident](https://status.relay.link/incidents/01MB841C0G61KF82DE936YAMB6) has a creation timestamp of 07:57:10. Its earliest update in the [status feed](https://status.relay.link/api/v2/incidents.json) has a display timestamp of **08:02:59**. The two payment block times precede that display time by **26 minutes** and **25 minutes 24 seconds** respectively. I cannot determine when operations actually stopped or when anyone became aware of the incident.

## Public records

### Base

* 06:42:27 · [0x09589920917c932e1ab246c4dd003565e4ee1c7ab7de63f383677d45077fabf2](https://basescan.org/tx/0x09589920917c932e1ab246c4dd003565e4ee1c7ab7de63f383677d45077fabf2)
* 07:20:48 · [0x160891ffcd2ae0304fa73f43f70423202defc745f51bed055d6b15390f43576e](https://basescan.org/tx/0x160891ffcd2ae0304fa73f43f70423202defc745f51bed055d6b15390f43576e)
* 07:36:50 · [0x750cd6972e3a722f4cca5e01a936f2892341cc437b1184b0e1ce92afdb05317f](https://basescan.org/tx/0x750cd6972e3a722f4cca5e01a936f2892341cc437b1184b0e1ce92afdb05317f)
* 07:36:59 · [0xae2565e212a65a46942e4d3a86ea6ee205fa7d12b8ee9b2b26133853356f2327](https://etherscan.io/tx/0xae2565e212a65a46942e4d3a86ea6ee205fa7d12b8ee9b2b26133853356f2327)
* Shared ID · `0x1c11b4e43c22d61961bc081d3c1713b856cecf5b393004cb15a22b36edbe2c28`

### Arbitrum One

* 06:42:28 · [0xaa262fc8fae09a762355e2f5bd49d17bfac8062cfa1f8b709e0ad99fbe0273ed](https://arbiscan.io/tx/0xaa262fc8fae09a762355e2f5bd49d17bfac8062cfa1f8b709e0ad99fbe0273ed)
* 07:20:49 · [0xca9f5d136daac4b9483b80a5d963f0a15cdd36d5981469dc98148e70bc2b06dc](https://arbiscan.io/tx/0xca9f5d136daac4b9483b80a5d963f0a15cdd36d5981469dc98148e70bc2b06dc)
* 07:37:24 · [0x9a87bc6c83e3db7edeb41b82b69d9cddcb7f39058909c40c133537f2dafbb710](https://arbiscan.io/tx/0x9a87bc6c83e3db7edeb41b82b69d9cddcb7f39058909c40c133537f2dafbb710)
* 07:37:35 · [0xbebcf84fbf420bb04771aeb032aa7dd0bc18b59ce92d0d1f867af4bf91820abf](https://etherscan.io/tx/0xbebcf84fbf420bb04771aeb032aa7dd0bc18b59ce92d0d1f867af4bf91820abf)
* Shared ID · `0x5bb12eac108b7ddfd97ebf855fd43db95b19a577fb1c14c50e43d3b07cbacf3e`

## How to reproduce

I used Python 3.12.16, curl and read-only JSON-RPC. From a complete checkout, enter this directory and run the following commands. The last command requires public endpoints with historical data.

```sh
sha256sum --strict -c SHA256SUMS
(cd ../2027-01-01-two-routes && sha256sum --strict -c SHA256SUMS && python3 -I verify.py && python3 -B -m unittest -v)
python3 -I check.py -v
python3 -B replay.py
```

[Funds](funds.json) contains selected receipt fields and end-of-block samples. [Registry](registry.json) records selected fields and hashes of the complete HTTP response bodies at capture. Live directories change. Their original response bodies are outside this snapshot. The offline checks verify consistency of the saved extracts. To check the listings independently, inspect the official links above, including the earliest update’s display_at field in the status feed.

I used one log service per chain and checked each transaction on two endpoints. For historical balances I used two endpoints on Base and one on Arbitrum One. Providers can share infrastructure. The live replay queries the two complete USDC log windows again, checks the three balances per chain, then verifies all eight transactions including the two Ethereum inputs. A service error leaves that run incomplete. The receipt logs establish the token route. I could not obtain a complete internal Arbitrum execution trace.

I tested an unchanged sample and eight alterations covering balances, credit amount, token source, transaction sender, solver listing, router, notice timestamp and payment sender. The [earlier study](../2027-01-01-two-routes/) supplies the original cross-chain observations and ten separate tests.

The first live replay stopped on a log query with no result field. After repeating the queries, the four log responses matched the original capture byte for byte. The complete replay then matched both log windows, all six state samples and all eight transactions. The original ten tests and the two additional test methods passed, including rejection of all eight altered samples in the new suite.

## Limits and attribution

I cannot establish authorization of the initial credits, the identity of a key holder, a motive, incident cause, recovery or net customer losses from this ledger. The next evidence I would seek is a reconciliation of the four initial credits against the underlying orders and settlement records.

I credit the [public leads recorded in the investigation](../../README.md#public-claims-and-remaining-questions). I make no priority claim. I used AI assistance for data collection, code, arithmetic and editing.
