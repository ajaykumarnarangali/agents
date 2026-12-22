from fastapi import APIRouter

router = APIRouter(prefix="/api/songs", tags=["Songs"])

@router.get("/")
def list_tracks():
    return {"success":True}
