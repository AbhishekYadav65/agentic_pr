import os
import logging
import json
import httpx
from typing import Dict, Any

logger = logging.getLogger("autoops.planner")

class PlannerService:
    def __init__(self):
        self.api_key = os.getenv("GROQ_API_KEY", "")
        self.api_url = "https://api.groq.com/openai/v1/chat/completions"
        
    async def create_plan(self, goal: str, options: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Create a structured plan using Groq LLM
        """
        if not options:
            options = {}
            
        try:
            # Construct the prompt for the LLM
            prompt = self._construct_prompt(goal, options)
            
            # Call Groq API
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json"
            }
            
            payload = {
                "model": "llama3-70b-8192",
                "messages": [
                    {"role": "system", "content": "You are an AI planner that creates structured JSON plans for achieving goals."},
                    {"role": "user", "content": prompt}
                ],
                "temperature": 0.2,
                "response_format": {"type": "json_object"}
            }
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    self.api_url,
                    headers=headers,
                    json=payload,
                    timeout=30.0
                )
                
            if response.status_code != 200:
                logger.error(f"Groq API error: {response.text}")
                return {"error": "Failed to generate plan", "details": response.text}
                
            result = response.json()
            plan_json = json.loads(result["choices"][0]["message"]["content"])
            
            # Log the successful plan creation
            logger.info(f"Plan created for goal: {goal}")
            
            return plan_json
            
        except Exception as e:
            logger.error(f"Error in plan creation: {str(e)}")
            # For development, return a mock plan
            return self._get_mock_plan(goal)
    
    def _construct_prompt(self, goal: str, options: Dict[str, Any]) -> str:
        """
        Construct a prompt for the LLM
        """
        return f"""
        Create a detailed, structured plan to achieve this goal: "{goal}"
        
        Return your response as a valid JSON object with the following structure:
        {{
            "goal": "The original goal",
            "plan": [
                {{
                    "step": 1,
                    "action": "Specific action to take",
                    "tool": "gmail|sheets|linkedin|other",
                    "parameters": {{
                        "param1": "value1",
                        "param2": "value2"
                    }}
                }},
                // More steps...
            ],
            "estimated_completion_time": "Time in minutes",
            "success_criteria": [
                "Criterion 1",
                "Criterion 2"
            ]
        }}
        
        Additional context: {json.dumps(options)}
        """
    
    def _get_mock_plan(self, goal: str) -> Dict[str, Any]:
        """
        Return a mock plan for development purposes
        """
        return {
            "goal": goal,
            "plan": [
                {
                    "step": 1,
                    "action": "Draft email content",
                    "tool": "internal",
                    "parameters": {
                        "content_type": "email_draft"
                    }
                },
                {
                    "step": 2,
                    "action": "Send email to target audience",
                    "tool": "gmail",
                    "parameters": {
                        "to": "test@example.com",
                        "subject": f"Update on: {goal}",
                        "body": "This is a test email from AutoOps."
                    }
                },
                {
                    "step": 3,
                    "action": "Log activity in spreadsheet",
                    "tool": "sheets",
                    "parameters": {
                        "sheet_name": "Activity Log",
                        "data": {
                            "timestamp": "CURRENT_TIME",
                            "activity": f"Email sent for goal: {goal}",
                            "status": "completed"
                        }
                    }
                }
            ],
            "estimated_completion_time": "15",
            "success_criteria": [
                "Email successfully sent",
                "Activity logged in spreadsheet"
            ]
        }