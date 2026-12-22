from fastapi import APIRouter

router = APIRouter(prefix="/api/folders", tags=["Folders"])

@router.get("/")
async def list_folders():
    return {"success": True}
