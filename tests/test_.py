import json, pytest
from fastapi.testclient import TestClient
import sys
sys.path.append('../')
from main import app

client = TestClient(app)
# token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzaGFpbGVuZHJhIiwiZXhwIjoxNjkyMzY5Mzc2fQ.tGHB3Q50n324UpGU2ER7623kn6qHo7NUvKS6J9laFO4"

def test_create_user():
    data = {"username":"shailendra","email":"shailendra@gmail.com","password":"shailendra@123","company": "BotsfusionAI"}
    # Headers = {'Content-Type': 'application/json', 'Content-Length': "500"}
    assert set(list(data)) == set(['username','email','password','company'])

    response = client.post("/api/register", json.dumps(data))#, headers = Headers)
    assert response.status_code == 200 
    assert 'message' in response.json()
    assert response.json()["message"] == "User Created Successfully"
test_create_user()

def test_login():
    global token
    form_data = {"username":"shailendra","password":"shailendra@123"}
    assert set(list(form_data)) == set(['username','password'])
    response = client.post("/api/login", data = form_data)
    assert response.status_code == 200 
    assert 'token_type' in response.json()
    assert 'access_token' in response.json()
    assert response.json()["token_type"] == "bearer"
    token = response.json()['access_token']
# test_login()

def test_login_incorrect_user():
    global token
    form_data = {"username":"shailendra1","password":"shailendra@123"}
    assert set(list(form_data)) == set(['username','password'])
    response = client.post("/api/login", data = form_data)
    # print(response.status_code, response.json())
    assert response.status_code == 404 
# test_login_incorrect_user()

def test_login_incorrect_password():
    global token
    form_data = {"username":"shailendra","password":"shailendra"}
    assert set(list(form_data)) == set(['username','password'])
    response = client.post("/api/login", data = form_data)
    # print(response.status_code, response.json())
    assert response.status_code == 404 

def test_home():
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
    response = client.get("/", headers = Headers)
    assert response.status_code == 200 
    assert response.text == "CDE v4"
# test_home()

def test_root():
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
    response = client.get("/api/", headers = Headers)
    assert response.status_code == 200 
    assert response.json() == {"data":"Hello OWrld"}
# test_root()

def test_get_user():
    Headers = {'Authorization': 'Bearer '+token}
    response = client.post("/api/user", headers=Headers)
    assert response.status_code == 200 
    assert set(list(response.json())) == set(['username','company','email'])
# test_get_user()
# token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJzdWIiOiJzaGFpbGVuZHJhIiwiZXhwIjoxNjkyNjE4OTA3fQ.Nzba5YPVFUGiEVLz4oY7wdb5gIZLrePcuto_SdiVFio"

def test_upload_files():
    global file_id
    Headers = {'Authorization': 'Bearer '+token, 'Accept': '*/*', 'Media-Type': 'multipart/form-data'}
    test_file = 'D:\\mangodoc\\docs\\Shailendra Kesarwani.pdf'
    files = [("files", open(test_file, "rb"))]
    response = client.post("/api/upload-files", files=files, headers=Headers)
    # print(response.status_code, response.json())
    assert response.status_code == 200
    assert response.json()['status'] == 'complete'
    assert 'filenames' in response.json()
    file_id = response.json()['filenames'][0]['file_id']
    # print(file_id)
# test_upload_files()

def test_get_files():
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
    response = client.post("/api/getfiles", headers = Headers)
    # print(response.status_code, response.json())
    assert response.status_code == 200
    assert response.json()["status"] == "complete"
    # global file_id
    # file_id = response.json()['filenames'][0]['page_info'][0]['file_id']
# test_get_files()

def test_delete_file():
    Headers = {'Content-Type': '*/*', 'Authorization': 'Bearer '+token}
    # file_id = "e32424fe-e30f-4ec8-9622-daf21509abf5"
    response = client.delete("/api/deletefile/"+file_id,headers = Headers)
    # print(response.status_code, response.json())
    assert response.status_code == 200
    assert response.json()["status"] == "complete"
    assert response.json()["message"] == "File Deleted"
# test_delete_file()

def test_get_all_images():
    Headers = {'Content-Type': '*/*', 'Authorization': 'Bearer '+token}
    response = client.get("/api/getallimages/"+file_id,headers = Headers)
    assert response.status_code == 200
# test_get_all_images()

def test_get_images():
    Headers = {'Content-Type': '*/*', 'Authorization': 'Bearer '+token}
    page_num = 1
    response = client.get("/api/getimage/"+file_id+'/'+str(page_num),headers = Headers)
    # print(response.status_code, response.json())
    assert response.status_code == 200
# test_get_images()

def test_converse():
    data = {
        "isnewconversation": True,
        "message": "get skills",
        "file_id": file_id
    }
    assert set(list(data)) == set(["isnewconversation", "message", "file_id"])
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
    response = client.post("/api/converse", data=json.dumps(data), headers = Headers)
    # print(response.status_code, response.json())
    assert response.status_code == 200
    # assert response.json()['content'] != ''
# test_converse()

def test_get_user_conversations():
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
    response = client.post("/api/conversations",headers = Headers)
    # print(response.status_code, response.json())
    assert response.status_code == 200
# test_get_user_conversations()

def test_get_file_conversations():
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
    # file_id = "c7717aa3-b28c-4a75-b453-e8ba4ae2462e"
    response = client.post("/api/conversations/"+file_id,headers = Headers)
    # print(response.status_code, response.json())
    assert response.status_code == 200
    assert set(list(response.json())) == set(['conversation_id','user_id','llm_id','file_id','messages'])
# test_get_file_conversations()

def test_savestandardfields():
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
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

    response = client.post("/api/savestandardfields", data = json.dumps(data), headers = Headers)
    # print(response.status_code, response.json())
    response_json = response.json()
    assert response.status_code == 200
    assert 'user_id' in response_json
    del response_json['user_id']
    assert data == response_json

# test_savestandardfields()

def test_getstandardfields():
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
    response = client.post("/api/getstandardfields", headers = Headers)
    # print(response.status_code, response.json())
    assert response.status_code == 200
    global field_id
    field_id = response.json()[-1]['id']
# test_getstandardfields()

def test_deletestandardfields():
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
    response = client.delete("/api/deletestandardfields/"+str(field_id), headers = Headers)
    print(response.status_code, response.json())
    assert response.status_code == 200
# test_deletestandardfields()

def test_editstandardfields():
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
    # field_id = "64df519ee4e00aa148249cf3"
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
    response = client.post("/api/editstandardfield/"+field_id, data = json.dumps(data), headers = Headers)
    # print(response.status_code, response.json())
    assert response.status_code == 200
    assert data == response.json()
# test_editstandardfields()

def test_savestandardoutput():
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
    data = {"file_id": "8951ec86-f944-4eac-b038-e703f8fd0aa1"}
    response = client.post("/api/savestandardoutput", data = json.dumps(data), headers = Headers)
    # print(response.status_code, response.json())
    assert response.status_code == 200
# test_savestandardoutput()

def test_getstandardoutput():
    Headers = {'Content-Type': 'application/json', 'Authorization': 'Bearer '+token}
    data = {"file_id": "8951ec86-f944-4eac-b038-e703f8fd0aa1"}
    response = client.post("/api/getstandardoutput", data = json.dumps(data), headers = Headers)
    # print(response.status_code, response.json())
    assert response.status_code == 200
# test_getstandardoutput()

# @pytest.mark.parametrize("inp1, inp2, exp", [[2, 3, "positive"], [-3, -4, "negative"]])