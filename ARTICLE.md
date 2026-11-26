# A validated transaction is not a paid invoice
## Five checks for reading an XRP Ledger payment receipt

*Original educational material by LuxeDigitalNest, prepared with AI-assisted drafting, coding and technical review. Published November 26, 2026. No claim of human-only authorship or guaranteed award eligibility. Educational testnet example, not financial advice.*

Imagine a café gives a customer an invoice for 100 XRP. A transaction hash arrives in the checkout system. Is that enough to close the invoice? No: a hash identifies a transaction, but it does not prove the right payment reached the right account in the right amount.

Here is a small, practical exercise using a real public XRP Ledger **testnet** receipt. No wallet connection, private key or transaction submission is needed.

### 1. Look up the receipt on the intended network

Use the `tx` method on a trusted server for the correct network. Check that the returned transaction hash matches the hash you are looking up. An unavailable lookup is not evidence that an invoice was paid or that the transaction failed. Treat it as pending investigation. Testnet and mainnet records must never be confused.

### 2. Wait for validation and check the result

A proposed transaction is not final. Require `validated: true` and inspect the metadata's `TransactionResult`. For this Payment example, require `tesSUCCESS`. A validated transaction with a `tec` result can consume a fee without successfully completing the intended payment. Validation and successful execution are distinct checks.

### 3. Match the recipient and destination tag

Check the transaction type is `Payment`. Compare `Destination` and, if the invoice uses one, `DestinationTag` against the merchant's stored invoice details. Never learn the expected recipient from the payment being verified. A destination tag helps an account receiving payments for many customers identify the appropriate account or invoice in its own system.

### 4. Read what was delivered, not just what was requested

Inspect `meta.delivered_amount` to determine what arrived. The requested amount (`DeliverMax` in API v2; `Amount` in API v1) is not a general-purpose receipt for actual delivery. Partial payments are a legitimate feature, but a checkout should not mark an invoice as fully paid merely because the request specified the full amount.

Native XRP values in this field are strings representing integer drops; 1 XRP is 1,000,000 drops. For an exact invoice of 100 XRP, the expected amount is 100,000,000 drops. Use integer arithmetic. If the field is absent, unavailable, malformed, represents a different asset, or does not meet the invoice policy, route the transaction for review. This teaching implementation intentionally supports native XRP only, not issued currencies or other assets.

### 5. Apply the invoice once

After all checks pass, prevent a transaction from being credited twice. A production implementation needs durable, atomic bookkeeping, network-qualified transaction identities, trusted invoice records, and reconciliation. A Python set in an example is not a substitute for that production design.

### A real public testnet example

For this lesson, a validated ledger was examined via the XRPL Labs public testnet endpoint, then queried one Payment separately by its hash on the same endpoint. The observation was made on 26 November 2026 at 10:50:52 UTC.

| Receipt field | Observed value |
|---|---|
| Network | Testnet (selected endpoint) |
| Ledger index | 10,334 |
| Validated | true |
| Transaction type | Payment |
| TransactionResult | tesSUCCESS |
| DeliverMax | 100000000 drops |
| delivered_amount | 100000000 drops = 100 test XRP |
| Destination tag | Not present |

Transaction hash: `036051303E067CF631910FECD53EC1742D6E505F4237C30B459BF578FA664DC3`

[Open the public testnet explorer](https://testnet.xrpl.org/transactions/036051303E067CF631910FECD53EC1742D6E505F4237C30B459BF578FA664DC3). Testnet history can be reset, so the companion sample preserves the selected response fields. Two queries to the same server agreed; a second provider request failed. This is not independent-node corroboration or proof that the author owns the payment. It has no claimed monetary value.

### Try the lesson locally

The companion `receipt.py` accepts an API v2 result and trusted invoice parameters. Run the standard-library tests with Python 3.10 or later:

```sh
python -m unittest -v
```

The tests replay the captured sample and exercise synthetic cases including an unvalidated transaction, a failed transaction, mismatched recipient or tag, unexpected delivery amount and duplicate processing. A `MATCH` decision is a teaching result, not a transfer of money or an accounting entry.

**Takeaway:** identify the correct network and transaction, confirm final successful execution, match the recipient, verify actual delivery, then record the invoice once. If anything is unknown, investigate instead of guessing.

### Official documentation

- [Transaction metadata](https://xrpl.org/docs/references/protocol/transactions/metadata)
- [Finality of results](https://xrpl.org/docs/concepts/transactions/finality-of-results)
- [Partial payments](https://xrpl.org/docs/concepts/payment-types/partial-payments)
- [Reliable transaction submission](https://xrpl.org/docs/concepts/transactions/reliable-transaction-submission)
- [tx API reference](https://xrpl.org/docs/references/http-websocket-apis/public-api-methods/transaction-methods/tx)
- [Public servers](https://xrpl.org/docs/tutorials/public-servers)

#XRPEducationMonth
