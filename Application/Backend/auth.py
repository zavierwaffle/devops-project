from __future__ import annotations

from datetime import datetime, timedelta, timezone
from typing import Any, Optional

from jose import JWTError, jwt  # type: ignore[import-untyped]
import bcrypt
from fastapi import Depends, HTTPException, status
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from database import get_db
from models import User

SECRET_KEY: str = "super-secret-key"
ALGORITHM: str = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES: int = 60

oauth2_scheme: OAuth2PasswordBearer = OAuth2PasswordBearer(tokenUrl = "/auth/login")

def verify_password(plain_password: str, hashed_password: str) -> bool:
	return bcrypt.checkpw(
		plain_password.encode("utf-8"),
		hashed_password.encode("utf-8"),
	)

def get_password_hash(password: str) -> str:
	return bcrypt.hashpw(
		password.encode("utf-8"),
		bcrypt.gensalt(),
	).decode("utf-8")

def create_access_token(data: dict[str, object]) -> str:
	to_encode: dict[str, object] = data.copy()
	expire: datetime = datetime.now(timezone.utc) + timedelta(minutes = ACCESS_TOKEN_EXPIRE_MINUTES)
	to_encode.update({"exp": expire})
	result: str = jwt.encode(to_encode, SECRET_KEY, algorithm = ALGORITHM)  # type: ignore[return-value]
	return result

def get_current_user(
	token: str = Depends(oauth2_scheme),
	db: Session = Depends(get_db),
) -> User:
	credentials_exception = HTTPException(
		status_code = status.HTTP_401_UNAUTHORIZED,
		detail = "Could not validate credentials",
	)
	try:
		payload: dict[str, Any] = jwt.decode(token, SECRET_KEY, algorithms = [ALGORITHM])
		username: str | None = payload.get("sub", None)  # type: ignore[assignment]
		if username is None:
			raise credentials_exception
	except JWTError:
		raise credentials_exception

	user: Optional[User] = db.query(User).filter(User.username == username).first()
	if user is None:
		raise credentials_exception
	return user

def check_teacher(db: Session, user: User) -> None:
	if user.role != "teacher":
		raise HTTPException(status_code = 403, detail = "Teachers only")
