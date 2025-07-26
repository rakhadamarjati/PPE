from fastapi import APIRouter, status, Depends, HTTPException
from fastapi.responses import JSONResponse
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from p4_dbs import p4_api_db
from p4_api import p4_schemas, p4_hashing, p4_OAuth2
from p4_src.p4_utils.p4_logger import setup_logger
from p4_api.p4_api_config import p4_api_config_loader
import pandas as pd
import os

users_router = APIRouter(
    tags=["Users"]
)

logger = setup_logger("p4_routers_users")

@users_router.post("/make_user", status_code=status.HTTP_201_CREATED, response_class=JSONResponse)
def make_user(user_request: p4_schemas.UserRequest, db_session: Session = Depends(p4_api_db.get_session)):
    existing_user = db_session.query(p4_api_db.UserData).filter(p4_api_db.UserData.user_email == user_request.user_email).first()

    if existing_user is not None:
        logger.error(f"User with email '{user_request.user_email}' already exists.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"User with email '{user_request.user_email}'already exists."
        )
    
    new_user = p4_api_db.UserData(
        user_email=user_request.user_email,
        username=user_request.username,
        password=p4_hashing.Hash.create_pw_hash(user_request.password)
    )
    db_session.add(new_user)
    db_session.commit()
    logger.info(f"User '{user_request.username}' created successfully.")

    return {"confirmation": f"User '{user_request.username}' created successfully."}


@users_router.get("/all_users", status_code=status.HTTP_200_OK, response_class=JSONResponse)
def all_users(db_session: Session = Depends(p4_api_db.get_session),
              get_current_user: p4_api_db.UserData = Depends(p4_OAuth2.get_current_user)):
    jinja_templates = Jinja2Templates(directory=p4_api_config_loader.CONFIG["paths"]["p4_jinja_templates_dir"])
    
    existing_users = db_session.query(p4_api_db.UserData).all()
    if existing_users is not None:
        all_users_html = pd.DataFrame(
            [user.__dict__ for user in existing_users]
        ).drop(columns=["_sa_instance_state", "password"]).to_html(index=False, escape=False)

        rendered_html = jinja_templates.get_template("p4_users_template.html").render(all_users_html=all_users_html)
    
    else:
        rendered_html = jinja_templates.get_template("p4_users_template.html").render(
            all_users_html="<h3><i>No users have been created yet.</i></h3>"
        )
    
    with open(os.path.join(p4_api_config_loader.CONFIG["paths"]["p4_html_files_dir"], "p4_users.html"), 'w', encoding="utf-8") as file:
        file.write(rendered_html)
    logger.info(f"All user data written successfully to HTML file, total {len(existing_users)} users found.")

    return {"all_users": "localhost:8000/tables/p4_users.html"}


@users_router.post("/get_user", status_code=status.HTTP_200_OK, response_class=JSONResponse)
def get_user(user_email: p4_schemas.UserEmailRequest,
             db_session: Session = Depends(p4_api_db.get_session),
             get_current_user: p4_api_db.UserData = Depends(p4_OAuth2.get_current_user)):
    jinja_templates = Jinja2Templates(directory=p4_api_config_loader.CONFIG["paths"]["p4_jinja_templates_dir"])

    existing_user = db_session.query(p4_api_db.UserData).filter(p4_api_db.UserData.user_email == user_email.user_email).first()
    if existing_user is None:
        logger.error(f"No user found with email '{user_email.user_email}'.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No user found with email '{user_email.user_email}'."
        )
    
    if existing_user.fine_tune:
        logger.info(f"User '{existing_user.username}' has done {len(existing_user.fine_tune)} fine-tuning runs.")
        user_runs_html = pd.DataFrame(
            [run.__dict__ for run in existing_user.fine_tune]
        ).drop(columns=["_sa_instance_state", "user_email"]).to_html(index=False, escape=False)

    else:
        logger.info(f"User '{existing_user.username}' has not done any fine-tuning runs yet.")
        user_runs_html = f"<h3><i>User '{existing_user.username}' has not done any fine-tuning yet.</i><h3>"
    
    rendered_html = jinja_templates.get_template("p4_user_template.html").render(
        username=existing_user.username,
        user_email=existing_user.user_email,
        user_runs_html=user_runs_html
    )

    with open(os.path.join(p4_api_config_loader.CONFIG["paths"]["p4_html_files_dir"], "p4_user.html"), 'w', encoding="utf-8") as file:
        file.write(rendered_html)
    logger.info(f"Details of user '{existing_user.username}' retrieved and written successfully to HTML file.")

    return {"user_details": "localhost:8000/tables/p4_user.html"}


@users_router.put("/update_user", status_code=status.HTTP_202_ACCEPTED, response_class=JSONResponse)
def update_user(update_request: p4_schemas.UserUpdateRequest,
                db_session: Session = Depends(p4_api_db.get_session),
                get_current_user: p4_api_db.UserData = Depends(p4_OAuth2.get_current_user)):
    existing_user = db_session.query(p4_api_db.UserData).filter(p4_api_db.UserData.user_email == update_request.old_email).first()
    if not existing_user:
        logger.error(f"No user found with email '{update_request.old_email}'.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No user found with email '{update_request.old_email}'."
        )
    
    duplicate_user = db_session.query(p4_api_db.UserData).filter(p4_api_db.UserData.user_email == update_request.new_email).first()
    if duplicate_user:
        logger.error(f"Existing user found with email '{update_request.new_email}'.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Existing user found with email '{update_request.new_email}'."
        )
    
    existing_user.user_email = update_request.new_email
    existing_user.username = update_request.new_username
    existing_user.password = p4_hashing.Hash.create_pw_hash(update_request.new_password)
    
    db_session.commit()
    logger.info(f"User '{update_request.old_email}' updated successfully.")

    return {"confirmation": f"User '{update_request.old_email}' updated successfully."}


@users_router.delete("/delete_user", status_code=status.HTTP_204_NO_CONTENT, response_class=JSONResponse)
def delete_user(user_email: p4_schemas.UserEmailRequest,
                db_session: Session = Depends(p4_api_db.get_session),
                get_current_user: p4_api_db.UserData = Depends(p4_OAuth2.get_current_user)):
    if user_email.user_email == get_current_user.user_email:
        logger.error(f"Cannot delete logged in user '{get_current_user.user_email}'.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Cannot delete logged in user '{get_current_user.user_email}'."
        )
    
    existing_user = db_session.query(p4_api_db.UserData).filter(p4_api_db.UserData.user_email == user_email.user_email).first()
    if not existing_user:
        logger.error(f"No user found with email '{user_email.user_email}'.")
        db_session.rollback()
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"No user found with email '{user_email.user_email}'."
        )
    
    if existing_user.fine_tune:
        for run in existing_user.fine_tune:
            run.user_email = "non_existent"
    
    db_session.delete(existing_user)
    db_session.commit()
    logger.info(f"User '{user_email.user_email}' has been deleted successfully.")