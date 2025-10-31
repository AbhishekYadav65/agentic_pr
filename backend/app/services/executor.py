import logging
from typing import Dict, Any
import time
from app.services.integrations.gmail import GmailService
from app.services.integrations.sheets import SheetsService

logger = logging.getLogger("autoops.executor")

class ExecutorService:
    def __init__(self):
        self.gmail = GmailService()
        self.sheets = SheetsService()
        
    async def execute_plan(self, plan: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a plan by processing each step
        """
        try:
            results = []
            
            # Process each step in the plan
            for step in plan.get("plan", []):
                step_result = await self._execute_step(step)
                results.append({
                    "step": step.get("step"),
                    "action": step.get("action"),
                    "result": step_result
                })
                
            return {
                "goal": plan.get("goal"),
                "results": results,
                "success": True,
                "timestamp": time.time()
            }
        except Exception as e:
            logger.error(f"Error executing plan: {str(e)}")
            return {
                "goal": plan.get("goal", "Unknown"),
                "results": [],
                "success": False,
                "error": str(e),
                "timestamp": time.time()
            }
    
    async def _execute_step(self, step: Dict[str, Any]) -> Dict[str, Any]:
        """
        Execute a single step based on the tool type
        """
        tool = step.get("tool", "").lower()
        parameters = step.get("parameters", {})
        
        try:
            if tool == "gmail":
                return await self.gmail.send_email(parameters)
            elif tool == "sheets":
                return await self.sheets.update_sheet(parameters)
            elif tool == "linkedin":
                # LinkedIn integration will be implemented later
                return {"status": "mock", "message": "LinkedIn integration not yet implemented"}
            elif tool == "internal" or tool == "other":
                # For internal processing steps
                return {"status": "success", "message": f"Processed internal step: {step.get('action')}"}
            else:
                logger.warning(f"Unknown tool type: {tool}")
                return {"status": "error", "message": f"Unknown tool type: {tool}"}
        except Exception as e:
            logger.error(f"Error executing step {step.get('step')}: {str(e)}")
            return {"status": "error", "message": str(e)}