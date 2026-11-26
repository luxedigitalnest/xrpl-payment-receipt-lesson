"""Educational, read-only validation of a native XRP Payment receipt (API v2).
No wallet, transaction submission, network calls or crediting funds.
"""
from dataclasses import dataclass
import re

HEX64 = re.compile(r"[A-Fa-f0-9]{64}\Z")
DROPS = re.compile(r"(?:0|[1-9][0-9]*)\Z")
MAX_DROPS = 100_000_000_000_000_000

@dataclass(frozen=True)
class Decision:
    state: str
    explanation: str
    delivered_drops: int | None = None


def positive_drops(value):
    if not isinstance(value, str) or not DROPS.fullmatch(value) or len(value) > 18:
        return None
    amount = int(value)
    return amount if 0 < amount <= MAX_DROPS else None


def verify(result, *, expected_hash, expected_destination, expected_drops,
           expected_tag=None, network='testnet', seen=()):
    """Fail closed for a single invoice. Caller must trust/verify the network endpoint.
    Only exact native XRP amounts are supported; other asset types require a separate
    implementation. `seen` is a teaching example, not a production atomic store.
    """
    if network != 'testnet':
        return Decision('REVIEW', 'This educational example is testnet-only.')
    if not isinstance(expected_hash, str) or not HEX64.fullmatch(expected_hash):
        return Decision('REVIEW', 'Invalid expected transaction hash.')
    if not isinstance(expected_destination, str) or not expected_destination:
        return Decision('REVIEW', 'Missing trusted destination.')
    if type(expected_drops) is not int or not 0 < expected_drops <= MAX_DROPS:
        return Decision('REVIEW', 'Expected amount must be positive integer drops.')
    if expected_tag is not None and (type(expected_tag) is not int or not 0 <= expected_tag <= 2**32-1):
        return Decision('REVIEW', 'Invalid expected destination tag.')
    if not isinstance(result, dict) or result.get('status') != 'success':
        return Decision('WAIT', 'No successful lookup; missing data is not proof of failure.')
    if result.get('validated') is not True:
        return Decision('WAIT', 'Result is not confirmed in a validated ledger.')
    actual_hash = result.get('hash')
    if not isinstance(actual_hash, str) or not HEX64.fullmatch(actual_hash) or actual_hash.upper() != expected_hash.upper():
        return Decision('REVIEW', 'Transaction hash mismatch.')
    if type(result.get('ledger_index')) is not int or result['ledger_index'] <= 0:
        return Decision('REVIEW', 'Missing validated ledger index.')
    if not isinstance(result.get('ledger_hash'), str) or not HEX64.fullmatch(result['ledger_hash']):
        return Decision('REVIEW', 'Missing validated ledger hash.')
    tx = result.get('tx_json')
    meta = result.get('meta')
    if not isinstance(tx, dict) or not isinstance(meta, dict):
        return Decision('REVIEW', 'Expected API v2 transaction and metadata objects.')
    if tx.get('TransactionType') != 'Payment':
        return Decision('REJECT', 'Not a Payment transaction.')
    code = meta.get('TransactionResult')
    if isinstance(code, str) and code.startswith('tec'):
        return Decision('REJECT', 'Validated transaction failed; fee may have been consumed.')
    if code != 'tesSUCCESS':
        return Decision('REVIEW', 'Unrecognized or missing final result code.')
    if tx.get('Destination') != expected_destination:
        return Decision('REJECT', 'Wrong destination account.')
    # Exact tag matching is this lesson's invoice policy, including an absent tag.
    actual_tag = tx.get('DestinationTag')
    if actual_tag is not None and (type(actual_tag) is not int or not 0 <= actual_tag <= 2**32-1):
        return Decision('REVIEW', 'Malformed destination tag.')
    if actual_tag != expected_tag:
        return Decision('REJECT', 'Wrong destination tag for this invoice.')
    amount = positive_drops(meta.get('delivered_amount'))
    if amount is None:
        return Decision('REVIEW', 'Actual native XRP delivery unavailable or unsupported.')
    if amount != expected_drops:
        return Decision('REVIEW', 'Actual delivery differs from the exact invoice amount.', amount)
    if ('testnet', actual_hash.upper()) in seen:
        return Decision('DUPLICATE', 'Already processed on this network.', amount)
    return Decision('MATCH', 'Final successful Payment matches this test invoice; no credit was posted.', amount)
