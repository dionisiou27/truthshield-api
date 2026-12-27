"""Evidence snapshots of routed items.

A snapshot shows what was seen and why it went to a person. It does not record
who wrote it: account names become keyed pseudonyms before anything reaches the
disk, and every file carries the last day it may exist in its name.

Pseudonymous is not anonymous. The text and the post id still lead to the post,
so these files are personal data. Never commit or publish them.
"""
import hmac
import json
import logging
import re
import secrets
from datetime import date, datetime, timedelta, timezone
from hashlib import sha256
from pathlib import Path
from typing import Any, Dict, Iterable, Optional, Set
from urllib.parse import urlsplit

from .config import settings

logger = logging.getLogger(__name__)

NAME_FIELDS = {"author_username", "author", "author_name", "username", "screen_name"}
URL_FIELDS = {"url", "content_url"}

# Here the path names the account. Platform and post id are stored on their own.
SOCIAL_HOSTS = (
    "twitter.com", "x.com", "tiktok.com", "instagram.com", "facebook.com", "fb.com",
    "threads.net", "threads.com", "youtube.com", "youtu.be", "t.me", "telegram.me",
    "reddit.com", "linkedin.com", "bsky.app", "vk.com",
)
_SOCIAL = "|".join(re.escape(host) for host in SOCIAL_HOSTS)
# Links (social ones also without "https://"), mail addresses, @names. Each part
# may only start where a word starts. Without that, a long text takes minutes.
NAMES_IN_TEXT = re.compile(
    rf"(?P<link>https?://[^\s<>\"']+|(?<![\w.@-])(?:[\w-]+\.)*(?:{_SOCIAL})/[^\s<>\"']+)"
    r"|(?P<mail>(?<![\w.+-])[\w.+-]+@[\w-]+(?:\.[\w-]+)+)"
    r"|(?<!\w)@(?P<handle>[\w.-]*\w)",
    re.IGNORECASE,
)
DELETE_AFTER = re.compile(r"_until-(\d{4}-\d{2}-\d{2})\.json$")


def _names_in(value: Any, field: str = "") -> Set[str]:
    """All account names an item states in its name fields."""
    if isinstance(value, dict):
        return set().union(*(_names_in(v, k) for k, v in value.items()))
    if isinstance(value, (list, tuple)):
        return set().union(*(_names_in(v, field) for v in value))
    return {value.strip().lstrip("@")} if field in NAME_FIELDS and isinstance(value, str) else set()


class EvidenceArchiver:
    """Writes snapshots with a SHA-256 content hash to demo_data/evidence/."""

    def __init__(self, base_dir: str = "demo_data/evidence", key: Optional[str] = None,
                 retention_days: Optional[int] = None) -> None:
        self.base_dir = Path(base_dir)
        self.base_dir.mkdir(parents=True, exist_ok=True)
        self.retention_days = retention_days or settings.evidence_retention_days
        key = key or settings.evidence_pseudonym_key
        if not key:
            # A fixed default would be public with this repository, and anybody
            # could work the names out again. Without a key the pseudonyms are
            # safe, but they change with every restart.
            logger.warning("EVIDENCE_PSEUDONYM_KEY is not set, author pseudonyms change with every restart")
        self._key = key.encode("utf-8") if key else secrets.token_bytes(32)

    def archive(self, item: Dict, decision: str, provenance: Optional[Dict] = None) -> Dict:
        """Store one snapshot and delete those whose time is up."""
        self.purge_expired()
        provenance = provenance or {}
        # Authors also name themselves in the text, in blog addresses, on mirrors.
        names = {name for name in _names_in([item, provenance]) if len(name) > 3}
        now = datetime.now(timezone.utc)
        delete_after = (now + timedelta(days=self.retention_days)).date().isoformat()
        payload = {
            "timestamp": now.isoformat(),
            "delete_after": delete_after,
            "decision": decision,
            "item": self._without_names(item, names),
            "provenance": self._without_names(provenance, names),
        }
        raw = json.dumps(payload, ensure_ascii=False, sort_keys=True).encode("utf-8")
        content_hash = sha256(raw).hexdigest()
        stamp = now.strftime("%Y-%m-%dT%H-%M-%S-%f")
        path = self.base_dir / f"{stamp}_{content_hash[:12]}_until-{delete_after}.json"
        path.write_text(json.dumps({**payload, "sha256": content_hash}, ensure_ascii=False, indent=2),
                        encoding="utf-8")
        # The hash outlives the snapshot, so a copy can still be checked later.
        with open(self.base_dir / "manifest.jsonl", "a", encoding="utf-8") as manifest:
            manifest.write(json.dumps({"timestamp": payload["timestamp"], "decision": decision,
                                       "sha256": content_hash}) + "\n")
        return {"sha256": content_hash, "path": str(path)}

    def purge_expired(self, today: Optional[date] = None) -> int:
        """Delete snapshots past their last day, return how many.

        Files without a date in the name come from older versions. They are left
        alone, because nobody has decided about them.
        """
        today = today or datetime.now(timezone.utc).date()
        deleted = 0
        for path in self.base_dir.glob("*.json"):
            match = DELETE_AFTER.search(path.name)
            if match and match.group(1) < today.isoformat():
                path.unlink(missing_ok=True)
                deleted += 1
        if deleted:
            logger.info("Deleted %d expired evidence snapshots", deleted)
        return deleted

    # --- names out ---------------------------------------------------------

    def pseudonym(self, name: str) -> str:
        """The same account gets the same pseudonym, the name cannot be read back."""
        normal = name.strip().lstrip("@").casefold().encode("utf-8")
        return f"user_{hmac.new(self._key, normal, sha256).hexdigest()[:16]}"

    def _without_names(self, value: Any, names: Iterable[str] = (), field: str = "") -> Any:
        if isinstance(value, dict):
            return {k: self._without_names(v, names, k) for k, v in value.items()}
        if isinstance(value, (list, tuple)):
            return [self._without_names(v, names, field) for v in value]
        if not isinstance(value, str) or not value.strip():
            return value
        if field in NAME_FIELDS:
            return self.pseudonym(value)
        if field in URL_FIELDS:
            text = self._link_without_name(value)
        else:
            text = NAMES_IN_TEXT.sub(self._replace_name, value)
        for name in names:
            text = re.sub(rf"(?<!\w){re.escape(name)}(?!\w)", self.pseudonym(name), text, flags=re.IGNORECASE)
        return text

    def _replace_name(self, match: "re.Match[str]") -> str:
        if match["link"]:
            return self._link_without_name(match["link"])
        if match["mail"]:
            return "[email]"
        return "@" + self.pseudonym(match["handle"])

    def _link_without_name(self, url: str) -> str:
        """Drop everything in a link that can name a person."""
        try:
            parts = urlsplit(url if "://" in url else f"https://{url}")
            host = (parts.hostname or "").lower()
        except ValueError:
            return "[link removed]"
        if not host:
            return "[link removed]"
        if any(host == s or host.endswith("." + s) for s in SOCIAL_HOSTS):
            return f"{parts.scheme}://{host}"
        path = "/".join("@" + self.pseudonym(p) if p.startswith("@") else p for p in parts.path.split("/"))
        return f"{parts.scheme}://{host}{path}"  # no query: it often carries personal ids
