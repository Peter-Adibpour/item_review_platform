"""Application exceptions raised by the service layer."""

class UserNotFoundError(Exception):
    """The requested User does not exist."""

class ItemNotFoundError(Exception):
    """The requested Item does not exist."""

class ReviewNotFoundError(Exception):
    """The requested Review does not exist."""

class DailyLimitExceededError(Exception):
    """A user has exceeded their daily limit for an action."""