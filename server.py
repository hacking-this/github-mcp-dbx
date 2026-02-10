import os
import requests
from fastapi import FastAPI, HTTPException
import subprocess

ALLOWED_REPOS = {
    "hacking-this/github-mcp-dbx"
}


BASE_REPO_DIR = "/tmp/repos"
os.makedirs(BASE_REPO_DIR, exist_ok=True)


app = FastAPI(title="GitHub MCP Server")

GITHUB_TOKEN = os.environ.get("GITHUB_TOKEN")

HEADERS = {
    "Authorization": f"token {GITHUB_TOKEN}",
    "Accept": "application/vnd.github+json"
}

@app.get("/tools")
def list_tools():
    return {
        "tools": [
            {"name": "list_repo_files", "description": "List files in a GitHub repository"},
            {"name": "read_repo_file", "description": "Read a file from a GitHub repository"},
            {"name": "clone_repo", "description": "Clone a GitHub repository"},
            {"name": "pull_repo", "description": "Pull latest changes from repo"},
            {"name": "commit_and_push", "description": "Commit and push changes to repo"}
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

def run_cmd(cmd, cwd=None):
    result = subprocess.run(
        cmd,
        cwd=cwd,
        shell=True,
        capture_output=True,
        text=True
    )
    if result.returncode != 0:
        raise HTTPException(status_code=500, detail=result.stderr)
    return result.stdout

@app.post("/clone_repo")
def clone_repo(owner: str, repo: str):
    repo_path = os.path.join(BASE_REPO_DIR, repo)

    if os.path.exists(repo_path):
        return {"status": "already_cloned", "path": repo_path}

    clone_url = f"https://{GITHUB_TOKEN}@github.com/{owner}/{repo}.git"
    run_cmd(f"git clone {clone_url}", cwd=BASE_REPO_DIR)

    return {"status": "cloned", "path": repo_path}

@app.post("/pull_repo")
def pull_repo(repo: str):
    repo_path = os.path.join(BASE_REPO_DIR, repo)

    if not os.path.exists(repo_path):
        raise HTTPException(status_code=404, detail="Repo not cloned")

    output = run_cmd("git pull", cwd=repo_path)
    return {"status": "pulled", "output": output}

@app.post("/commit_and_push")
def commit_and_push(repo: str, message: str, branch: str = "bot/update"):
    repo_path = os.path.join(BASE_REPO_DIR, repo)

    if not os.path.exists(repo_path):
        raise HTTPException(status_code=404, detail="Repo not cloned")

    # create / switch branch
    run_cmd(f"git checkout -B {branch}", cwd=repo_path)

    # check if anything changed
    status = run_cmd("git status --porcelain", cwd=repo_path)
    if not status.strip():
        return {"status": "no_changes"}

    run_cmd("git add .", cwd=repo_path)
    run_cmd(f'git commit -m "{message}"', cwd=repo_path)
    output = run_cmd(f"git push -u origin {branch}", cwd=repo_path)

    return {
        "status": "pushed",
        "branch": branch,
        "output": output
    }


    # commit may fail if nothing changed
    status = run_cmd("git status --porcelain", cwd=repo_path)
    if not status.strip():
        return {"status": "no_changes"}

    run_cmd(f'git commit -m "{message}"', cwd=repo_path)


    output = run_cmd("git push", cwd=repo_path)
    return {"status": "pushed", "output": output}

