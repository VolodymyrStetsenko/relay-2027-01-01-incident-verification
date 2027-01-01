# Two deposits, two matching Ethereum payments

**Volodymyr Stetsenko · VS Security Lab · 1 January 2027 · UTC**

In my [Base study](../2027-01-01-usdc/README.md) I excluded a nearby payment of 38.163505867230564850 ETH because it carried a different reference. I can now match that payment to a separate **61,080.076949 USDC deposit on Arbitrum One**.

I traced two deposits totaling **157,476.476726 USDC** and two Ethereum payments totaling **98.380471551965046425 ETH**. I would count neither deposit as a recovery without evidence of repayment. Both ETH payments already appear in the [Ethereum ledger](../../ethereum-in.csv). I add no new loss amount.

![Base and Arbitrum One deposits and corresponding Ethereum payments](routes.svg)

## Why I linked these records

The same transaction sender, `0xf70da97812cb96acdf810712aa562db8dfa3dbef`, submitted all four transactions. The same address, `0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436`, supplied the USDC and received both ETH payments. Those two facts leave room for confusion. I compared the full 32-byte ID in each [RelayErc20Deposit event](https://docs.relay.link/references/protocol/contracts/evm-depository) with the complete 32-byte reference of each Ethereum payment.

| Source deposit | 07:36:59 Ethereum · 60.216965684734481575 ETH | 07:37:35 Ethereum · 38.163505867230564850 ETH |
|---|---|---|
| 07:36:50 Base · 96,396.399777 USDC | Same ID, 9 seconds later | Different ID |
| 07:37:24 Arbitrum One · 61,080.076949 USDC | Different ID | Same ID, 11 seconds later |

Times are differences between block timestamps. They cannot establish exact processing latency. I used the complete pair of direct Ethereum payments from this sender to this recipient in the [earlier snapshot](../../ethereum-in.csv). I searched for the second reference after seeing it in the payment. This is a retrospective match. The two mismatches serve as cross-checks within this sample.

### Base

* [Deposit at block 77,993,173](https://basescan.org/tx/0x750cd6972e3a722f4cca5e01a936f2892341cc437b1184b0e1ce92afdb05317f) · `0x750cd6972e3a722f4cca5e01a936f2892341cc437b1184b0e1ce92afdb05317f`
* [Payment at block 26,755,963](https://etherscan.io/tx/0xae2565e212a65a46942e4d3a86ea6ee205fa7d12b8ee9b2b26133853356f2327) · `0xae2565e212a65a46942e4d3a86ea6ee205fa7d12b8ee9b2b26133853356f2327`
* Shared ID · `0x1c11b4e43c22d61961bc081d3c1713b856cecf5b393004cb15a22b36edbe2c28`

### Arbitrum One

* [Deposit at block 538,590,431](https://arbiscan.io/tx/0x9a87bc6c83e3db7edeb41b82b69d9cddcb7f39058909c40c133537f2dafbb710) · `0x9a87bc6c83e3db7edeb41b82b69d9cddcb7f39058909c40c133537f2dafbb710`
* [Payment at block 26,755,966](https://etherscan.io/tx/0xbebcf84fbf420bb04771aeb032aa7dd0bc18b59ce92d0d1f867af4bf91820abf) · `0xbebcf84fbf420bb04771aeb032aa7dd0bc18b59ce92d0d1f867af4bf91820abf`
* Shared ID · `0x5bb12eac108b7ddfd97ebf855fd43db95b19a577fb1c14c50e43d3b07cbacf3e`

I checked the [Circle token registry](https://developers.circle.com/stablecoins/usdc-contract-addresses) for Base `0x833589fcd6edb6e08f4c7c32d4f71b54bda02913` and Arbitrum One `0xaf88d065e77c8cc2239327c5edb3a432268e5831`. On both chains the token passed through `0xccc88a9d1b4ed6b0eaba998850414b24f1c315be` and `0xb92fe925dc43a0ecde6c8b1a2709c170ec4fff4f` to Relay's [depository](https://docs.relay.link/references/protocol/components/depository) at `0x4cd00e387622c35bddb9b4c962c136462338bc31`. I counted the amount once per route across three transfer logs.

## Arbitrum balance check

I queried incoming and outgoing USDC Transfer logs for the account on Arbitrum One from block 538,576,431 through 538,596,431 inclusive using arb1.arbitrum.io. Three incoming events originated at the depository. I saw one outgoing event. I checked balances through eth_call on arbitrum-one.public.blastapi.io at four heights.

| UTC | Block | USDC change | USDC running balance |
|---|---:|---:|---:|
| 06:24:28 | 538,576,430 | Opening | 0 |
| 06:42:28 | [538,580,013](https://arbiscan.io/tx/0xaa262fc8fae09a762355e2f5bd49d17bfac8062cfa1f8b709e0ad99fbe0273ed) | +1.000196 | 1.000196 |
| 07:20:49 | [538,587,261](https://arbiscan.io/tx/0xca9f5d136daac4b9483b80a5d963f0a15cdd36d5981469dc98148e70bc2b06dc) | +61,079.076753 | 61,080.076949 |
| 07:37:24 | 538,590,430 | Before deposit | 61,080.076949 |
| 07:37:24 | 538,590,431 | −61,080.076949 | 0 |
| 07:58:18 | [538,594,439](https://arbiscan.io/tx/0x1353c412aa42b10cbf749c98bb4095135c520c19a273cdacd17d3acf60bf8c41) | +6,341.058578 | 6,341.058578 |
| 08:08:01 | 538,596,431 | Closing | 6,341.058578 |

I excluded the later 6,341.058578 USDC from the 07:37 deposit. My earlier six-network sample did not include Arbitrum One. The two studies overlap on Base. Their totals cannot be added.

## What remains open

I confirmed a reference match in two public chains for each route. I cannot confirm internal settlement, ownership, an unauthorized signer, a backdoor, an exploit mechanism, or net user loss from these payments. My earlier [source record](../../README.md) credits ZachXBT and PeckShieldAlert for public leads. [CyberSIXT](https://cybersixt.com/originals/relay-protocol-hack) also reported on the incident. I did not establish priority for these matches. I used AI assistance to collect evidence, write code, calculate amounts and edit this report.

## Reproduction

I used Python 3.12.16, curl and public JSON-RPC. I checked seven transactions on two endpoints per network. Providers may share infrastructure. [Observations](observations.json) include selected receipt fields, USDC Transfer logs relevant to the two routes and the three credits, deposit events, references and state samples. The [later native account checkpoint](checkpoint.json) is a separate measurement.

Run in this folder with Python 3.10 or newer.

```sh
sha256sum --strict -c SHA256SUMS
python3 -I verify.py
python3 -B -m unittest -v
python3 -B recheck.py
```

I ran ten offline tests, including nine altered inputs expected to fail and one row-order check. The live script verifies the selected logs, transaction positions, block hashes, times, payment references and values on two endpoints per network. All fourteen endpoint comparisons matched. It does not repeat the discovery search, the separate balance queries or the native checkpoint. I could not obtain the full internal Arbitrum call trace on the public endpoints tested. My token route relies on emitted events and state checks. No signing key, transaction submission or exploit execution is required.
