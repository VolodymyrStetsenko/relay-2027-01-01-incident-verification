# Relay | Tracing the funds on 1 January 2027

**Volodymyr Stetsenko · VS Security Lab · Public evidence record · UTC**

I followed the two addresses reported in connection with the Relay service interruption. On Ethereum I found six successful transfers to two further addresses between 11:21:11 and 11:26:23. Both routes began with exactly 1 ETH. I measure **6,662.389128690309825315 ETH** in those six transfers. A transfer sum alone cannot establish Relay's net loss.

| Ethereum sender | Ethereum recipient | Transfers | ETH transferred |
|---|---|---:|---:|
| 0x04dea25b8661f1e88b769cf75bd3d33e776d811d | 0xe8d5f06f3b48468ce40a28b352c62bf925c311a6 | 4 | 5,803.583266702948831402 |
| 0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436 | 0xe3e665626c8826df31128d9a6db07350435c7e4d | 2 | 858.805861987360993913 |

At Ethereum block **26,757,906** (14:08:23), the recipients held 5,803.583276890718238768 and 858.805862029515302042 ETH respectively. Each had zero sender nonce and empty code. I reconciled the difference of 0.000010229923715495 ETH to eight other payments. Two further calls carried zero ETH. Four distinct small senders matched the first four and last four hexadecimal characters of the corresponding larger sender. Similarity alone establishes neither intent nor common ownership.

## What I checked

I used the [two reported addresses](https://cointelegraph.com/news/relay-protocol-halts-services-zachxbt-11m-exploit) as leads. The $10.9 million estimate belongs to ZachXBT. [ChainCatcher, citing PeckShieldAlert](https://www.chaincatcher.com/en/article/2316748), already reported both recipient addresses and 6,662.8 ETH. I cannot reproduce that exact amount from the six transfers. I make no claim of priority.

I compared [Ethereum and Base snapshots](checkpoints.json) on two RPC endpoints per network at matching block hashes. For [each incoming call](distribution.json) I matched transaction, receipt and block position with the Ethereum trace results from blocks 26,757,074 through 26,757,906 inclusive. The six primary receipts also passed a second provider check. I include block hashes, full transaction hashes, timestamps, values in wei and account states. Run `python3 -I verify.py` in this directory to check the saved extracts offline. This is a replay of selected public records. RPC operators may share infrastructure.

The [Relay status page](https://status.relay.link/incidents/01MB841C0G61KF82DE936YAMB6) reports a pause across supported chains and says user funds are safe. The [incident metadata](status.json) distinguishes record creation at 07:57:10 from first display at 08:02:59. Neither establishes the exact second that every service stopped. I have no independent reconciliation of user liabilities, confirmed root cause or verified human identity.

I used AI assistance for data retrieval, code, calculations and writing. I take responsibility for separating measurements from third-party claims. The evidence covers public records only.
