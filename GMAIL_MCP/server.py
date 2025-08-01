import asyncio
import os
import base64
from email.mime.text import MIMEText
from fastmcp import FastMCP
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Note: You will need to install the following libraries:
# pip install fastmcp google-api-python-client google-auth-httplib2 google-auth-oauthlib

# To use the Gmail API, you need to create a project in the Google Cloud Console,
# enable the Gmail API, and download your OAuth 2.0 client configuration file.
# Rename this file to 'credentials.json' and place it in the same directory as this script.
# For more information, see: https://developers.google.com/gmail/api/quickstart/python

# If modifying these scopes, delete the file token.json.
SCOPES = ["https://www.googleapis.com/auth/gmail.send"]

mcp = FastMCP(
    name="My MCP Server",
)

def authenticate_gmail():
    """Handles the OAuth2 authentication flow for the Gmail API."""
    creds = None
    # The file token.json stores the user's access and refresh tokens, and is
    # created automatically when the authorization flow completes for the first time.
    if os.path.exists("token.json"):
        print("Found existing 'token.json'. Using stored credentials.")
        creds = Credentials.from_authorized_user_file("token.json", SCOPES)

    # If there are no (valid) credentials available, let the user log in.
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            print("Credentials expired. Refreshing token...")
            creds.refresh(Request())
        else:
            print("No valid credentials found. Starting authentication flow.")
            print("A browser window will open. Please log in with your Google account.")
            flow = InstalledAppFlow.from_client_secrets_file("credentials.json", SCOPES)
            creds = flow.run_local_server(port=0)
        # Save the credentials for the next run
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    
    return creds

@mcp.tool
def send_email(to_email: str, subject: str, body: str) -> str:
    """
    Sends an email using the authenticated user's Gmail account.

    Args:
        to_email (str): The recipient's email address.
        subject (str): The subject of the email.
        body (str): The body of the email.

    Returns:
        str: A success or error message.
    """
    creds = authenticate_gmail()
    
    if not creds:
        return "Authentication failed. Please run the script directly to authenticate."

    try:
        service = build("gmail", "v1", credentials=creds)
        message = MIMEText(body)
        message["to"] = to_email
        message["subject"] = subject
        
        # The sender will be the authenticated user's email address
        create_message = {"raw": base64.urlsafe_b64encode(message.as_bytes()).decode()}

        # Send the email
        send_message = (service.users().messages().send(userId="me", body=create_message).execute())
        
        return f"Email sent successfully. Message ID: {send_message['id']}"

    except HttpError as error:
        return f"An error occurred: {error}"
    

if __name__ == "__main__":
    print("Running the script directly will perform authentication if needed.")
    print("After successful authentication, you can use 'fastmcp dev server.py'.")
    # Perform authentication once before starting the server
    authenticate_gmail()
    print("Authentication complete. Starting the FastMCP server.")
    mcp.run()