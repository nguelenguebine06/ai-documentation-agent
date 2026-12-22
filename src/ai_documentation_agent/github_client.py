import os
from urllib.parse import urlparse

import requests
from dotenv import load_dotenv

load_dotenv()

GITHUB_TOKEN = os.getenv("GITHUB_TOKEN")

GITHUB_API_URL = "https://api.github.com"


def get_github_headers() -> dict:
    if not GITHUB_TOKEN:
        raise ValueError("GITHUB_TOKEN is not configured.")

    return {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {GITHUB_TOKEN}",
        "X-GitHub-Api-Version": "2026-03-10",
    }


def get_authenticated_user() -> dict:
    response = requests.get(
        f"{GITHUB_API_URL}/user",
        headers=get_github_headers(),
        timeout=10,
    )

    response.raise_for_status()

    return response.json()


def get_repository_workflows(owner: str, repo: str) -> dict:
    url = f"{GITHUB_API_URL}/repos/{owner}/{repo}/actions/workflows"

    response = requests.get(
        url,
        headers=get_github_headers(),
        params={"per_page": 100},
        timeout=10,
    )

    response.raise_for_status()

    data = response.json()

    workflows = data["workflows"]
    total_count = data["total_count"]

    status = "CONFIGURED" if total_count > 0 else "NOT_CONFIGURED"

    return {
        "status": status,
        "total_count": total_count,
        "workflows": workflows,
    }


def parse_github_url(repository_url: str) -> tuple[str, str]:
    parsed_url = urlparse(repository_url)

    if parsed_url.hostname != "github.com":
        raise ValueError("The URL must point to github.com.")

    path_parts = parsed_url.path.strip("/").split("/")

    if len(path_parts) != 2 or not all(path_parts):
        raise ValueError("Invalid GitHub repository URL.")

    owner, repo = path_parts

    if repo.endswith(".git"):
        repo = repo[:-4]

    return owner, repo
