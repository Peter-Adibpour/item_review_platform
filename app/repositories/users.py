from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.user import User

class UserRepository:
    """Read and write User rows through one SQLAlchemy session."""

    def __init__(self, session: Session):
        self.session = session

    def get_by_id(self, user_id: int) -> User | None:
        return self.session.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        statement = select(User).where(User.user_email == email)
        return self.session.scalar(statement)

    def create(self, user_name: str, user_email: str, password_hash: str) -> User:
        user = User(user_name=user_name, user_email=user_email, password_hash=password_hash)
        self.session.add(user)
        self.session.flush()
        return user