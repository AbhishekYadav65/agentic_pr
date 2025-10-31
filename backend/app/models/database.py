from pymongo import MongoClient
from bson import ObjectId
from typing import Dict, Any, List
import logging

logger = logging.getLogger("autoops.database")

class Database:
    def __init__(self, client, db_name):
        self.client = client
        self.db = client[db_name]
        
    async def insert_plan(self, plan_data: Dict[str, Any]) -> str:
        """Insert a plan into the database"""
        try:
            result = self.db.plans.insert_one(plan_data)
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error inserting plan: {str(e)}")
            raise
    
    async def insert_execution(self, execution_data: Dict[str, Any]) -> str:
        """Insert an execution result into the database"""
        try:
            result = self.db.executions.insert_one(execution_data)
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error inserting execution: {str(e)}")
            raise
    
    async def insert_evaluation(self, evaluation_data: Dict[str, Any]) -> str:
        """Insert an evaluation into the database"""
        try:
            result = self.db.evaluations.insert_one(evaluation_data)
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error inserting evaluation: {str(e)}")
            raise
    
    async def insert_learning(self, learning_data: Dict[str, Any]) -> str:
        """Insert a learning result into the database"""
        try:
            result = self.db.learning.insert_one(learning_data)
            return str(result.inserted_id)
        except Exception as e:
            logger.error(f"Error inserting learning: {str(e)}")
            raise
    
    async def get_learning_trends(self, goal: str = None, limit: int = 20) -> List[Dict[str, Any]]:
        """Get learning trends for a specific goal or all goals"""
        try:
            query = {"goal": goal} if goal else {}
            cursor = self.db.learning.find(query).sort("timestamp", -1).limit(limit)
            return [doc for doc in cursor]
        except Exception as e:
            logger.error(f"Error getting learning trends: {str(e)}")
            return []
    
    async def get_recent_reports(self, limit: int = 20) -> List[Dict[str, Any]]:
        """Get recent reports for the dashboard"""
        try:
            pipeline = [
                {"$lookup": {
                    "from": "executions",
                    "localField": "execution_id",
                    "foreignField": "_id",
                    "as": "execution"
                }},
                {"$unwind": "$execution"},
                {"$sort": {"timestamp": -1}},
                {"$limit": limit}
            ]
            cursor = self.db.evaluations.aggregate(pipeline)
            return [doc for doc in cursor]
        except Exception as e:
            logger.error(f"Error getting recent reports: {str(e)}")
            return []