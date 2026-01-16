from fastapi import FastAPI, Depends, HTTPException
from .database import Base , get_db, engine
from .schema import UserCreate, UserLogin
from .models import User
from sqlalchemy.orm import Session
from .hashing import hashed_password, verify_password
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import jwt
from params import SECRET_KEY,ALGORITHM





app = FastAPI()
Base.metadata.create_all(bind=engine)


@app.post("/register")
def register(user:UserCreate, db: Session =Depends(get_db)):
    hash_pwd = hashed_password(user.password)
    new_user = User(
        username = user.username,
        password = hash_pwd,
        email = user.email
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@app.post("/login")
def login(user:UserLogin, db: Session =Depends(get_db)):
    user_login = db.query(User).filter(User.username == user.username).first()

    if not user_login:
        raise HTTPException(status_code=401, detail="user not found")
    elif not verify_password(user.password, user_login.password):
        raise HTTPException(status_code=401, detail="Invalid credential")
    
    payload = {"sub": user_login.username}
    token = jwt.encode(payload, SECRET_KEY,algorithm=ALGORITHM)

    return token


@app.get("/token")
def get_token(token:HTTPAuthorizationCredentials = Depends(type_token)):
    try:
        decoded = jwt.decode(token.credentials, SECRET_KEY, algorithms=[ALGORITHM])
        return decoded
    except Exception as e:
        raise HTTPException(status_code=401, detail="Invalid token")


