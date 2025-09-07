from pydantic import BaseModel, ConfigDict
from typing import List, Dict
from pydantic import BaseModel, Field as PydanticField
from bson import ObjectId
from bson.objectid import ObjectId as BsonObjectId

class ObjectIdStr(BsonObjectId):
    @classmethod
    def __get_validators__(cls):
        yield cls.validate

    @classmethod
    def validate(cls, v):
        # if not isinstance(v, ObjectId):
        #     raise ValueError("Not a valid ObjectId")
        # print(v)
        return str(v)

class FieldPrompt(BaseModel):
    field_name: str
    field_prompt: str
    user_id: str

class StandardField(BaseModel):
    model_config = ConfigDict(arbitrary_types_allowed=True)
    fields: List[Dict]
    document_type: str
    user_id: str
    id: ObjectIdStr

class FieldOutput(BaseModel):
    field_output: str
    llm_id: str
    field_name: str

class StandardOutput(BaseModel):
    user_id: str
    fields: List[FieldOutput]

