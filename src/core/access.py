"""Who is calling? Personal access tokens.

Every person has a token of their own. The server knows only its SHA-256 hash
(ACCESS_TOKENS), so a leaked setting lets nobody in. The name in an approval and
in the audit log comes from the token and never from the request. Nobody can
approve something in somebody else's name.

Create a token: python scripts/create_access_token.py "Name"
Take it back:   delete the entry from ACCESS_TOKENS and restart.
"""
import hashlib
import hmac
import logging
import re
import secrets
from functools import lru_cache
from typing import Optional, Tuple

logger = logging.getLogger(__name__)

TOKEN_PREFIX = "ts_"  # makes a leaked token easy to find
_SHA256 = re.compile(r"[0-9a-f]{64}")


def new_token() -> str:
    return TOKEN_PREFIX + secrets.token_urlsafe(32)


def hash_token(token: str) -> str:
    """Plain SHA-256 is enough, because a token is 256 random bits and no password."""
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


@lru_cache(maxsize=8)
def parse_access_tokens(setting: str) -> Tuple[Tuple[str, str], ...]:
    """Reads "Aki:<hash>,Anna:<hash>". A broken entry lets nobody in."""
    entries = []
    for number, entry in enumerate((setting or "").split(","), start=1):
        if not entry.strip():
            continue
        name, _, digest = entry.rpartition(":")
        name, digest = name.strip(), digest.strip().lower()
        if name and name.isprintable() and _SHA256.fullmatch(digest):
            entries.append((name, digest))
        else:
            # Never log the entry itself. It may be a token somebody pasted.
            logger.error("ACCESS_TOKENS: entry %d is not 'name:sha256' and was ignored", number)
    return tuple(entries)


def person_for(token: str, entries: Tuple[Tuple[str, str], ...]) -> Optional[str]:
    """The name behind a token, or None."""
    digest = hash_token(token)
    found = None
    for name, known in entries:  # always all of them, so the time tells nothing
        if hmac.compare_digest(digest, known):
            found = name
    return found
