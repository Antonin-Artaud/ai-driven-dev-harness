# Releasing on the VS Code Marketplace

The plugin ships as a VS Code extension: `package.json` at the repository root contributes the repository itself as an agent plugin (`"chatPlugins": [{ "path": "./" }]`). Design: [ADR 0012](architecture/decisions/0012-vs-code-marketplace-extension.md).

Azure DevOps Personal Access Tokens can no longer publish (global PATs were retired on 2026-12-01). Publishing goes through **Trusted Publishing**: GitHub Actions proves its identity to the Marketplace with an OIDC token, and no secret is stored in the repository.

## One-time setup

1. **Publisher.** Sign in at <https://marketplace.visualstudio.com/manage> with a Microsoft account, click **Create publisher**, and set the **ID** to `antonin-artaud` (the `publisher` field of `package.json`; it cannot be changed later) and a display **Name**. If the ID is taken, choose another and change `publisher` in `package.json`.
2. **Trusted Publishing policy.** On the publisher page, open **Trusted Publishing**, expand **Create**, and fill in:
   - Policy name: `github-release`
   - Repository owner: `Antonin-Artaud`
   - Repository: `ai-driven-dev-harness`
   - Workflow: `publish.yml`
   - Environment: `vs-marketplace`
3. **GitHub environment (optional but recommended).** In the repository settings, **Environments**, open `vs-marketplace` (created by the first run otherwise) and add yourself as a required reviewer: every publication then waits for your approval.

## First version

Trusted Publishing may not create an extension that does not exist yet. The surest path for the first version is a manual upload:

1. Download the `vsix` artifact of the latest **CI** run on `main` (Actions tab, run, **Artifacts**), or package it locally with Node.js 22: `npx --yes @vscode/vsce@4.1.1 package`.
2. On <https://marketplace.visualstudio.com/manage>, click **New extension**, **Visual Studio Code**, and upload `ai-driven-dev-harness.vsix`.
3. Wait for the verification (a few minutes), then check the page: <https://marketplace.visualstudio.com/items?itemName=antonin-artaud.ai-driven-dev-harness>.

## Every release

1. Bump the same version in `plugin.json` and `package.json` (a test fails when they differ), and give it its section in `CHANGELOG.md`.
2. Merge to `main`, then tag the merge commit and push the tag:
   ```bash
   git tag v0.8.0
   git push origin v0.8.0
   ```
3. The **Publish to the VS Code Marketplace** workflow checks that the tag matches the version, packages the extension, keeps the `.vsix` as an artifact and publishes it (`vsce publish --oidc`). It can also be started by hand from the Actions tab.

A version can be published only once: a fix needs a new version number.

## Checks before a release

- `npx --yes @vscode/vsce@4.1.1 ls` lists only the plugin: `plugin.json`, `com.github.copilot/`, `skills/`, `scripts/`, the icon, `README.md`, `CHANGELOG.md`, `LICENSE` and `package.json`. The CI job **VS Code extension package** fails if tests, docs or caches get in.
- Install the `.vsix` in VS Code (**Extensions: Install from VSIX...**) after removing the clone from `chat.pluginLocations`, open **Chat: Open Customizations**, and check that the plugin, its agents and skills are listed and that a hook runs (`.ai/<slug>/.hooks.json` gets a heartbeat with the new version).
