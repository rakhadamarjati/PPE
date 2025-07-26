from fastapi import status, HTTPException, Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session
from jose import jwt, JWTError
from p4_src.p4_utils.p4_logger import setup_logger
from p4_dbs import p4_api_db
from p4_api import p4_JWT

OAuth2_scheme = OAuth2PasswordBearer(tokenUrl="/user_login")
logger = setup_logger("p4_OAuth2")

def get_current_user(access_token: str = Depends(OAuth2_scheme), db_session: Session = Depends(p4_api_db.get_session)):
    try:
        payload = jwt.decode(token=access_token, key=p4_JWT.SECRET_KEY, algorithms=p4_JWT.ALGORITHM)
        user_email: str = payload.get("sub")

        if user_email is None:
            logger.error(f"Invalid token, 'sub' missing.")
            db_session.rollback()
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail=f"Invalid token, 'sub' missing.",
                headers={"WWW-Authenticate": "Bearer"}
            )
        
        existing_user = db_session.query(p4_api_db.UserData).filter(p4_api_db.UserData.user_email == user_email).first()
        if existing_user is None:
            logger.error(f"User '{user_email}' not found.")
            db_session.rollback()
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"User '{user_email}' not_found."
            )
        
        return existing_user
    
    except JWTError as e:
        logger.error(f"JWT decoding error:\n{e}")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"JWT decoding error:\n{e}",
            headers={"WWW-Authenticate": "Bearer"}
        )
    
    except Exception as e:
        logger.error(f"Unexpected error occurred:\n{e}")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Unexpected error occurred:\n{e}"
        )