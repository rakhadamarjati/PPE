from fastapi import FastAPI, status
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
from p4_api.p4_api_config.p4_api_config_loader import CONFIG
from p4_api.p4_routers import p4_routers_pped, p4_routers_users, p4_routers_auth

pped_app = FastAPI()

pped_app.mount("/tables", StaticFiles(directory=CONFIG["paths"]["p4_html_files_dir"]), name="tables")

pped_app.include_router(p4_routers_pped.pped_router)
pped_app.include_router(p4_routers_users.users_router)
pped_app.include_router(p4_routers_auth.auth_router)


@pped_app.get("/", status_code=status.HTTP_200_OK, tags=["Home"], response_class=JSONResponse)
def home():
    return {"welcome_message": "Welcome to PPE Detection!"}