# Update — 2027-01-01T18:20:51Z

**Volodymyr Stetsenko · VS Security Lab · public evidence record · UTC**

I rechecked the last repository state before this update. The previous repository head was commit [`ee64aaf55c0cc6b416f464d9759a578375870d28`](https://github.com/VolodymyrStetsenko/relay-2027-01-01-incident-verification/commit/ee64aaf55c0cc6b416f464d9759a578375870d28), created at 2027-01-01T14:40:30Z. Its saved follow-up stopped at Ethereum block 26,757,969 and Base block 78,112,540. The repository had no `updates/` directory, so this is a new file and does not replace any prior file.

## Official Relay update

I read the official incident API at [status.relay.link/api/v2/incidents.json](https://status.relay.link/api/v2/incidents.json) and the public incident page at [status.relay.link/incidents/01MB841C0G61KF82DE936YAMB6](https://status.relay.link/incidents/01MB841C0G61KF82DE936YAMB6).

The incident ID is `01MB841C0G61KF82DE936YAMB6`. The API reports:

- incident status: `monitoring`;
- incident `updated_at`: 2027-01-01T17:46:22Z;
- `monitoring_at`: 2027-01-01T17:19:08Z;
- latest update ID: `01MB95NKMAMJ52NPF9H52TX9C7`;
- latest update `created_at`: 2027-01-01T17:44:56Z;
- latest update `display_at`: 2027-01-01T17:46:22Z.

Relay's latest public message says that service has been restored on some chains and that the remaining chains are being brought back. It repeats that users do not need to revoke approvals and should not send funds to existing Relay deposit addresses. An earlier update with ID `01MB90GE1RZQ3QJZ5QMBQM84NG` was displayed at 2027-01-01T17:19:08Z with the same staged-restoration message.

These are Relay's official statements. They do not, by themselves, prove execution on a particular chain, a root cause, a balance reconciliation, or a user-loss amount.

## Read-only Ethereum and Base gap check

I used the lower common finalized boundary available from each RPC pair and required the same block hash before comparing state.

| Network | Common finalized block | UTC block time | Block hash | RPCs |
|---|---:|---|---|---|
| Ethereum | 26,759,077 (`0x1984fa5`) | 2027-01-01T18:05:11Z | `0x3646f9fda9e3c415caea76c9c5b3e69f4d6921cd1870b28534e6301a3564153e` | [eth.drpc.org](https://eth.drpc.org), [eth-mainnet.public.blastapi.io](https://eth-mainnet.public.blastapi.io) |
| Base | 78,179,752 (`0x4a8eda8`) | 2027-01-01T17:58:46Z | `0xb582bd77a3d730bfd18c952bf072ee1ddd7c2773f721a1c8a64a51ff86e38a6e` | [mainnet.base.org](https://mainnet.base.org), [base-rpc.publicnode.com](https://base-rpc.publicnode.com) |

Both RPCs in each row returned the same block hash. At those blocks, both RPCs returned the following native-ETH state. I do not mix these balances with token balances, transfer sums, fees, or loss estimates.

| Network | Address | Native balance | Nonce | Code |
|---|---|---:|---:|---|
| Ethereum | `0x04dea25b8661f1e88b769cf75bd3d33e776d811d` | 0.000000002400000000 ETH | 13 | empty |
| Ethereum | `0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436` | 0.000000004600000000 ETH | 14 | empty |
| Ethereum | `0xe8d5f06f3b48468ce40a28b352c62bf925c311a6 | 5803.583276890718238768 ETH | 0 | empty |
| Ethereum | `0xe3e665626c8826df31128d9a6db07350435c7e4d` | 858.805862029515302042 ETH | 0 | empty |
| Base | `0x04dea25b8661f1e88b769cf75bd3d33e776d811d` | 0.000809302674688596 ETH | 23 | empty |
| Base | `0xf12f96d0f31614b8da5853d8ab8bf80b2b8d6436` | 0.000901655523071155 ETH | 16 | empty |
| Base | `0xe8d5f06f3b48468ce40a28b352c62bf925c311a6` | 0 ETH | 0 | empty |
| Base | `0xe3e665626c8826df31128d9a6db07350435c7e4d` | 0 ETH | 0 | empty |

The native balances and nonces are unchanged from the repository's last confirmed samples for the corresponding addresses. Because all four addresses have empty code and no nonce increased, I found no new qualifying outward root transaction from any of the four addresses between the saved checkpoints and the common finalized boundaries. This bounded observation is not a claim that no inbound token event occurred, that no other address moved funds, or that Relay's net loss is zero.

## Verification limit

I queried `trace_filter` for all four full addresses over the gap. Ethereum dRPC returned zero matching traces. The second Ethereum trace endpoint required authorization. The public Base endpoints rejected `trace_filter` with authorization/forbidden responses. Public `eth_getLogs` requests were also limited or rate-limited over these ranges. Therefore I do not label the negative movement observation as a two-RPC trace-and-receipt proof, and I add no new transfer, receipt, token amount, fee, or net-loss figure. No movement graph is included because no new substantial movement passed the requested verification threshold.

I used AI assistance for public-data retrieval, RPC calls, calculations, and writing. I take responsibility for separating Relay's official messages from my measurements. Earlier public leads and authors, including ZachXBT and PeckShieldAlert, remain credited in the repository; I make no priority claim and add no inference about any person's identity or intent. I used no payloads, secrets, personal data, wallet interaction, paid action, exploit testing, or outreach.