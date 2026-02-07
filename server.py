import os
import requests
from fastapi import FastAPI, HTTPException

app = FastAPI(title="GitHub MCP Server")

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

@app.get("/tools")
def list_tools():
    """
    MCP-style tool discovery
    """
    return {
        "tools": [
            {
                "name": "list_repo_files",
                "description": "List files in a GitHub repository path"
            },
            {
                "name": "read_repo_file",
                "description": "Read a file from a GitHub repository"
            }
        ]
    }

@app.get("/list_repo_files")
def list_repo_files(owner: str, repo: str, path: str = ""):
    url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
    r = requests.get(url, headers=HEADERS)

    if r.status_code != 200:
        raise HTTPException(status_code=500, detail=r.text)

    return r.json()

@app.get("/read_repo_file")
def read_repo_file(owner: str, repo: str, path: str):
    url = f"https://api.github.com/repos/{owner}/{repo}/contents/{path}"
    r = requests.get(url, headers=HEADERS)

    if r.status_code != 200:
        raise HTTPException(status_code=500, detail=r.text)

    return r.json()
