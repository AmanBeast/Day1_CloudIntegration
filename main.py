from fastapi import FastAPI,Depends,HTTPException

from auth import create_access_token,verify_token,pwd_context

from passlib.context import CryptContext

from jose import jwt

from schemas import RegisterSchema,UserLogin

from models import User,Notes

from database import get_db,SessionLocal,Base,engine

from auth import *

from schemas import *

app = FastAPI()

# Create tables on startup
Base.metadata.create_all(bind=engine)

@app.post("/register")

# create function
def register_user(user:RegisterSchema,db= Depends(get_db)):

    # verify user
    existing_user = db.query(User).filter(User.username == user.username).first()

    # check user
    if existing_user:

        raise HTTPException(status_code=400, detail="Username already exists")
    

    new_user = User(

        username= user.username,

        password =hash_password(user.password),

        email = user.email

        )
    
    #  add user

    db.add(new_user)

    db.commit()

    # refresh the object
    db.refresh(new_user)

    return {"message":"Your user has been created"}


#  create a login endpoint

@app.post("/login")

def login(user:UserLogin, db= Depends(get_db)):

    existing_user = db.query(User).filter(User.email == user.email).first()

    #  check email
    if not existing_user:
        # raise exception

        raise HTTPException(status_code=404, detail="User not Found")

    # verify password

    if not pwd_context.verify(user.password, existing_user.password):

        raise HTTPException(status_code=401, detail="Invalid Password")    
    
    token = create_access_token({"email":user.email})

    return {"access_token":token}

    
@app.post("/notes", response_model=NoteResponse)

def create_notes(note: NoteCreate, payload: dict = Depends(verify_token), db = Depends(get_db)):

    email = payload.get("email")

    if not email:

        raise HTTPException(status_code=401, detail="Invalid token payload")

    existing_user = db.query(User).filter(User.email == email).first()

    if not existing_user:

        raise HTTPException(status_code=404, detail="User not Found")  

    new_notes = Notes(
        title = note.title,

        content = note.content,

        owner_id = existing_user.id
    )

    db.add(new_notes)

    db.commit()

    db.refresh(new_notes)

    return {
        "id": new_notes.id,

        "title": new_notes.title,

        "content": new_notes.content,

        "owner_id": new_notes.owner_id
    }


@app.get("/notes", response_model=list[NoteResponse])

def get_notes(payload: dict = Depends(verify_token), db = Depends(get_db)):

    email = payload.get("email")

    if not email:

        raise HTTPException(status_code=401, detail="Invalid token payload")

    existing_user = db.query(User).filter(User.email == email).first()

    if not existing_user:

        raise HTTPException(status_code=404, detail="User not Found")

    notes = db.query(Notes).filter(Notes.owner_id == existing_user.id).all()

    return [
        {
            "id": note.id,

            "title": note.title,

            "content": note.content,

            "owner_id": note.owner_id
        }
        for note in notes
    ]


@app.put("/notes/{id}", response_model=NoteResponse)

def update_note(id: int, note: NoteCreate, payload: dict = Depends(verify_token), db = Depends(get_db)):

    email = payload.get("email")

    if not email:

        raise HTTPException(status_code=401, detail="Invalid token payload")

    existing_user = db.query(User).filter(User.email == email).first()

    if not existing_user:

        raise HTTPException(status_code=404, detail="User not Found")

    note_to_update = db.query(Notes).filter(Notes.id == id).first()

    if not note_to_update:

        raise HTTPException(status_code=404, detail="Note not Found")

    if note_to_update.owner_id != existing_user.id:

        raise HTTPException(status_code=403, detail="Not authorized to update this note")

    note_to_update.title = note.title

    note_to_update.content = note.content

    db.commit()

    db.refresh(note_to_update)

    return {
        "id": note_to_update.id,

        "title": note_to_update.title,

        "content": note_to_update.content,

        "owner_id": note_to_update.owner_id
    }


@app.delete("/notes/{id}")

def delete_note(id: int, payload: dict = Depends(verify_token), db = Depends(get_db)):

    email = payload.get("email")

    if not email:

        raise HTTPException(status_code=401, detail="Invalid token payload")

    existing_user = db.query(User).filter(User.email == email).first()

    if not existing_user:

        raise HTTPException(status_code=404, detail="User not Found")

    note_to_delete = db.query(Notes).filter(Notes.id == id).first()

    if not note_to_delete:

        raise HTTPException(status_code=404, detail="Note not Found")

    if note_to_delete.owner_id != existing_user.id:

        raise HTTPException(status_code=403, detail="Not authorized to delete this note")

    db.delete(note_to_delete)

    db.commit()

    return {"message": "Note deleted successfully"}


@app.delete("/users/me")

def delete_user(payload: dict = Depends(verify_token), db = Depends(get_db)):

    email = payload.get("email")

    if not email:

        raise HTTPException(status_code=401, detail="Invalid token payload")

    existing_user = db.query(User).filter(User.email == email).first()

    if not existing_user:

        raise HTTPException(status_code=404, detail="User not Found")

    db.query(Notes).filter(Notes.owner_id == existing_user.id).delete()

    db.delete(existing_user)

    db.commit()

    return {"message": "User and all associated notes deleted successfully"}



