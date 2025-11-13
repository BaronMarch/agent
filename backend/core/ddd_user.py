from __future__ import annotations

from datetime import datetime
import hashlib
from typing import List, Optional


class User:
    """Minimal User aggregate for Identity context (non-destructive file).

    Fields:
      - id: int
      - username: str
      - email: str
      - hashed_password: str (hex digest)
      - roles: List[str]
      - created_at: datetime

    Notes:
      - Password hashing here is intentionally simple and deterministic for tests
        (sha256(username + password)). Do NOT use this in production.
    """

    def __init__(
        self,
        id: int,
        username: str,
        email: str,
        hashed_password: str,
        roles: Optional[List[str]] = None,
        created_at: Optional[datetime] = None,
    ) -> None:
        self.id = id
        self.username = username
        self.email = email
        self.hashed_password = hashed_password
        self.roles = roles or []
        self.created_at = created_at or datetime.utcnow()

    @classmethod
    def create(cls, id: int, username: str, email: str, password: str, roles: Optional[List[str]] = None) -> 'User':
        """Factory that hashes the provided password deterministically."""
        salt = username.encode('utf-8')
        hashed = hashlib.sha256(salt + password.encode('utf-8')).hexdigest()
        return cls(id=id, username=username, email=email, hashed_password=hashed, roles=roles)

    def verify_password(self, password: str) -> bool:
        """Verify password using the same deterministic scheme as create()."""
        salt = self.username.encode('utf-8')
        return hashlib.sha256(salt + password.encode('utf-8')).hexdigest() == self.hashed_password

    def to_dict(self) -> dict:
        """Return a JSON-serializable representation for assertions in tests."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'hashed_password': self.hashed_password,
            'roles': list(self.roles),
            'created_at': self.created_at.isoformat(),
        }
