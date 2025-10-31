import os
import logging
from typing import Dict, Any
from datetime import datetime
from google.oauth2 import service_account
from googleapiclient.discovery import build

logger = logging.getLogger("autoops.sheets")

class SheetsService:
    def __init__(self):
        self.credentials_path = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
        self.spreadsheet_id = os.getenv("SHEETS_SPREADSHEET_ID", "")
        
    async def update_sheet(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Update a Google Sheet with the provided data
        """
        try:
            # For development, return mock response if credentials not set up
            if not os.path.exists(self.credentials_path) or not self.spreadsheet_id:
                logger.warning("Using mock sheets response - credentials not configured")
                return self._mock_sheet_response(parameters)
            
            # Set up credentials and service
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path, 
                scopes=["https://www.googleapis.com/auth/spreadsheets"]
            )
            service = build("sheets", "v4", credentials=credentials)
            
            # Extract parameters
            sheet_name = parameters.get("sheet_name", "Sheet1")
            data = parameters.get("data", {})
            
            # Add timestamp if not present
            if "timestamp" in data and data["timestamp"] == "CURRENT_TIME":
                data["timestamp"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # Convert data to row values
            values = [[data.get(key, "") for key in data.keys()]]
            
            # Append data to sheet
            result = service.spreadsheets().values().append(
                spreadsheetId=self.spreadsheet_id,
                range=f"{sheet_name}!A:Z",
                valueInputOption="USER_ENTERED",
                insertDataOption="INSERT_ROWS",
                body={"values": values}
            ).execute()
            
            logger.info(f"Sheet updated: {result.get('updates', {}).get('updatedCells')} cells updated")
            
            return {
                "status": "success",
                "sheet_name": sheet_name,
                "updated_cells": result.get("updates", {}).get("updatedCells", 0)
            }
            
        except Exception as e:
            logger.error(f"Error updating sheet: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    async def get_reports(self, limit: int = 20) -> Dict[str, Any]:
        """
        Get the last N entries from the sheet
        """
        try:
            # For development, return mock data if credentials not set up
            if not os.path.exists(self.credentials_path) or not self.spreadsheet_id:
                logger.warning("Using mock reports data - credentials not configured")
                return self._mock_reports_data(limit)
            
            # Set up credentials and service
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path, 
                scopes=["https://www.googleapis.com/auth/spreadsheets.readonly"]
            )
            service = build("sheets", "v4", credentials=credentials)
            
            # Get data from sheet
            result = service.spreadsheets().values().get(
                spreadsheetId=self.spreadsheet_id,
                range="Sheet1!A:Z"
            ).execute()
            
            values = result.get("values", [])
            
            if not values:
                return {"entries": []}
            
            # Get headers from first row
            headers = values[0]
            
            # Convert rows to dictionaries
            entries = []
            for row in values[1:]:
                entry = {}
                for i, value in enumerate(row):
                    if i < len(headers):
                        entry[headers[i]] = value
                entries.append(entry)
            
            # Return the last N entries
            return {"entries": entries[-limit:]}
            
        except Exception as e:
            logger.error(f"Error getting reports: {str(e)}")
            return {"entries": [], "error": str(e)}
    
    def _mock_sheet_response(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Return a mock response for development
        """
        sheet_name = parameters.get("sheet_name", "Sheet1")
        data = parameters.get("data", {})
        
        logger.info(f"Mock sheet update: {sheet_name} with data: {data}")
        
        return {
            "status": "success",
            "sheet_name": sheet_name,
            "updated_cells": len(data),
            "mock": True
        }
    
    def _mock_reports_data(self, limit: int) -> Dict[str, Any]:
        """
        Return mock reports data for development
        """
        entries = []
        for i in range(limit):
            timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            entries.append({
                "timestamp": timestamp,
                "goal": f"Test Goal {i+1}",
                "status": "completed" if i % 3 != 0 else "failed",
                "growth": f"{(i * 5) % 100}%"
            })
        
        return {"entries": entries, "mock": True}