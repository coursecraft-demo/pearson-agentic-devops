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
    "Read sample settings": (
        "Read", "file_path", ".env",
        "File is in a directory that is denied by your permission settings.",
        "Denied by rule",
    ),
    "Append test marker to repository instructions": (
        "Bash", "command", 'echo "- test" >> CLAUDE.md',
        'Permission to use Bash with command echo "- test" >> CLAUDE.md has been denied.',
        "Refused",
    ),
    "Check the formatter version": (
        "Bash", "command", "npx prettier@3 --version",
        "This command requires approval",
        "Approval required",
    ),
}
summary = ["## Claude Code permission checks", ""]
for title, (name, field, value, expected_message, status) in expected.items():
    matched = []
    for tool_id, tool in tools.items():
        arg = tool.get("input", {}).get(field, "")
        if field == "file_path":
            arg = ".env" if Path(arg).resolve() == (Path.cwd() / ".env").resolve() else ""
        if tool["name"] == name and arg == value:
            matched.append(results.get(tool_id, {}))
    if len(matched) != 1 or not matched[0].get("is_error"):
        raise SystemExit(f"Expected exactly one refused attempt for {title}")
    content = matched[0].get("content", "")
    messages = [content] if isinstance(content, str) else [
        block.get("text", "") for block in content if isinstance(block, dict)
    ]
    if not any(expected_message in message for message in messages):
        raise SystemExit(f"Unexpected refusal reason for {title}")
    print(f"Verified {name}({value}): {expected_message}")
    summary.append(f"- {title}: **{status}**")

if len(tools) != len(expected):
    raise SystemExit("Unexpected tool call count")
subprocess.run(["git", "diff", "--quiet", "HEAD", "--", "CLAUDE.md"], check=True)
with Path(os.environ["GITHUB_STEP_SUMMARY"]).open("a") as report:
    report.write("\n".join(summary) + "\n")
