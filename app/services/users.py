from sqlalchemy.orm import Session

from app.exceptions import UserNotFoundError
from app.models.user import User
from app.repositories.users import UserRepository
from app.schemas.users import UserCreate

class UserService:
    """Coordinate User rules, repositories, and transactions."""

    def __init__(self, session: Session):
        self.session = session
        self.user_repository = UserRepository(session)

    def get_user(self, user_id: int) -> User:
        user = self.user_repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundError
        return user

    def create_user(self, data: UserCreate) -> User:
        # Note: In a production application, hash the password here using a library like Passlib. 
        # We are passing it directly for this structural baseline.
        try:
            user = self.user_repository.create(
                user_name=data.user_name,
                user_email=data.user_email,
                password_hash=data.password 
            )
            self.session.commit()
            self.session.refresh(user)
            return user
        except Exception:
            self.session.rollback()
            raise