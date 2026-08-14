from fastapi import APIRouter, Depends
from app.deps import get_db, require_admin
from src import db_service

router = APIRouter(prefix="/dashboard", tags=["dashboard"])

@router.get("/stats")
def stats(db=Depends(get_db), user=Depends(require_admin)):
    return db_service.get_dashboard_stats(db)