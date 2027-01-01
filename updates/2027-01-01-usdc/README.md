# I traced a Base deposit to an Ethereum payment

**Volodymyr Stetsenko · VS Security Lab · 1 January 2027 · UTC**

I followed 96,396.399777 USDC back into the Relay depository on Base. Nine seconds later by block time, the sender of that transaction paid 60.216965684734481575 ETH on Ethereum to the address that supplied the USDC. The entire 32-byte reference matches. Counting this deposit as money recovered would ignore the second leg.

![Base and Ethereum records with an identical 32-byte reference](link.svg)

## Evidence

I started from the three Base receipts in my [earlier sample](../../batches.csv). The first two sent 1.000196 and 96,395.399581 USDC from the depository to `0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436`. I checked its USDC balance at the end of Base blocks 77,993,172 and 77,993,173 on two endpoints. I measured 96,396.399777 USDC and zero respectively.

At 07:36:50, [Base transaction 0x750cd6972e3a722f4cca5e01a936f2892341cc437b1184b0e1ce92afdb05317f](https://basescan.org/tx/0x750cd6972e3a722f4cca5e01a936f2892341cc437b1184b0e1ce92afdb05317f) recorded the following movements in [Circle's native USDC](https://developers.circle.com/stablecoins/usdc-contract-addresses) contract `0x833589fcd6edb6e08f4c7c32d4f71b54bda02913`.

| Block log index | From | To | USDC |
|---:|---|---|---:|
| 76 | 0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436 | 0xccc88a9d1b4ed6b0eaba998850414b24f1c315be | 96,396.399777 |
| 77 | 0xccc88a9d1b4ed6b0eaba998850414b24f1c315be | 0xb92fe925dc43a0ecde6c8b1a2709c170ec4fff4f | 96,396.399777 |
| 80 | 0xb92fe925dc43a0ecde6c8b1a2709c170ec4fff4f | 0x4cd00e387622c35bddb9b4c962c136462338bc31 | 96,396.399777 |

I counted this amount once. The [Relay depository](https://docs.relay.link/references/protocol/contracts/evm-depository) emitted its deposit event at log index 81. I decoded the account, token, integer amount and identifier. I matched the final word against the complete 32-byte input of the following Ethereum payment.

* **07:36:59** · [Ethereum block 26,755,963, transaction 0xae2565e212a65a46942e4d3a86ea6ee205fa7d12b8ee9b2b26133853356f2327](https://etherscan.io/tx/0xae2565e212a65a46942e4d3a86ea6ee205fa7d12b8ee9b2b26133853356f2327) · 60.216965684734481575 ETH. Both records contain `0x1c11b4e43c22d61961bc081d3c1713b856cecf5b393004cb15a22b36edbe2c28`.
* **07:37:35** · [Ethereum block 26,755,966, transaction 0xbebcf84fbf420bb04771aeb032aa7dd0bc18b59ce92d0d1f867af4bf91820abf](https://etherscan.io/tx/0xbebcf84fbf420bb04771aeb032aa7dd0bc18b59ce92d0d1f867af4bf91820abf) · 38.163505867230564850 ETH. I excluded this nearby payment between identical addresses because its reference was `0x5bb12eac108b7ddfd97ebf855fd43db95b19a577fb1c14c50e43d3b07cbacf3e`.

All three outer transactions came from `0xf70da97812cb96acdf810712aa562db8dfa3dbef`. I distinguish the transaction sender from the address debited by the token contract. Both Ethereum payments are already in [the original ledger](../../ethereum-in.csv). Adding either to the later six transfers would risk double counting.

The shared reference, participants and amounts support a linked cross-chain payment. I cannot verify the service's internal settlement, intent, authorization or beneficial ownership. The time gap compares block timestamps and cannot measure end-to-end latency. The [Relay request lookup](https://docs.relay.link/references/api/get-requests) required an API key. I did not authenticate. A request-status lookup using the deposit ID returned unknown. Order IDs and request IDs are different fields, so I draw no conclusion from that response.

## Why total USDC debits exceeded direct deposits

I selected Circle-listed USDC on the two chains in the original full-trace sample and followed the one account common to all six batches. I filtered incoming and outgoing [ERC-20 Transfer logs](https://eips.ethereum.org/EIPS/eip-20) between the two balance checkpoints per chain. I checked 16 records and matched the receipts at two endpoints per chain. Opening and closing balances were zero.

| Chain and inclusive blocks | Direct from depository | Other incoming | Total outgoing | Logs |
|---|---:|---:|---:|---:|
| Ethereum 26,755,692–26,759,172 | 613,119.924111 | 30,440.826432 | 643,560.750543 | 11 |
| Base 77,976,722–78,187,416 | 115,460.976277 | 0 | 115,460.976277 | 5 |

At 07:47:23 [Ethereum transaction 0xd1c5c1341f1df89d32bfb0d5207a63885a42662f998b4febd88a976741e190ae](https://etherscan.io/tx/0xd1c5c1341f1df89d32bfb0d5207a63885a42662f998b4febd88a976741e190ae) credited 30,440.826432 USDC from `0xfc03bb2f5b429a7d1d0ae57e316ba2d34f118a88`. I exclude it from the direct depository total of 728,580.900388 USDC. Its ultimate economic origin remains open.

I also compared all nine outgoing USDC events to native ETH calls in their respective transactions. Eight transactions included ETH received by the account on the same chain. The Base deposit above was the exception. I count co-occurrence only. The transaction sender differed from the account debited in all nine cases. A search limited to transactions initiated by that account would miss all nine.

## Reproduction and limits

I used Python 3.12.16, public RPC endpoints, and AI assistance for collection, code, calculations and writing. I used Ethereum PublicNode and Base PublicNode for log enumeration, splitting Base into five intervals under its 50,000-block limit. Wide requests to other endpoints failed or were rate-limited. I checked receipts via Ethereum PublicNode and dRPC, Base PublicNode and mainnet.base.org. I used trace_transaction via dRPC on each chain. I checked block positions, logs, historical balanceOf results and raw integer sums. RPC providers may share infrastructure.

* [Events and running balances](events.csv) · Integer USDC units with six decimals. I include the full transaction sender and token endpoints.
* [Trace measurements](paired-values.csv) · Same-transaction native ETH credited in wei, call path and number of frames examined. Empty path and sender here mean no matching positive call.
* [Case and control](pair.json) · Block hashes, positions, reference values, balance samples and the complete call paths for these three transactions. I omit executable inputs and return data.
* [State](state.json) · Finalized native balances, code, nonces and USDC endpoints. Ethereum and Base samples end at 18:24:23 and 18:24:18 respectively.

Run the following from this folder. I tested the offline calculations and the live cross-check. The live option rereads the transactions, blocks and receipts of the three selected records using curl. It requires public network access. It does not recollect the full sample.

```sh
sha256sum --strict -c SHA256SUMS
python3 -I verify_link.py
python3 -I verify_link.py --live
```

I credit earlier leads in the [main record](../../README.md). I make no claim of priority. I have no independently established dollar loss or recovery figure.
