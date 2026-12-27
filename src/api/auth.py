"""Login for every function that changes something or shows internal data.

Public are the fact-check (/api/v1/detect), the demo page, /health and reading
the compliance information. Everything else needs a personal token:

    Authorization: Bearer ts_...

On /docs, the "Authorize" button does the same.
"""
from typing import Annotated, Optional

from fastapi import Depends, HTTPException, Request
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from src.core.access import parse_access_tokens, person_for
from src.core.audit import AuditLog
from src.core.config import settings

audit_log = AuditLog()
_bearer = HTTPBearer(auto_error=False, description="Personal access token, starts with ts_")


async def require_person(
    request: Request,
    credentials: Annotated[Optional[HTTPAuthorizationCredentials], Depends(_bearer)],
) -> str:
    """Returns the name of the person who is calling, or refuses."""
    entries = parse_access_tokens(settings.access_tokens)
    if not entries:
        # Closed, not open: a forgotten setting must not unlock anything.
        raise HTTPException(status_code=503, detail="No access tokens are set up on this server.")
    person = person_for(credentials.credentials, entries) if credentials else None
    if person is None:
        raise HTTPException(status_code=401, detail="A valid personal access token is required.",
                            headers={"WWW-Authenticate": "Bearer"})
    if request.method not in ("GET", "HEAD"):
        audit_log.write({"type": "request", "person": person,
                         "method": request.method, "path": request.url.path})
    return person


# For functions that need the name: `async def approve(body: ..., person: Person)`
Person = Annotated[str, Depends(require_person)]
