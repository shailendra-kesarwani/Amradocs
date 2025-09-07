from hashing import Hash
from fastapi import HTTPException, status
from services.encode import Encode
import os
from pymongo import MongoClient

from jwttoken import create_access_token

mongodb_uri = 'mongodb://localhost:27017'
client = MongoClient(mongodb_uri)
db = client["mangodocdb"]

class User:
    
    @staticmethod
    def register(request):
        hashed_pass = Hash.bcrypt(request.password)
        user_object = dict(request)
        user_object["password"] = hashed_pass
        user_object["api_key"] = Encode.encode("")
        user_object["users_key"] = False
        user_id = db["users"].insert_one(user_object)
        # print(user)
        return {"message": "User Created Successfully"}
    
    def login(request):
        user = db["users"].find_one({"username":request.username})#, "isauthorized": True, "isverified": True})
        if not user:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail = f'No user found with this {request.username} username')
        if not Hash.verify(user["password"],request.password):
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail = f'Wrong Username or password')
        access_token = create_access_token(data={"sub": user["username"] })
        return {"access_token": access_token, "token_type": "bearer"}

    async def update_api_key(request, current_user):
        ''' updates api key as provided by user '''
        request = await request.json()
        db["users"].update_one({"username":current_user}, {'$set': {"api_key": Encode.encode(request['api_key']), "users_key":True}})
        return {"status": "api key updated successfully"}
    
    def update_default_api_key(current_user):
        db["users"].find_one({"username":current_user})
        db["users"].update_one({"username":current_user}, {'$set': {"api_key": Encode.encode(os.getenv("OPENAI_API_KEY")), "users_key":True}})
        return {"status": "default api key updated successfully"}
    
    def get_user(current_user):
        user = db["users"].find_one({"username":current_user}, {"_id": 0, "password": 0})
        return user