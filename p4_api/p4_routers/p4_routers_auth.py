from fastapi import APIRouter, Depends, status, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session
from p4_dbs import p4_api_db
from p4_api import p4_hashing, p4_JWT, p4_schemas
from p4_src.p4_utils.p4_logger import setup_logger
from datetime import timedelta

logger = setup_logger("p4_routers_auth")

auth_router = APIRouter(
    tags=["Authentication"]
)

@auth_router.post("/user_login", status_code=status.HTTP_200_OK)
def user_login(login_request: OAuth2PasswordRequestForm = Depends(), db_session: Session = Depends(p4_api_db.get_session)):
    existing_user = db_session.query(p4_api_db.UserData).filter(p4_api_db.UserData.user_email == login_request.username).first()

    if existing_user is None:
        logger.error(f"User '{login_request.username}' not found.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"User '{login_request.username}' not found."
        )
    
    if not p4_hashing.Hash.verify_pw(login_request.password, existing_user.password):
        logger.error(f"Invalid password for '{login_request.username}'.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=f"Invalid password for '{login_request.username}'."
        )
    
    access_token = p4_JWT.create_access_token(
        user_data={"sub": existing_user.user_email},
        expires_delta=timedelta(minutes=20)
    )

    return p4_schemas.Token(
        access_token=access_token,
        token_type="bearer"
    )