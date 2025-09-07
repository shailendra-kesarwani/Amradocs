import os
import uuid
import copy
import aiofiles
import fitz
import base64
import multiprocessing
import asyncio

from pymongo import MongoClient

file_path = "/home/manish/files/"
# file_path = "/Users/manish/MangoDoc/code/uploadeddocuments/"

mongodb_uri = 'mongodb://localhost:27017'
client = MongoClient(mongodb_uri)
db = client["mangodocdb"]

def process_file_image(file_image):
    with open(file_image["image_path"], mode='rb') as handle:
        base64image = handle.read()
        return base64.b64encode(base64image)

class MangoFile():

    @staticmethod
    async def upload_file(current_user, files):

        user = db["users"].find_one({"username":current_user})
        user_id = str(user["_id"])

        user_folder = file_path + user_id

        # if Path(file_path + current_user).is_dir() is False:
        if not os.path.exists(user_folder):
            os.makedirs(user_folder)

        response_file_information = []
        collection = db["files"]
        for file in files:
            
            destination_file_path = user_folder + "/" + file.filename #output file path
            # print(destination_file_path)
            async with aiofiles.open(destination_file_path, 'wb') as out_file:
                while content := await file.read(2048):  # async read file chunk
                    await out_file.write(content)  # async write file chunk

            file_id = str(uuid.uuid4())
            file_json_info = {"filename": file.filename, "file_id": file_id, "file_path": str(destination_file_path), "user_id": user_id}

            # Insert the file information into the MongoDB collection
            collection.insert_one(copy.deepcopy(file_json_info))
            response_file_information.append(copy.deepcopy(file_json_info))
            if not os.path.exists(user_folder + "/" + file_id):
                os.makedirs(user_folder + "/" + file_id)
        
        # print(response_file_information)
        index_collection = db["file_page_info"]

        for each_file in response_file_information:
            full_file_path = each_file["file_path"]
            # doc = fitz.open(full_file_path)
            zoom = 4
            mat = fitz.Matrix(zoom, zoom)
            with fitz.open(full_file_path) as doc:  # open document
                count = 0
                for page in doc:
                    count += 1
                    
                    image_doc_path = user_folder + "/" + file_id + "/" + f"image_{count}.png"
                    pix = page.get_pixmap(matrix=mat)
                    pix.save(image_doc_path)

                    index_json_info = {"file_id": each_file["file_id"], "page_num": count, "image_path": image_doc_path, "text": page.get_text(), "user_id": user_id}
                    index_collection.insert_one(copy.deepcopy(index_json_info))
        return {"status": "complete", "filenames": response_file_information}
    
    def get_files(current_user):

        user = db["users"].find_one({"username":current_user})
        user_id = str(user["_id"])
        files = db["files"].find({"user_id":user_id})

        response_files = []

        for each_file in files:

            page_info = db["file_page_info"].find({"file_id": each_file["file_id"]}, {"_id": 0, "text": 0})
            del each_file["_id"]
            files_json = {"filename": each_file["filename"], "page_info": list(page_info)}
            response_files.append(files_json)
        
        return {"status": "complete", "filenames": response_files}
    
    def delete_file(current_user, file_id):
        user = db["users"].find_one({"username":current_user})
        user_id = str(user["_id"])
        deleted_file = db["files"].delete_one({"file_id":file_id, "user_id": user_id})
        # print(deleted_file)
        return {"status": "complete", "message": "File Deleted", "file_id": file_id}

#    async def get_images(file_id):
#        file_page_info = db["file_page_info"].find({"file_id":file_id}, {"text": 0})
#        all_images = []
#        for each_file_image in file_page_info:
#            async with aiofiles.open(each_file_image["image_path"], mode='rb') as handle:
#                base64image = await handle.read()
#                all_images.append(base64.b64encode((base64image)))
#            
#        return all_images
   
    def process_file_image(file_image):
        with open(file_image["image_path"], mode='rb') as handle:
            base64image = handle.read()
            return base64.b64encode(base64image)

    def get_images(file_id):
        file_page_info = db["file_page_info"].find({"file_id": file_id}, {"text": 0})
        file_page_info = list(file_page_info)  # Convert cursor to a list

        with multiprocessing.Pool() as pool:
            all_images = pool.map(process_file_image, file_page_info)

        return all_images

    def get_image(file_id, page_num):
        file_page_info = db["file_page_info"].find_one({"file_id":file_id, "page_num": int(page_num)}, {"text": 0})
        file_path = file_page_info["image_path"]

        with open(file_path, 'rb') as f:
            base64image = base64.b64encode(f.read())
        return base64image

    def get_no_pages(file_id):
        page_num_info = db["file_page_info"].find({"file_id":file_id}, {"page_num": 1})
        return max([page_info['page_num'] for page_info in list(page_num_info)])
    
    def get_my_images(file_id, pgrange):
        if pgrange.rfind('-') != 1:
            return []
        start_page, end_page = [int(pn) for pn in pgrange.split('-')]
        if start_page < 1:
            start_page = 1
        end_page = min (end_page, MangoFile.get_no_pages(file_id))
        all_images = []
        for page_num in range(start_page, end_page+1):
            all_images.append(MangoFile.get_image(file_id, page_num))
        return all_images
