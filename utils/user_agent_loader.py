import os
from typing import List


def load_user_agents(project_root: str | None = None) -> List[str]:
    root = project_root or os.getcwd()
    ua_path = os.path.join(root, "services", "user_agent_pc.txt")
    if not os.path.exists(ua_path):
        raise FileNotFoundError(f"User agents file not found: {ua_path}")
    with open(ua_path, "r", encoding="utf-8") as f:
        lines = [line.strip() for line in f.readlines()]
    return [ua for ua in lines if ua]



