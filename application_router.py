import time

from fastapi import HTTPException, Depends, Request,status
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import FileResponse

from fastapi import File, UploadFile, Body
import aiofiles
from typing import List

from pathlib import Path

from fastapi import APIRouter
from pymongo import MongoClient

from models.user import *

from oauth import get_current_user

from PIL import Image

from pymongo.collection import Collection
from pymongo import TEXT

from services.users import User as UserService
from services.mangofile import MangoFile as MangoFileService
from services.conversations import Conversations as ConversationsService

router = APIRouter(
    prefix="/api"
)

# from pymongo import MongoClient
# mongodb_uri = 'mongodb://localhost:27017'
# client = MongoClient(mongodb_uri)
# db = client["mangodocdb"]

@router.get("/")
async def read_root(current_user:User = Depends(get_current_user)):
	# print(current_user)
	return {"data":"Hello OWrld"}

@router.post('/register')
async def create_user(request:User):
    response_message = UserService.register(request)
    return response_message

@router.post('/login')
async def login(request:OAuth2PasswordRequestForm = Depends()):
    response_message = UserService.login(request)
    return response_message

@router.post('/apikey')
async def update_api_key(request:Request, current_user:User = Depends(get_current_user)):
    response_message = await UserService.update_api_key(request, current_user)
    return response_message

@router.post('/defaultapikey')
def update_default_api_key(current_user:User = Depends(get_current_user)):
    response_message = UserService.update_default_api_key(current_user)
    return response_message

@router.post('/user')
async def login(current_user:User = Depends(get_current_user)):
    response_message = UserService.get_user(current_user)
    return response_message

@router.post("/upload-files")
async def create_upload_files(current_user:User = Depends(get_current_user), files: List[UploadFile] = File(...)):
    response_message = await MangoFileService.upload_file(current_user, files)
    return response_message

@router.post("/getfiles")
async def get_files(current_user:User = Depends(get_current_user)):
    response_message = MangoFileService.get_files(current_user)
    return response_message

@router.delete("/deletefile/{file_id}")
async def get_image(file_id, current_user:User = Depends(get_current_user)):
    response_message = MangoFileService.delete_file(current_user, file_id)
    return response_message

@router.get("/getallimages/{file_id}")
def get_image(file_id, current_user:User = Depends(get_current_user)):
    response_message = MangoFileService.get_images(file_id)
    return response_message

@router.get("/getmyimages/{file_id}/")
def get_image(file_id, pgrange: str, current_user:User = Depends(get_current_user)):
    response_message = MangoFileService.get_my_images(file_id, pgrange)
    return response_message

@router.get("/getimage/{file_id}/{page_num}")
async def get_image(file_id, page_num):
    response_message = MangoFileService.get_image(file_id, page_num)
    return response_message

@router.post("/converse")
async def getassistance(request: Request, current_user:User = Depends(get_current_user)):
    response_message = await ConversationsService.getassistance(request, current_user)
    return response_message

@router.post("/conversations")
async def getallconversations(current_user:User = Depends(get_current_user)):
    response_message = ConversationsService.getallconversations(current_user)
    return response_message

@router.post("/conversations/{file_id}")
async def getconversations(file_id, current_user:User = Depends(get_current_user)):
    response_message = ConversationsService.getconversations(file_id, current_user)
    return response_message

@router.post("/savestandardfields")
async def savestandardfields(request: Request, current_user:User = Depends(get_current_user)):
    response_message = await ConversationsService.savestandardfields(request, current_user)
    return response_message

@router.post("/getstandardfields")
async def getstandardfields(request: Request, current_user:User = Depends(get_current_user), ):
    response_message = ConversationsService.getstandardfields(current_user)
    return response_message

@router.delete("/deletestandardfields/{field_id}")      # not working
async def deletestandardfields(field_id, current_user:User = Depends(get_current_user)):
    response_message = ConversationsService.deletestandardfields(current_user, field_id)
    return response_message

@router.post("/editstandardfield/{field_id}")
async def editstandardoutput(field_id, request: Request, current_user:User = Depends(get_current_user), ):
    response_message = await ConversationsService.editstandardoutput(request, field_id)
    return response_message

@router.post("/savestandardoutput")
def savestandardoutput(request: dict = Body(...), current_user:User = Depends(get_current_user)):
    response_message = ConversationsService.save_standard_output(request, current_user)
    return response_message

@router.post("/getstandardoutput")
async def getstandardoutput(request: Request, current_user:User = Depends(get_current_user)):
    response_message = await ConversationsService.getstandardoutput(request)    # await added by shailendra
    return response_message
