from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Dict, Any
import logging

# Import services
from app.services.planner import PlannerService
from app.services.executor import ExecutorService
from app.services.evaluator import EvaluatorService
from app.services.learner import LearnerService
from app.services.db import get_database

router = APIRouter(prefix="/run", tags=["run"])
logger = logging.getLogger("autoops.run")

class GoalRequest(BaseModel):
    goal: str
    options: Dict[str, Any] = {}

@router.post("/")
async def run_pipeline(request: GoalRequest, db=Depends(get_database)):
    """
    Full pipeline: Plan → Execute → Evaluate → Learn
    """
    try:
        # 1. Planning phase
        planner = PlannerService()
        plan = await planner.create_plan(request.goal, request.options)
        
        # 2. Execution phase
        executor = ExecutorService()
        execution_result = await executor.execute_plan(plan)
        
        # 3. Evaluation phase
        evaluator = EvaluatorService()
        evaluation = await evaluator.evaluate_execution(execution_result, request.goal)
        
        # 4. Learning phase
        learner = LearnerService(db)
        learning_result = await learner.learn_from_evaluation(evaluation, request.goal)
        
        # Return complete result
        return {
            "goal": request.goal,
            "plan": plan,
            "execution": execution_result,
            "evaluation": evaluation,
            "learning": learning_result
        }
    except Exception as e:
        logger.error(f"Error in run pipeline: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Pipeline execution failed: {str(e)}")