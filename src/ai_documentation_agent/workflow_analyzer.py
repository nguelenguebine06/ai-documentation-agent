import re

import yaml


class GitHubWorkflowLoader(yaml.SafeLoader):
    pass


GitHubWorkflowLoader.yaml_implicit_resolvers = {
    key: [(tag, regexp) for tag, regexp in resolvers if tag != "tag:yaml.org,2002:bool"]
    for key, resolvers in yaml.SafeLoader.yaml_implicit_resolvers.items()
}

GitHubWorkflowLoader.add_implicit_resolver(
    "tag:yaml.org,2002:bool",
    re.compile(r"^(?:true|false)$", re.IGNORECASE),
    list("tTfF"),
)


def parse_workflow_yaml(content: str) -> dict:
    result = yaml.load(content, Loader=GitHubWorkflowLoader)

    if not isinstance(result, dict):
        raise ValueError("Workflow YAML must contain a dictionary at its root.")

    return result


def extract_workflow_metadata(workflow: dict) -> dict:
    name = workflow.get("name", "Unnamed workflow")

    triggers = workflow.get("on", {})

    permissions = workflow.get("permissions", {})

    if isinstance(triggers, dict):
        trigger_names = list(triggers.keys())
    elif isinstance(triggers, list):
        trigger_names = triggers
    elif isinstance(triggers, str):
        trigger_names = [triggers]
    else:
        trigger_names = []

    jobs = workflow.get("jobs", {})
    extracted_jobs = []

    for job_id, job_config in jobs.items():
        runner = job_config.get("runs-on")

        if isinstance(runner, str):
            self_hosted = runner == "self-hosted"
        elif isinstance(runner, list):
            self_hosted = "self-hosted" in runner
        else:
            self_hosted = False

        steps = job_config.get("steps", [])
        job_permissions = job_config.get("permissions", {})
        commands = []
        actions = []

        for step in steps:
            if "run" in step:
                commands.append(step["run"])

            if "uses" in step:
                actions.append(step["uses"])

        extracted_jobs.append(
            {
                "id": job_id,
                "runner": runner,
                "steps_count": len(steps),
                "self_hosted": self_hosted,
                "commands": commands,
                "actions": actions,
                "permissions": job_permissions,
            }
        )

    return {
        "name": name,
        "triggers": trigger_names,
        "jobs": extracted_jobs,
        "permissions": permissions,
    }
