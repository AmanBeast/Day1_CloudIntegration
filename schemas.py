from pydantic import BaseModel

class RegisterSchema(BaseModel):

    username : str

    email : str

    password : str

class UserLogin(BaseModel):

    email: str

    password : str


class NoteCreate(BaseModel):
    title: str

    content: str

class NoteResponse(BaseModel):        
    id : int

    
    content : str

    owner_id : int
    
    title : str