from datetime import timedelta, timezone, datetime
from jose import jwt
from typing import Optional

SECRET_KEY = "09d25e094faa6ca2556c818166b7a9563b93f7099f6f0f4caa6cf63b88e8d3e7"
ALGORITHM = "HS256"

def create_access_token(user_data: dict, expires_delta: Optional[timedelta] = None):
    """
    Returns a JSON Web Token (JWT) for a particular user.

    Args:
        user_data (dict): Dictionary containing user data to encode in the JWT.
        expires_delta (timedelta): Optional duration of token's validity in minutes.
    
    Returns:
        str: JWT string.
    """
    if expires_delta:
        expire = datetime.now(timezone.utc) + expires_delta

    else:
        expire = datetime.now(timezone.utc) + timedelta(minutes=15)
    

    to_encode = user_data.copy()
    to_encode.update({"exp": expire})


    return jwt.encode(to_encode, key=SECRET_KEY, algorithm=ALGORITHM)