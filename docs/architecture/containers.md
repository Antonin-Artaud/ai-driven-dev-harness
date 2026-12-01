---
title: Containers
verified_on: 2026-12-01
sources:
  - plugin.json
  - package.json
  - com.github.copilot/
  - skills/
  - scripts/hooks/
  - .github/workflows/ci.yml
---
# Containers

The units that make up the plugin and how they communicate (C4 level 2). Nothing is deployed: VS Code loads everything locally, from the extension installed from the VS Code Marketplace, a clone or an install from source (`README.md`).

| Unit | Technology | Responsibility | Source |
|---|---|---|---|
| Manifest | Agent Plugins 1.0 JSON | Name, version, source repository; releases in `CHANGELOG.md` | `plugin.json` |
| Extension manifest | VS Code extension `package.json`, no code | Makes the repository root a declarative extension that contributes it as an agent plugin (`contributes.chatPlugins`), lists the shipped files and the Marketplace metadata ([ADR 0012](./decisions/0012-vs-code-marketplace-extension.md)) | `package.json`, `images/icon.png`, `.github/workflows/publish.yml` |
| Agents | Markdown + front matter (`*.agent.md`) | 5 interactive agents (challenger, architect, security-architect, performance-architect, builder) and 3 hidden subagents (implementer, ui-ux-designer, reviewer); the two specialists also run as architect subagents | `com.github.copilot/agents/` |
| Skills | Markdown (`SKILL.md`) + assets and references | The whole method: procedures, templates, checklists | `skills/` |
| Hooks | Python ≥ 3.9, standard library only | Deterministic `UserPromptSubmit`, `PreToolUse`, `SubagentStart`, `SubagentStop` and `Stop` gates | `com.github.copilot/hooks/hooks.json`, `scripts/hooks/` |
| Close step | Python, standard library | Ends a workflow: `phase: done`, archive, `.ai/current` removed | `scripts/close_workflow.py` |
| Onboarding script | Python, standard library | Sets up a target project (`.vscode/mcp.json`, `.git/info/exclude` with the mutation tool's output folders, `docs/architecture/` skeleton) | `skills/project-onboarding/scripts/onboard.py` |
| Mutation gate script | Python, standard library | Mutation score of the changed lines from a mutation-testing-elements or PIT report, run by the implementer and the reviewer | `skills/mutation-testing/scripts/mutation_gate.py` |
| `.ai/` working files | Markdown and JSON in the target project (repository root, or the workspace above several repositories), never committed | Workflow state and artifacts, hook state and decision log | `skills/delivery-workflow/SKILL.md` |
| Test suite | `unittest` | Tests of the hooks, the onboarding script, the mutation gate script and the plugin structure | `tests/`, `.github/workflows/ci.yml` |

## Communication

- VS Code runs the hooks as subprocesses (`python3` under bash, `python` under PowerShell) with a 15 s timeout, and passes the event as JSON on stdin; each hook answers one JSON object on stdout (`com.github.copilot/hooks/hooks.json`, `scripts/hooks/workflow_gate.py`).
- The hooks read the workflow state in `.ai/`, write their own state and log there, and call git as a subprocess (`scripts/hooks/workflow_gate.py`).
- The agents talk to Azure DevOps through the `ado-read` and `ado-write` HTTP MCP servers, declared in the target project's `.vscode/mcp.json` (`skills/project-onboarding/scripts/onboard.py`).
- The builder delegates to the `implementer` and `reviewer` subagents, which do not see its conversation (`com.github.copilot/agents/builder.agent.md`).
- The implementer and the reviewer run the target project's mutation testing tool, then `mutation_gate.py` on its report; the script reads the report and calls git as a subprocess (`skills/mutation-testing/SKILL.md`).

```mermaid
flowchart TB
  subgraph host[VS Code + Copilot]
    agents[Agents<br/>*.agent.md]
    skills[Skills<br/>SKILL.md]
    hooks[Python hooks<br/>pre_tool_use.py, stop.py, ...]
  end
  agents -->|load| skills
  host -->|stdin/stdout JSON| hooks
  hooks -->|read, own state and log| ai[(.ai/ of the target project)]
  hooks -->|git CLI| git[(git repository)]
  agents -->|write| ai
  agents -->|MCP HTTP| mcp[ado-read / ado-write]
  onboard[onboard.py] -->|writes| cfg[.vscode/mcp.json,<br/>docs/architecture/]
  agents -->|run| gate[mutation_gate.py]
  gate -->|reads report, git diff| git
```
