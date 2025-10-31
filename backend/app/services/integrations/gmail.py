import os
import logging
from typing import Dict, Any
from google.oauth2 import service_account
from googleapiclient.discovery import build
from email.mime.text import MIMEText
import base64

logger = logging.getLogger("autoops.gmail")

class GmailService:
    def __init__(self):
        self.credentials_path = os.getenv("GOOGLE_CREDENTIALS_PATH", "credentials.json")
        self.sender_email = os.getenv("GMAIL_SENDER_EMAIL", "")
        
    async def send_email(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Send an email using Gmail API
        """
        try:
            # For development, return mock response if credentials not set up
            if not os.path.exists(self.credentials_path) or not self.sender_email:
                logger.warning("Using mock Gmail response - credentials not configured")
                return self._mock_email_response(parameters)
            
            # Extract parameters
            to = parameters.get("to", "")
            subject = parameters.get("subject", "")
            body = parameters.get("body", "")
            
            if not to or not subject or not body:
                return {
                    "status": "error",
                    "message": "Missing required parameters: to, subject, body"
                }
            
            # Set up credentials and service
            credentials = service_account.Credentials.from_service_account_file(
                self.credentials_path, 
                scopes=["https://www.googleapis.com/auth/gmail.send"]
            )
            service = build("gmail", "v1", credentials=credentials)
            
            # Create message
            message = MIMEText(body)
            message["to"] = to
            message["from"] = self.sender_email
            message["subject"] = subject
            
            # Encode message
            encoded_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
            
            # Send message
            result = service.users().messages().send(
                userId="me",
                body={"raw": encoded_message}
            ).execute()
            
            logger.info(f"Email sent: {result.get('id')}")
            
            return {
                "status": "success",
                "message_id": result.get("id"),
                "to": to,
                "subject": subject
            }
            
        except Exception as e:
            logger.error(f"Error sending email: {str(e)}")
            return {
                "status": "error",
                "message": str(e)
            }
    
    def _mock_email_response(self, parameters: Dict[str, Any]) -> Dict[str, Any]:
        """
        Return a mock response for development
        """
        to = parameters.get("to", "")
        subject = parameters.get("subject", "")
        body = parameters.get("body", "")
        
        logger.info(f"Mock email sent to: {to}, subject: {subject}")
        
        return {
            "status": "success",
            "message_id": "mock-message-id-12345",
            "to": to,
            "subject": subject,
            "mock": True
        }