import os
import requests
import base64
from dotenv import load_dotenv

load_dotenv()

ORG_URL = os.getenv("AZURE_DEVOPS_ORG_URL")
PROJECT = os.getenv("AZURE_DEVOPS_PROJECT")
PAT = os.getenv("AZURE_DEVOPS_PAT")

def create_bug(title, description):
    """
    Creates a bug work item in Azure DevOps.
    """
    if not all([ORG_URL, PROJECT, PAT]):
        print("Azure DevOps credentials missing.")
        return None

    url = f"{ORG_URL}/{PROJECT}/_apis/wit/workitems/$Bug?api-version=7.1"
    
    headers = {
        "Content-Type": "application/json-patch+json"
    }
    
    # Basic Auth with PAT
    auth = ('', PAT)
    
    data = [
        {
            "op": "add",
            "path": "/fields/System.Title",
            "value": title
        },
        {
            "op": "add",
            "path": "/fields/System.Description",
            "value": description
        },
        {
            "op": "add",
            "path": "/fields/Microsoft.VSTS.Common.Priority",
            "value": 2
        }
    ]
    
    try:
        response = requests.post(url, json=data, headers=headers, auth=auth)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        print(f"Error creating bug in Azure DevOps: {e}")
        if response is not None:
             print(response.text)
        return None
