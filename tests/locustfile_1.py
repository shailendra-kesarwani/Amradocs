import time, json, re
from locust import HttpUser, task, between

class QuickstartUser(HttpUser):
    wait_time = between(1, 5)
    host = "http://127.0.0.1:8081"

    @task
    def home(self):
        Headers = {'Content-Type': 'application/json'}
        self.client.get("/", headers = Headers)
        # self.client.get("/world")
        pass

    @task(3)
    def view_items(self):
        Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
        self.client.get("/api/", headers = Headers)
        
        Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
        self.client.post("/api/user", headers = Headers)

        Headers = {'Authorization': 'Bearer '+self.token, 'Accept': '*/*', 'Media-Type': 'multipart/form-data'}
        test_file = 'D:\\mangodoc\\docs\\Shailendra Kesarwani.pdf'
        files = [("files", open(test_file, "rb"))]
        response = self.client.post("/api/upload-files", files=files, headers=Headers)
        self.file_id = response.json()['filenames'][0]['file_id']

        Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
        response = self.client.post("/api/getfiles", headers = Headers)

        Headers = {'Content-Type': '*/*', 'Authorization': 'Bearer '+self.token}
        response = self.client.delete("/api/deletefile/"+self.file_id,headers = Headers)

        Headers = {'Content-Type': '*/*', 'Authorization': 'Bearer '+self.token}
        response = self.client.get("/api/getallimages/"+self.file_id,headers = Headers)

        Headers = {'Content-Type': '*/*', 'Authorization': 'Bearer '+self.token}
        page_num = 1
        response = self.client.get("/api/getimage/"+self.file_id+'/'+str(page_num),headers = Headers)

        data = {
            "isnewconversation": True,
            "message": "get skills",
            "file_id": self.file_id
        }
        Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
        response = self.client.post("/api/converse", data=json.dumps(data), headers = Headers)

        Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
        response = self.client.post("/api/conversations",headers = Headers)

        Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
        response = self.client.post("/api/conversations/"+self.file_id,headers = Headers)

        Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
        data = {
            "document_type": "10-k",
            "fields": [
                {
                    "field_name": "skills",
                    "prompt": "1) Python\n2) NLP (Natural Language Processing)\n3) Machine Learning\n4) Mongo (MongoDB)\n5) Elastic Search\n6) Shell Scripting"
                },
                {
                    "field_name": "name",
                    "prompt": "Shailendra Kesarwani"
                }
            ]
        }
        response = self.client.post("/api/savestandardfields", data = json.dumps(data), headers = Headers)

        Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
        response = self.client.post("/api/getstandardfields", headers = Headers)
        # print(response.json())
        self.field_id = response.json()[-1]['id']

        data = {
            "document_type": "11-k",
            "fields": [
                {
                    "field_name": "skills",
                    "prompt": "get skills from this document"
                },
                {
                    "field_name": "name",
                    "prompt": "get name from the document"
                }
            ],
            "user_id": "64ddb88a2b827659a123f36",
            "id": "64df519ee4e00aa148249cf3"
        }
        Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
        response = self.client.post("/api/editstandardfield/"+self.field_id, data = json.dumps(data), headers = Headers)

        data = {"file_id": self.field_id}
        Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
        response = self.client.post("/api/savestandardoutput", data = json.dumps(data), headers = Headers)

        data = {"file_id": self.field_id}
        Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+self.token}
        response = self.client.post("/api/getstandardoutput", data = json.dumps(data), headers = Headers)

    def on_start(self):
        response = self.client.post("/api/login", {"username":"shailendra","password":"shailendra@123"})#, catch_response=True)#, headers=Headers)
        self.token = response.json()['access_token']
