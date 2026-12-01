---
title: 0012 — Distribute the plugin as a VS Code extension on the Marketplace
status: accepted
date: 2026-12-01
supersedes: none
---
# 0012 — Distribute the plugin as a VS Code extension on the Marketplace

## Context
Until 0.7.0, the plugin was installed from a local clone declared in `chat.pluginLocations`, or with **Chat: Install Plugin From Source** (`README.md`). The owner asked to publish it on the Visual Studio Marketplace, so that it installs, and updates, from the Extensions view. The Marketplace only hosts VS Code extensions (`.vsix`), and an agent plugin is not one. An extension can ship agent plugins through the `contributes.chatPlugins` contribution point: a list of `{ "path", "when" }` entries, each the root of a plugin inside the extension; VS Code refuses a path that resolves outside the extension and reads each root with its usual plugin parsers, as for a folder of `chat.pluginLocations`. The VS Code 1.114 sources already have it; the Agent Plugins 1.0 manifest (`plugin.json` with the agent-plugins.org `$schema`) is in the 1.138 sources, not in 1.128. On 2026-12-01 Azure DevOps retired global Personal Access Tokens, which `vsce` used to publish; the Marketplace now offers Trusted Publishing from GitHub Actions (OIDC) and Microsoft Entra ID.

## Decision
- **Declarative extension at the repository root.** `package.json` makes the repository root an extension whose only contribution is `"chatPlugins": [{ "path": "./" }]`: the extension root is the plugin root, so the plugin layout, `${PLUGIN_ROOT}` and the hooks do not change. No `main`, no activation events, no dependencies: no extension code runs.
- **Same identity as the plugin.** `name` and `version` follow `plugin.json`; a test fails when they differ. The publisher is `antonin-artaud`. `engines.vscode` is `^1.138.0`. `extensionKind` is `workspace`, so in a remote window the plugin sits next to the repositories, git and Python its hooks need (to confirm on a remote window).
- **Allowlist packaging.** The `files` field of `package.json` ships `plugin.json`, the agents, hooks, skills and scripts by file type, the icon, `CHANGELOG.md` and `LICENSE`; tests, docs, CI and caches stay out. A test fails when a plugin file has a type the allowlist does not ship; the CI packages the `.vsix` on every pull request and checks its content.
- **Trusted Publishing.** `.github/workflows/publish.yml` publishes on a `v<version>` tag with `vsce publish --oidc`, from the `vs-marketplace` environment; no token is stored. The first version may be uploaded by hand from the publisher page. Steps: `docs/releasing.md`.
- **The other install paths stay.** A local clone in `chat.pluginLocations` remains the way to work on the plugin itself.

## Consequences
- Users install and update the plugin from the Extensions view; VS Code updates it with the other extensions.
- A user who also declares a clone in `chat.pluginLocations` gets the agents twice: one of the two has to go (`README.md`, Troubleshooting).
- Each release bumps `package.json` and `plugin.json` together, and a Marketplace version can never be published twice.
- A license is required to publish: the repository is under MIT (`LICENSE`).
- The plugin is only as available as `contributes.chatPlugins`, which VS Code does not list in its contribution points reference yet: to confirm on each VS Code release until it is.

## Alternatives considered
- **A plugin marketplace (git repository with a `marketplace.json`)**, or a submission to `github/awesome-copilot`: the native channel for agent plugins, also read by the Copilot CLI, but it is not the VS Code Marketplace the owner asked for; it can be added later without changing the plugin.
- **An extension with code that writes `chat.pluginLocations`**: changes the user's settings, and the path changes with every version.
- **`contributes.chatSkills` and agent contributions only:** a skill entry points to one `SKILL.md` without its scripts and assets, and hooks are not covered.
- **Moving the plugin to a sub-folder of the extension:** the same result with every path of the repository changed.
- **Publishing with Microsoft Entra ID (`--azure-credential`):** needs an Azure subscription and a managed identity added to the publisher; Trusted Publishing needs neither.
