---
title: Architecture map
verified_on: 2026-12-01
sources: []
---
# Architecture map

Short, sourced map of the `ai-driven-dev-harness` plugin. Every statement cites the code it comes from; what the code does not prove is marked **To confirm**. The pages are kept up to date in the same pull request as the code they describe.

## Pages

| Page | Covers |
|---|---|
| [Context](./context.md) | Actors, the plugin, external systems |
| [Containers](./containers.md) | Agents, skills, hooks, onboarding script, `.ai/` files |
| [Components](./components.md) | Agents and their tools, skills, hook modules, where new code goes |
| [Integrations](./integrations.md) | Azure DevOps MCP, git, VS Code host; draft PR and review gate flows |
| [Data](./data.md) | `.ai/`, `state.json` and its phases, `review.md` |
| [Security](./security.md) | Identity, hook gates, trust boundaries |
| [Quality](./quality.md) | Limits, hook reliability, tests and CI |
| [Glossary](./glossary.md) | Workflow terms |
| [Decisions](./decisions/) | ADRs 0001–0012 |

## To confirm

- The host sends `UserPromptSubmit` to plugin hooks, and `agent_type` or `agentName` for subagents ([Security](./security.md#known-gaps)).
- VS Code expands `${PLUGIN_ROOT}` in the hook commands of an agent plugin (`com.github.copilot/hooks/hooks.json`); the CI smoke test only checks the commands with the variable set.
- An extension-contributed plugin (`contributes.chatPlugins` in `package.json`) gets the same agents, skills and hooks as the clone in `chat.pluginLocations`, and, in a remote window, `extensionKind: workspace` puts it where its hooks run ([ADR 0012](./decisions/0012-vs-code-marketplace-extension.md)): checked in the VS Code sources, not yet on an installed `.vsix`.
- The display name of the reviewer's Gemini fallback model (`com.github.copilot/agents/reviewer.agent.md`).
- Whether the remote Azure DevOps MCP server can serve Azure DevOps Server (on-premises) ([Security](./security.md#known-gaps)).
- The location and the mutation-testing-elements format of the Stryker.NET JSON report, and whether Infection's `--git-diff-lines` counts uncommitted changes (`skills/mutation-testing/references/tools.md`): checked on StrykerJS and PIT only.

## How to update

- In a delivery: the plan lists the pages to change under **Documentation impact**, and the same pull request updates them.
- Outside a delivery: run the `architecture-mapping` skill with `--refresh`.
