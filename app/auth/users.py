import os
from dataclasses import dataclass
from enum import Enum

class Role(str, Enum):
    MEMBER = "member"
    ADMIN = "admin"

@dataclass(frozen=True)
class AuthenticatedUser:
    user_id: int  # Maps to users.user_id in the database
    username: str
    role: Role

DEFAULT_MEMBER_TOKEN = "member-demo-token"
DEFAULT_ADMIN_TOKEN = "admin-demo-token"

def demo_token_for(role: Role) -> str:
    if role is Role.MEMBER:
        return os.getenv("DEMO_MEMBER_TOKEN", DEFAULT_MEMBER_TOKEN)
    return os.getenv("DEMO_ADMIN_TOKEN", DEFAULT_ADMIN_TOKEN)

def get_user_for_token(token: str) -> AuthenticatedUser | None:
    member_token = demo_token_for(Role.MEMBER)
    admin_token = demo_token_for(Role.ADMIN)

    if member_token and token == member_token:
        return AuthenticatedUser(user_id=1, username="member", role=Role.MEMBER)
    if admin_token and token == admin_token:
        return AuthenticatedUser(user_id=2, username="admin", role=Role.ADMIN)
    return None