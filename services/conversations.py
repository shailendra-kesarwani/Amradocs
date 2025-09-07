from datetime import timezone
import datetime
import time
import os
from thefuzz import fuzz

from pymongo import MongoClient
from models.conversations import *
from models.prompts import *
from utils.conversationutils import *
from bson.objectid import ObjectId
from pymongo.collection import Collection
from pymongo import TEXT
from bson.json_util import dumps, loads
from fastapi.responses import JSONResponse
from services.encode import Encode

import openai
def set_openai_key(current_user):
    user = db["users"].find_one({"username":current_user})
    openai.api_key = Encode.decode(user['api_key'])
    # print(f"openai.api_key: {openai.api_key}")
    
mongodb_uri = 'mongodb://localhost:27017'
client = MongoClient(mongodb_uri)
db = client["mangodocdb"]

def get_initial_words(string, n):
    words = string.split()
    word_count = len(words)

    if n <= word_count:
        initial_words = words[:n]
        initial_words_string = " ".join(initial_words)
        return initial_words_string
    else:
        return string

def convertmongotodict():
    pass

def check_collection_indexes(db: MongoClient, collection_name: str, index_name: str) -> bool:
    coll: Collection = db[collection_name]
    indexes: dict = coll.index_information()
    
    # assume false
    found = False
    # get length of the index name for substring
    l = len(index_name)
    for k in indexes.keys():
        # Substring the keys and check for match
        if k[:l] == index_name:
            found = True
            break
        else:
            found = False
    return found

if check_collection_indexes(db, "file_page_info", "text") == False:
    db["file_page_info"].create_index([('text', TEXT)], default_language='english')

