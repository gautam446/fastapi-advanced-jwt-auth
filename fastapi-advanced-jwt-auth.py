#from fastapi import FastAPI, HTTPException
from sqlalchemy import (
    create_engine,
    Column,
    Integer,
    String
)
from sqlalchemy.orm import (
    declarative_base,
    sessionmaker
)
from datetime import datetime, timedelta
import jwt

app = FastAPI()

SECRET_KEY = "gautam"

engine = create_engine(
    "sqlite:///data.db"
)

Base = declarative_base()

Session = sessionmaker(
    bind=engine
)

db = Session()


class User(Base):
    __tablename__ = "users"

    id = Column(
        Integer,
        primary_key=True
    )

    username = Column(
        String
    )


class Post(Base):
    __tablename__ = "posts"

    id = Column(
        Integer,
        primary_key=True
    )

    title = Column(
        String
    )

    user_id = Column(
        Integer
    )


Base.metadata.create_all(
    bind=engine
)


user1 = User(username="Gautam")
user2 = User(username="Krishna")
user3 = User(username="Mini")

db.add_all(
    [
        user1,
        user2,
        user3
    ]
)

db.commit()


post1 = Post(
    title="FastAPI",
    user_id=2
)

db.add(post1)
db.commit()


@app.post("/token")
def create_token():

    access_expire = datetime.utcnow() + timedelta(
        minutes=7
    )

    refresh_expire = datetime.utcnow() + timedelta(
        days=7
    )

    access_token = jwt.encode(
        {
            "username": "gautam",
            "role": "admin",
            "exp": access_expire
        },
        SECRET_KEY,
        algorithm="HS256"
    )

    refresh_token = jwt.encode(
        {
            "username": "gautam",
            "exp": refresh_expire
        },
        SECRET_KEY,
        algorithm="HS256"
    )

    return {
        "access_token": access_token,
        "refresh_token": refresh_token
    }


@app.post("/refresh")
def refresh_token(
    token: str
):

    data = jwt.decode(
        token,
        SECRET_KEY,
        algorithms=["HS256"]
    )

    new_expire = datetime.utcnow() + timedelta(
        minutes=7
    )

    new_access_token = jwt.encode(
        {
            "username": data["username"],
            "role": "admin",
            "exp": new_expire
        },
        SECRET_KEY,
        algorithm="HS256"
    )

    return {
        "new_access_token": new_access_token
    }


@app.post("/verify")
def verify_token(
    token: str
):

    try:

        data = jwt.decode(
            token,
            SECRET_KEY,
            algorithms=["HS256"]
        )

    except:

        raise HTTPException(
            status_code=401,
            detail="Invalid Token"
        )

    users = db.query(
        User
    ).all()

    result = []

    for i in users:

        result.append(
            {
                "username": i.username
            }
        )

    if data["role"] == "admin":

        info = db.query(
            User
        ).filter(
            User.username == "Gautam"
        ).first()

        if info:

            db.delete(info)
            db.commit()

    return {
        "token_data": data,
        "users": result
    }