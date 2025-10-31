from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import Dict, Any
import logging
from app.services.planner import PlannerService

router = APIRouter(prefix="/plan", tags=["plan"])
logger = logging.getLogger("autoops.plan")

class PlanRequest(BaseModel):
    goal: str
    options: Dict[str, Any] = {}

@router.post("/")
async def create_plan(request: PlanRequest):
    """
    Create a plan based on the goal
    """
    try:
        planner = PlannerService()
        plan = await planner.create_plan(request.goal, request.options)
        return {"plan": plan, "goal": request.goal}
    except Exception as e:
        logger.error(f"Error creating plan: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Plan creation failed: {str(e)}")