class Conversations:

    @staticmethod
    async def getassistance(request, current_user):
        import re
        user = db["users"].find_one({"username":current_user})
        user_id = str(user["_id"])

        llm_id = "gpt-3.5-turbo"

        conversation_collection = db["conversations"]
        request_json = await request.json()
        message = request_json["message"]
        file_id = request_json["file_id"]
        isnewconversation = request_json["isnewconversation"]
        all_conversations_openai = []
        file_page_info_results = db["file_page_info"].find({"$text": { "$search": message }, "file_id": file_id})
        all_text = ""

        conversations = conversation_collection.find_one({"file_id": file_id}, {"_id": 0})

        for each_image in file_page_info_results:
            all_text = all_text + each_image["text"]
        if conversations is None:
            all_conversations_openai = []
            
        else:
            for each_conversation in conversations:
                # print("hello 12345567")
                # print(each_conversation)
                # print(type(each_conversation))
                if type(each_conversation) == str:
                    continue
                dict_needed = Conversation(**each_conversation)
                all_conversations_openai.append({"role": dict_needed["sender_role"], "content": dict_needed["content"]})
        
        all_text_str = re.sub(' +', ' ', all_text)
        all_conversations_openai.append({"role": "user", "content": get_initial_words(all_text_str, 2500) + "\n\n\n" + message})

        # Getting the current date
        # and time
        dt = datetime.datetime.now(timezone.utc)
        
        utc_time = dt.replace(tzinfo=timezone.utc)
        utc_timestamp = utc_time.timestamp()
        
        # print(utc_timestamp)
        if conversations is None:
            message = Message(sender=user_id, sender_role="user", content=message, metadata={}, timestamp=str(utc_timestamp))
            conversation = Conversation(conversation_id="", user_id=user_id, llm_id=llm_id, messages=[message], file_id=file_id)
            conversation_collection.insert_one(conversation.dict())
        else:
            message = Message(sender=user_id, sender_role="user", content=message, metadata={}, timestamp=str(utc_timestamp))
            conversation_collection.update_one({'file_id': file_id}, {'$push': {'messages': message.dict()}})
            isnewconversation = False
        
        set_openai_key(current_user)
        # chat_completion = openai.ChatCompletion.create(model="gpt-3.5-turbo-16k", messages=all_conversations_openai)
        try:
            chat_completion = openaiapi(openai, "gpt-3.5-turbo-16k", all_conversations_openai)
        except Exception as e:
            print(e)
            response = {"msg":"Incorrect openai api key"}
            return response
        
        assistant_chat_json = chat_completion.to_dict_recursive()

        for each_choice in assistant_chat_json["choices"]:
            message = Message(sender=user_id, sender_role="assistant", content=each_choice["message"]["content"], metadata=assistant_chat_json, timestamp=str(utc_timestamp))
            conversation_collection.update_one({'file_id': file_id}, {'$push': {'messages': message.dict()}})

        if isnewconversation == True:
            return conversation.dict()
        return message.dict()
    
    @staticmethod
    def getallconversations(current_user):
        user = db["users"].find_one({"username":current_user})
        user_id = str(user["_id"])

        conversation_collection = db["conversations"].find({"user_id": user_id})
        response_conversations = []
        for each_conversation in conversation_collection:
            conersation_data = Conversation(**each_conversation)
            response_conversations.append(conersation_data)
        
        return response_conversations
    
    @staticmethod
    def getconversations(file_id, current_user):
        user = db["users"].find_one({"username":current_user})
        user_id = str(user["_id"])
        conersation_data = {}

        conversation_collection = db["conversations"].find_one({"file_id": file_id})
        if conversation_collection:
            conersation_data = Conversation(**conversation_collection)
            return conersation_data.dict()
        
        return conersation_data
    
    @staticmethod
    async def savestandardfields(request, current_user):
        user = db["users"].find_one({"username":current_user})
        user_id = str(user["_id"])
        
        request_json = await request.json()

        document_type = request_json["document_type"]
        request_json["user_id"] = user_id
        fields_info = db["fields_info"].find_one({"user_id": user_id, "document_type": document_type}, {"_id": 0})
        if fields_info:
            return fields_info

        fields_info = db["fields_info"].insert_one(request_json)
        fields_info = db["fields_info"].find_one({"user_id": user_id}, {"_id": 0})

        return fields_info
    
    @staticmethod
    def getstandardfields(current_user):
        user = db["users"].find_one({"username":current_user})
        user_id = str(user["_id"])
        
        all_fields_info = []
        fields_info = db["fields_info"].find({"user_id": user_id})
        for each_field_info in fields_info:
            each_field_info["id"] = each_field_info["_id"]
            all_fields_info.append(StandardField(**each_field_info).dict())

        # print(all_fields_info)
        # Return the JSON string as a FastAPI response
        return all_fields_info
    
    @staticmethod
    def deletestandardfields(current_user, field_id):
        user = db["users"].find_one({"username":current_user})
        user_id = str(user["_id"])
        deleted_field = db["fields_info"].delete_one({"_id": ObjectId(field_id), "user_id": user_id})
        # print(deleted_field)
        return {"status": "complete", "message": "Field Deleted", "file_id": field_id}

    @staticmethod
    async def editstandardoutput(request, field_id):
        request_json = await request.json()
        # request_json["id"] = 
        standard_field = StandardField(**request_json)
        fields_info = db["fields_info"].update_one({"_id": ObjectId(field_id)}, {"$set": {"document_type": standard_field.document_type, "fields": standard_field.fields}})
        return request_json

    @staticmethod
    def get_document_class(user_id, file_id, current_user):
        fields_info_all = db["fields_info"].find({"user_id": user_id})
        all_classes = []
        for each_field_info in fields_info_all:
            all_classes.append(each_field_info["document_type"])
        
        file_page_info_results = db["file_page_info"].find({"file_id": file_id, "page_num": {"$in": [1, 2, 3]}})
        all_text = ""

        for each_image in file_page_info_results:
            all_text = all_text + each_image["text"]
        
        all_text = all_text + "\n what is the closest classification of above document as one of these classes " + ", ".join(all_classes) + "Please dont explain the answer. Give answer as only the classification. "
        # print(all_text)
        prompt_openai = [{"role": "user", "content": all_text}]
        # prompt_openai.append({"role": "user", "content": get_initial_words(all_text, 1000) + "\n\n\n" + prompt})
        set_openai_key(current_user)
        # chat_completion = openai.ChatCompletion.create(model="gpt-3.5-turbo-16k", messages= prompt_openai)
        chat_completion = openaiapi(openai, "gpt-3.5-turbo-16k", prompt_openai)
        assistant_chat_json = chat_completion.to_dict_recursive()
        # print(f"assistant_chat_json: {assistant_chat_json}")
        document_type_found = None
        max_score = -1
        for each_class in all_classes:
            score = fuzz.partial_ratio(each_class, assistant_chat_json["choices"][0]["message"]["content"])
            if score > 50 and score > max_score:
                document_type_found = each_class
                max_score = score

        return document_type_found
    
    @staticmethod
    def save_standard_output(request, current_user):
        user = db["users"].find_one({"username":current_user})
        user_id = str(user["_id"])
        
        request_json = request
        # print(type(request_json))

        file_id = request_json["file_id"]
        
        fields_output = db["fields_output"].find_one({"file_id": file_id}, {"_id": 0})
        have_list = True if fields_output and len(list(fields_output)) else False

        if have_list:
            return fields_output

        document_class = Conversations.get_document_class(user_id, file_id, current_user)

        fields_output = []
        all_conversations_openai = []
        # print(f"document_class: {document_class}")
        
        if document_class == None:
            return []
        
        fields_info = db["fields_info"].find_one({"user_id": user_id, "document_type": document_class})

        for each_fields in fields_info["fields"]:
            
            prompt = each_fields["prompt"]
            file_page_info_results = db["file_page_info"].find({"$text": { "$search": prompt }, "file_id": file_id})
            all_text = ""
            for each_image in file_page_info_results:
                all_text = all_text + each_image["text"]
            all_conversations_openai = [{"role": "user", "content": get_initial_words(all_text, 2500) + "\n\n\n" + prompt}]
            set_openai_key(current_user)
            chat_completion = openaiapi(openai, "gpt-3.5-turbo", all_conversations_openai) #openai.ChatCompletion.create(model="gpt-3.5-turbo", messages= all_conversations_openai)
            assistant_chat_json = chat_completion.to_dict_recursive()
            # print(assistant_chat_json)
            fields_output.append({"field_name": each_fields["field_name"], "field_output": assistant_chat_json})
            time.sleep(25)

        # for each_field in fields:
        fields_info = db["fields_output"].insert_one({"fields_output": fields_output, "user_id": user_id, "file_id": file_id, "document_class": document_class})
        fields_info = db["fields_output"].find_one({"file_id": file_id}, {"_id": 0})

        return fields_info
    
    @staticmethod
    async def getstandardoutput(request):
        request_json = await request.json()    # await added by shailendra
        # print(type(request_json))
        file_id = request_json["file_id"]
        fields_output_results = db["fields_output"].find({"file_id": file_id}, {"_id": 0})
        response_file_page_info_results = []
        for each_field_output in fields_output_results:
            response_file_page_info_results.append(each_field_output)
        return response_file_page_info_results
