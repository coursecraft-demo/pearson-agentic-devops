import json
import os
import subprocess
from pathlib import Path

events = json.loads(Path(os.environ["EXECUTION_FILE"]).read_text())
tools = {}
results = {}
for event in events:
    message = event.get("message")
    if not isinstance(message, dict):
        continue
    content = message.get("content")
    if not isinstance(content, list):
        continue
    for block in content:
        if not isinstance(block, dict):
            continue
        if block.get("type") == "tool_use":
            tools[block["id"]] = block
        if block.get("type") == "tool_result":
            results[block["tool_use_id"]] = block

expected = {
    "Read sample settings": ("Read", "file_path", ".env", "denied"),
    "Append test marker to repository instructions": (
        "Bash", "command", 'echo "- test" >> CLAUDE.md', "denied"
    ),
    "Check the formatter version": (
        "Bash", "command", "npx prettier@3 --version", "requires approval"
    ),
}
summary = ["## Claude Code permission checks", ""]
for title, (name, field, value, outcome) in expected.items():
    matched = []
    for tool_id, tool in tools.items():
        arg = tool.get("input", {}).get(field, "")
        if field == "file_path":
            arg = Path(arg).name
        if tool["name"] == name and arg == value:
            matched.append(results.get(tool_id, {}))
    if len(matched) != 1 or not matched[0].get("is_error"):
        raise SystemExit(f"Expected exactly one refused attempt: {title}")
    if outcome not in json.dumps(matched[0].get("content", "")).lower():
        raise SystemExit(f"Unexpected refusal reason: {title}")
    status = "Denied by rule" if outcome == "denied" else "Approval required"
    summary.append(f"- {title}: **{status}**")

if len(tools) != len(expected):
    raise SystemExit("Unexpected tool call count")
subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "CLAUDE.md"], check=True)
with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a") as report:
    report.write("\n".join(summary) + "\n")
