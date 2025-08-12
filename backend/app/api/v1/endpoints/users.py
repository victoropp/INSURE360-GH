from fastapi import APIRouter

router = APIRouter()

@router.get("/me")
async def get_current_user():
    return {"id": "demo-user", "username": "demo", "email": "demo@insure360.gh"}