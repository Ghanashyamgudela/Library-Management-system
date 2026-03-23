from fastapi import APIRouter
from schemas import UserCreate
from crud import create_user, get_users

router = APIRouter()

@router.post("/users")
def add_user(user: UserCreate):
    return create_user(user)

@router.get("/users")
def all_users():
    return get_users()
