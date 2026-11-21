"""ABN / ACN normalisation and checksum validation (official ATO / ASIC algorithms)."""
import re

_ABN_WEIGHTS = (10, 1, 3, 5, 7, 9, 11, 13, 15, 17, 19)
_ACN_WEIGHTS = (8, 7, 6, 5, 4, 3, 2, 1)


def digits(value: str) -> str:
    return re.sub(r"\D", "", str(value or ""))


def is_valid_abn(abn: str) -> bool:
    d = digits(abn)
    if len(d) != 11 or d[0] == "0":
        return False
    nums = [int(c) for c in d]
    nums[0] -= 1
    return sum(n * w for n, w in zip(nums, _ABN_WEIGHTS)) % 89 == 0


def is_valid_acn(acn: str) -> bool:
    d = digits(acn)
    if len(d) != 9:
        return False
    total = sum(int(c) * w for c, w in zip(d[:8], _ACN_WEIGHTS))
    check = (10 - total % 10) % 10
    return check == int(d[8])


def classify(identifier: str) -> tuple[str, str]:
    """Return (kind, normalised) where kind is 'acn', 'abn' or 'invalid'."""
    d = digits(identifier)
    if len(d) == 9:
        return ("acn", d) if is_valid_acn(d) else ("invalid", d)
    if len(d) == 11:
        return ("abn", d) if is_valid_abn(d) else ("invalid", d)
    return "invalid", d
