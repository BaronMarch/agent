from __future__ import annotations

from datetime import datetime, timezone
import hashlib
from typing import List, Optional


class User:
    """Domain-level User aggregate (timezone-aware).

    Fields: id, username, email, hashed_password, roles, created_at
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
        self.created_at = created_at or datetime.now(timezone.utc)

    @classmethod
    def create(cls, id: int, username: str, email: str, password: str, roles: Optional[List[str]] = None) -> 'User':
        salt = username.encode('utf-8')
        hashed = hashlib.sha256(salt + password.encode('utf-8')).hexdigest()
        return cls(id=id, username=username, email=email, hashed_password=hashed, roles=roles)

    def verify_password(self, password: str) -> bool:
        salt = self.username.encode('utf-8')
        return hashlib.sha256(salt + password.encode('utf-8')).hexdigest() == self.hashed_password

    def to_dict(self) -> dict:
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'hashed_password': self.hashed_password,
            'roles': list(self.roles),
            'created_at': self.created_at.isoformat(),
        }
