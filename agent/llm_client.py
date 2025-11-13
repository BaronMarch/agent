from typing import Dict, Any

IDENTITY_SAMPLE = [
    {
        "path": "backend/core/models.py",
        "content": """from __future__ import annotations

from datetime import datetime
import hashlib
from typing import List, Optional


class User:
    \"\"\"Minimal User aggregate for Identity context.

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
    \"\"\"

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
        \"\"\"Factory that hashes the provided password deterministically.\"\"\"
        salt = username.encode('utf-8')
        hashed = __import__('hashlib').sha256(salt + password.encode('utf-8')).hexdigest()
        return cls(id=id, username=username, email=email, hashed_password=hashed, roles=roles)

    def verify_password(self, password: str) -> bool:
        \"\"\"Verify password using the same deterministic scheme as create().\"\"\"
        salt = self.username.encode('utf-8')
        return __import__('hashlib').sha256(salt + password.encode('utf-8')).hexdigest() == self.hashed_password

    def to_dict(self) -> dict:
        \"\"\"Return a JSON-serializable representation for assertions in tests.\"\"\"
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'hashed_password': self.hashed_password,
            'roles': list(self.roles),
            'created_at': self.created_at.isoformat(),
        }
"""
    },
    {
        "path": "backend/core/tests/test_user_model.py",
        "content": """import pytest
from backend.core.models import User


def test_create_user_and_fields():
    u = User.create(1, 'alice', 'alice@example.com', 's3cr3t')
    assert u.id == 1
    assert u.username == 'alice'
    assert u.email == 'alice@example.com'
    assert u.roles == []


def test_verify_password_success_and_roles():
    u = User.create(2, 'bob', 'bob@example.com', 'password123', roles=['user'])
    assert u.verify_password('password123') is True
    assert u.roles == ['user']


def test_verify_password_failure_and_to_dict():
    u = User.create(3, 'carol', 'carol@example.com', 'pw')
    assert u.verify_password('wrong') is False
    d = u.to_dict()
    assert d['username'] == 'carol'
    assert 'created_at' in d
    assert isinstance(d['created_at'], str)
"""
    },
]


def call_llm(prompt: str, manifest: Dict[str, Any] = None) -> Dict[str, Any]:
    """
    Local deterministic stub for LLM calls.
    - If manifest indicates identity context, return sample files.
    - Replace this with real LLM client (OpenAI/Claude) in production.
    """
    name = (manifest or {}).get("name", "")
    if "identity" in name.lower():
        return {"files": IDENTITY_SAMPLE}
    return {"files": []}
