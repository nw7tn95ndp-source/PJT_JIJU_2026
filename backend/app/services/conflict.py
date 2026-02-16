import hashlib
import re


def normalize_text(value: str) -> str:
    return re.sub(r"\s+", "", value).lower()


def hash_query(value: str) -> str:
    return hashlib.sha256(value.encode()).hexdigest()
