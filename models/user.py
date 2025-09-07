from pydantic import BaseModel
from typing import Optional
# from hashing import Hash
# import os
from dotenv import load_dotenv
load_dotenv()

class User(BaseModel):
    username: str
    company: str
    password: str
    email: str
    api_key: Optional[str]
    users_key: Optional[bool]
    
class Login(BaseModel):
	username: str
	password: str
class Token(BaseModel):
    access_token: str
    token_type: str
class TokenData(BaseModel):
    username: Optional[str] = None

class FileInfo(BaseModel):
    filename: str
    file_id: str