import logging
from typing import Dict, Any, List
import time
import pandas as pd
import joblib
import os
from sklearn.linear_model import LinearRegression
from pymongo import MongoClient

logger = logging.getLogger("autoops.learner")

class LearnerService:
    def __init__(self, db=None):
        self.db = db
        self.model_path = "models/learner.pkl"
        os.makedirs("models", exist_ok=True)
        
    async def learn_from_evaluation(self, evaluation: Dict[str, Any], goal: str) -> Dict[str, Any]:
        """
        Learn from evaluation results and store insights
        """
        try:
            # Extract growth metrics from evaluation
            growth = evaluation.get("feedback", {}).get("growth", "0%").replace("%", "")
            try:
                growth_val = int(growth)
            except ValueError:
                growth_val = 0
                
            # Create learning data
            learning_data = {
                "evaluation_id": evaluation.get("id", ""),
                "goal": goal,
                "insights": self._generate_insights(evaluation),
                "trend": {"growth": growth_val},
                "timestamp": time.time()
            }
            
            # Store in database
            if self.db:
                collection = self.db.learning
                result = collection.insert_one(learning_data)
                learning_data["id"] = str(result.inserted_id)
                
                # Check if we need to retrain the model
                count = collection.count_documents({})
                if count > 0 and count % 5 == 0:
                    await self._retrain_model()
            
            return learning_data
            
        except Exception as e:
            logger.error(f"Error in learning process: {str(e)}")
            return {
                "goal": goal,
                "insights": ["Error in learning process"],
                "trend": {"growth": 0},
                "timestamp": time.time(),
                "error": str(e)
            }
    
    def _generate_insights(self, evaluation: Dict[str, Any]) -> List[str]:
        """
        Generate insights based on evaluation
        """
        insights = []
        feedback = evaluation.get("feedback", {})
        
        # Success or failure insight
        if evaluation.get("success", False):
            insights.append("Task completed successfully")
        else:
            insights.append("Task failed to complete")
            
        # Growth insight
        growth = feedback.get("growth", "0%")
        insights.append(f"Engagement growth: {growth}")
        
        # Time insight
        time_taken = feedback.get("time_taken", "unknown")
        insights.append(f"Time taken: {time_taken}")
        
        # Add any additional insights from feedback
        for key, value in feedback.items():
            if key not in ["growth", "time_taken"]:
                insights.append(f"{key.replace('_', ' ').title()}: {value}")
        
        return insights
    
    async def _retrain_model(self) -> None:
        """
        Retrain the learning model based on historical data
        """
        try:
            if not self.db:
                logger.warning("Cannot retrain model - no database connection")
                return
                
            # Get learning data
            data = list(self.db.learning.find())
            
            if len(data) < 5:
                logger.info("Not enough data to train model")
                return
                
            # Convert to DataFrame
            df = pd.DataFrame(data)
            
            # Extract growth values
            df["growth_val"] = df.apply(
                lambda row: int(row["trend"]["growth"]) if isinstance(row["trend"], dict) else 0, 
                axis=1
            )
            
            # Create time index (simple sequential numbering)
            df["time_index"] = range(len(df))
            
            # Train model
            X = df[["time_index"]]
            y = df["growth_val"]
            model = LinearRegression().fit(X, y)
            
            # Save model
            joblib.dump(model, self.model_path)
            
            logger.info(f"Model retrained with {len(data)} data points")
            
        except Exception as e:
            logger.error(f"Error retraining model: {str(e)}")
    
    async def get_trends(self, goal: str = None) -> Dict[str, Any]:
        """
        Get learning trends for a specific goal or all goals
        """
        try:
            if not self.db:
                return {"trends": [], "error": "No database connection"}
                
            # Aggregate trends by goal
            pipeline = [
                {"$group": {
                    "_id": "$goal", 
                    "avg_growth": {"$avg": "$trend.growth"},
                    "count": {"$sum": 1},
                    "last_timestamp": {"$max": "$timestamp"}
                }},
                {"$sort": {"last_timestamp": -1}}
            ]
            
            if goal:
                pipeline.insert(0, {"$match": {"goal": goal}})
                
            results = list(self.db.learning.aggregate(pipeline))
            
            trends = []
            for result in results:
                trends.append({
                    "goal": result["_id"],
                    "avg_growth": round(result["avg_growth"], 2),
                    "count": result["count"],
                    "last_updated": result["last_timestamp"]
                })
                
            return {"trends": trends}
            
        except Exception as e:
            logger.error(f"Error getting trends: {str(e)}")
            return {"trends": [], "error": str(e)}