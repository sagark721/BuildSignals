from fastapi import FastAPI, Request, HTTPException, status, Depends
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException as StarletteHTTPException
from schemas import PostCreate,PostResponse, UserCreate, UserResponse
from typing import Annotated
from database import get_db, engine
from sqlalchemy import Select
from sqlalchemy.orm import Session
import models




app=FastAPI()
app.mount("/static",StaticFiles(directory="static"),name="static")
templates=Jinja2Templates(directory="templates")



posts:list[dict] =[
    {
        "id":1,
        "author":"Sagar Kanade",
        "title":"FastAPI is awesome",
        "content":"This framework is really easy to use",
        "date_posted":"November 15,2026"

    },
    {
        "id":2,
        "author":"Prashant Kanade",
        "title":"Python is great",
        "content":"Python is great for web development",
        "date_posted":"November 16,2026"


    }
]



@app.get("/",include_in_schema=False,name="home")
@app.get("/posts",include_in_schema=False,name="posts")
def home(request:Request):
    return templates.TemplateResponse(request,"home.html",{"posts":posts,"title":"Home"},)



@app.get("/posts/{post_id}",include_in_schema=False)
def post_page(request:Request, post_id:int):
    for post in posts:
        if post.get("id")==post_id:
            return  templates.TemplateResponse(request,"post.html",{"post":post})
    raise HTTPException(status_code= status.HTTP_404_NOT_FOUND,detail="Post not found")  



@app.get("/api/posts", response_model=list[PostResponse])
def get_posts():
    return posts

@app.post("/api/users",response_model=UserResponse,status_code=status.HTTP_201_CREATED)
def create_user(user:UserCreate, db:Annotated[Session,Depends(get_db)]):
    result=db.execute(
        Select(models.User).where(models.User.username == user.username)
    )

    existing_user=result.scalars().first()

    if existing_user:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already exists")


    result=db.execute(
        Select(models.User).where(models.User.email==user.email)
    )

    existing_email=result.scalars().first()

    if existing_email:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists"
        )

    new_user=models.User(
        username=user.username,
        email=user.email
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    return new_user


@app.post("/api/posts",response_model=PostResponse,status_code=status.HTTP_201_CREATED)
def create_post(post:PostCreate):
    new_id= max(p["id"] for p in posts) + 1 if posts else 1

    new_post={
        "id":new_id,
        "title":post.title,
        "content":post.content,
        "author":post.author,
        "date_posted":"Nov 23, 2026"
    }
    posts.append(new_post)
    return new_post



@app.get("/api/post/{post_id}",response_model=PostResponse)
def get_post(post_id:int):
    for post in posts:
        post_id1=post.get("id")
        if post_id==post_id1:
            return post
    raise  HTTPException(status_code=status.HTTP_404_NOT_FOUND,detail="Post Not Found")


@app.exception_handler(StarletteHTTPException)
def general_http_exception_handler(request:Request,exception:StarletteHTTPException):
    message=(
        exception.detail 
        if exception.detail 
        else "An error occured. Please check your request and try again."
    )

    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=exception.status_code,
            content={"detail":message}
        )

    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code":exception.status_code,
            "title":exception.status_code,
            "message":message
        },
        status_code=exception.status_code
    )





@app.exception_handler(RequestValidationError)
def validation_exception_handler(request:Request,excepion:RequestValidationError):
    if request.url.path.startswith("/api"):
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
            content={"detail":excepion.errors()}
        ) 
    return templates.TemplateResponse(
        request,
        "error.html",
        {
            "status_code":status.HTTP_422_UNPROCESSABLE_CONTENT,
            "title":status.HTTP_422_UNPROCESSABLE_CONTENT,
            "message":"Invalid input, please check your request and try again."
        },
        status_code=status.HTTP_422_UNPROCESSABLE_CONTENT
    )