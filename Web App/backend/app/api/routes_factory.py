# Factory endpoints

from fastapi import APIRouter

router = APIRouter()

@router.get('/factory')
def get_factory():
    return {"factory": "info"}
