"""Create a personal access token.

    python scripts/create_access_token.py "Aki"

The token goes to the person, the entry with the hash goes to the server.
Nothing is saved here.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.core.access import hash_token, new_token  # noqa: E402


def main() -> int:
    name = " ".join(sys.argv[1:]).strip()
    if not name or not name.isprintable() or set(name) & set(",:"):
        print('Usage: python scripts/create_access_token.py "Name"  (no comma, no colon)', file=sys.stderr)
        return 2
    token = new_token()
    print(f"""
1. Token for {name}. It is shown only once, put it into a password manager:

    {token}

2. Entry for ACCESS_TOKENS on the server. Several people are separated by commas:

    {name}:{hash_token(token)}
""")
    return 0


if __name__ == "__main__":
    sys.exit(main())
