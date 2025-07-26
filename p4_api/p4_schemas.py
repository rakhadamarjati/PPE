from pydantic import BaseModel

class FineTuningRequest(BaseModel):
    model_name: str
    epochs: int
    device: str
    imgsz: int
    patience: int
    run_name: str
    user_email: str

class RunRequest(BaseModel):
    run_name: str

class UserRequest(BaseModel):
    user_email: str
    password: str
    username: str

class UserEmailRequest(BaseModel):
    user_email: str

class UserUpdateRequest(BaseModel):
    new_email: str
    old_email: str
    new_password: str
    new_username: str

class Token(BaseModel):
    access_token: str
    token_type: str