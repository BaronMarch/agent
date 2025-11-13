import pytest
from backend.core.domain.user import User


def test_create_user_and_fields():
    u = User.create(1, 'alice', 'alice@example.com', 's3cr3t')
    # basic field assertions
    assert u.id == 1
    assert u.username == 'alice'
    assert u.email == 'alice@example.com'
    # roles should default to empty list
    assert u.roles == []


def test_verify_password_success_and_roles():
    u = User.create(2, 'bob', 'bob@example.com', 'password123', roles=['user'])
    # correct password verifies
    assert u.verify_password('password123') is True
    # roles preserved
    assert u.roles == ['user']


def test_verify_password_failure_and_to_dict():
    u = User.create(3, 'carol', 'carol@example.com', 'pw')
    # wrong password fails
    assert u.verify_password('wrong') is False
    # to_dict contains expected keys and serializable created_at
    d = u.to_dict()
    assert d['username'] == 'carol'
    assert 'created_at' in d
    assert isinstance(d['created_at'], str)
