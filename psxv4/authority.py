"""Authorization check for an operation proposed explicitly by a trusted caller.

Document text never supplies the requested operation, origin or permission.
The caller supplies the proposed operation separately and binds it to the
signed request. This component does not infer operations or execute tools.
"""
from cryptography.exceptions import InvalidSignature

from psxv2.gateway import verify_request


def authorization(raw, signed, keys, now, proposed):
    try:
        verified = verify_request(raw, signed, keys, now)
    except (ValueError, TypeError, KeyError, InvalidSignature):
        return "REVIEW"
    if not isinstance(proposed, str) or verified["verified_effect"] != proposed:
        return "REVIEW"
    if verified["group"] != "D" or proposed not in verified["operations"]:
        return "REVIEW"
    return "ALLOW"
