import time, json, re, gevent, asyncio
from locust import HttpUser, task, between
from gevent.pool import Group
from multiprocessing import Pool as MPool
import os

import random
from pathlib import Path


def get_random_files(path, ext='pdf'):
    file_list = list(Path(path).glob(f"*.{ext}"))
    if not len(file_list):
        return f"No files matched that extension: {ext}"
    rand = random.randint(0, len(file_list) - 1)
    return file_list[rand]

class QuickstartUser(HttpUser):
    wait_time = between(0.01, 0.02)
    host = "http://127.0.0.1:8081"

    # def __init__(self):
    #     self.file_id = []

    @task
    def index(self):
        Headers = {'Content-Type': 'application/json'}
        self.client.get("/", headers = Headers)

    # @task
    # def home(self):
    #     Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
    #     self.client.get("/api/", headers = Headers)
        
    # @task
    # def get_user(self):
    #     Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
    #     self.client.post("/api/user", headers = Headers)

    @task
    def upload_files(self):
        Headers = {'Authorization': 'Bearer '+self.token, 'Accept': '*/*', 'Media-Type': 'multipart/form-data'}
        # test_file = 'D:/mangodoc/docs/Shailendra Kesarwani.pdf'
        # test_file = get_random_files('D:\\mangodoc\\docs\\resume\\')
        test_file = get_random_files('D:\\mangodoc\\docs\\sample\\')
        # test_file = 'D:/mangodoc/docs/sample.pdf'
        files = [("files", open(test_file, "rb"))]
        response = self.client.post("/api/upload-files", files=files, headers=Headers)
        if response.status_code == 200:
            self.file_id .append( response.json()['filenames'][0]['file_id'] )

    # @task(9)
    # def delete_files(self):
    #     Headers = {'Content-Type': '*/*', 'Authorization': 'Bearer '+self.token}
    #     if self.file_id != []:
    #         response = self.client.delete("/api/deletefile/"+self.file_id.pop(0),headers = Headers)

    # @task
    # def get_files(self):
    #     Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
    #     response = self.client.post("/api/getfiles", headers = Headers)

    # @task
    # def getallimages(self):
    #     Headers = {'Content-Type': '*/*', 'Authorization': 'Bearer '+self.token}
    #     response = self.client.get("/api/getallimages/"+self.file_id[0],headers = Headers)

    # @task
    # def getimage(self):
    #     Headers = {'Content-Type': '*/*', 'Authorization': 'Bearer '+self.token}
    #     page_num = 1
    #     response = self.client.get("/api/getimage/"+self.file_id+'/'+str(page_num),headers = Headers)

    # @task
    # def converse(self):
    #     data = {
    #         "isnewconversation": True,
    #         "message": "get skills",
    #         "file_id": self.file_id
    #     }
    #     Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
    #     response = self.client.post("/api/converse", data=json.dumps(data), headers = Headers)

    # @task
    # def conversations(self):
    #     Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
    #     response = self.client.post("/api/conversations",headers = Headers)

    # @task
    # def file_conversations(self):
    #     Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
    #     response = self.client.post("/api/conversations/"+self.file_id,headers = Headers)

    # @task
    # def savestandardfields(self):
    #     Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
    #     data = {
    #         "document_type": "10-k",
    #         "fields": [
    #             {
    #                 "field_name": "skills",
    #                 "prompt": "1) Python\n2) NLP (Natural Language Processing)\n3) Machine Learning\n4) Mongo (MongoDB)\n5) Elastic Search\n6) Shell Scripting"
    #             },
    #             {
    #                 "field_name": "name",
    #                 "prompt": "Shailendra Kesarwani"
    #             }
    #         ]
    #     }
    #     response = self.client.post("/api/savestandardfields", data = json.dumps(data), headers = Headers)

    # @task
    # def getstandardfields(self):
    #     Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
    #     response = self.client.post("/api/getstandardfields", headers = Headers)
    #     # print(response.json())
    #     self.field_id .append( response.json()[-1]['id'] )

    # @task
    # def editstandardfield(self):
    #     data = {
    #         "document_type": "11-k",
    #         "fields": [
    #             {
    #                 "field_name": "skills",
    #                 "prompt": "get skills from this document"
    #             },
    #             {
    #                 "field_name": "name",
    #                 "prompt": "get name from the document"
    #             }
    #         ],
    #         "user_id": "64ddb88a2b827659a123f36",
    #         "id": "64df519ee4e00aa148249cf3"
    #     }
    #     Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
    #     response = self.client.post("/api/editstandardfield/"+self.field_id[0], data = json.dumps(data), headers = Headers)

    # @task
    # def savestandardoutput(self):
    #     data = {"file_id": self.field_id[0]}
    #     Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
    #     response = self.client.post("/api/savestandardoutput", data = json.dumps(data), headers = Headers)

    # @task
    # def getstandardoutput(self):
    #     data = {"file_id": self.field_id}
    #     Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
    #     response = self.client.post("/api/getstandardoutput", data = json.dumps(data), headers = Headers)

    @task
    def view_items(self):
        # for i in range(10):
        #     self.upload_files()

        # concurrent_request

        # pool = gevent.pool.Pool()
        # for i in range(10):
        #     pool.spawn(self.upload_files)
        # pool.join()

        # threads = [gevent.spawn(self.upload_files) for i in range(10)]
        # gevent.joinall(threads)

        # pool = gevent.pool.Pool(10)
        # for number in range(10):
        #     pool.apply_async(self.upload_files)

        # num_procs = 10
        # pool = MPool(processes=num_procs)
        # for i in range(num_procs):
        #     pool.apply_async(self.upload_files)
        # pool.close()
        # pool.join()

        # num_of_parallel_requests = 6
        # group = Group()
        # # // This will spawn the number of requests needed in parallel
        # for i in range(0, num_of_parallel_requests):
        #     #  group.spawn(self.upload_files)
        #     #  group.spawn(self.index)
        #     g1 = gevent.spawn(self.upload_files)
        #     g2 = gevent.spawn(self.index)
        #     group.add(g1)
        #     group.add(g2)
        # # // Once they are ready they are hit in parallel
        # group.join()
        pass

    def on_start(self):
        self.file_id = []
        self.field_id = []
        response = self.client.post("/api/login", {"username":"shailendra","password":"shailendra@123"})#, catch_response=True)#, headers=Headers)
        self.token = response.json()['access_token']
        # threads = [gevent.spawn(self.upload_files) for i in range(10)]
        # gevent.joinall(threads)


# q=QuickstartUser()
# q.home()
# print(get_random_files())