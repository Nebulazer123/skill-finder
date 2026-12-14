<div align="center">
  <img src="assets/skill-finder-logo-512.png" alt="" width="88" height="88">
  <h1>Skill Finder</h1>
  <p>Skill Finder helps Codex and Claude Code find the right skill, plugin, or tool for a task. It checks your installed tools and project files first, then searches GitHub, the web, and skill and package registries as needed.</p>
  <p>It reads source code, tests, and documentation to compare what each option can do, what it costs, and how to set it up. You get a recommendation with links to the evidence and a reason to choose the closest alternative.</p>
  <a href="#install-in-codex"><img src="assets/logos/install-codex-cloud.svg" alt="Install in Codex" height="40"></a>
  <a href="#install-in-claude-code"><img src="assets/logos/install-claude-code-button.svg" alt="Install in Claude Code" height="40"></a>
</div>

## Install

Choose your app to install the community plugin for Codex and Claude Code. The first command adds this repository as a plugin source. The second installs Skill Finder.

<a id="install-in-codex"></a>

### <img src="assets/logos/codex-cloud-color.png" alt="" width="24" height="24" align="absmiddle"> Install In Codex

```sh
codex plugin marketplace add Nebulazer123/skill-finder
codex plugin add skill-finder@skill-finder
codex plugin list | grep skill-finder
```

Open a new chat, select Skill Finder from the plugin picker and describe what you want to do. In Codex you can also mention the skill with `$skill-finder`.

<a id="install-in-claude-code"></a>

### <img src="assets/logos/claude-code-color.svg" alt="" width="24" height="24" align="absmiddle"> Install In Claude Code

```sh
claude plugin marketplace add Nebulazer123/skill-finder
claude plugin install skill-finder@skill-finder
claude plugin list | grep skill-finder
```

Type `/skill-finder` and select the plugin skill from autocomplete. [Claude Code lists plugin skills](https://code.claude.com/docs/en/skills) under `/skill-finder:skill-finder`.

**Check the result.** The plugin should be enabled in your host. Try the [example search](#example-search) below. Look for a recommendation, a link to the feature that matters, and a reason to switch. A listing alone only tells you the plugin is available.

## What you need

The local checks use Python 3.10+, Git and ripgrep (`rg`). Start with public sources or local files. Other services are [optional](skills/skill-finder/references/dependency-and-capability-readiness.md). A comparison doesn't authorize installing the winner, linking accounts, spending money or posting issues.

For a harder decision, ask for a **deep evaluation**. Your agent checks original sources, looks for conflicting evidence and records what it couldn't verify. See the [report format](examples/recommendation-output-shape.md) or follow a [worked example through the source code](evaluation/results/connected-binaryen/report.md).

## Verify the package

From a checkout, run these checks with Python 3 and npm available.

```sh
python3 skills/skill-finder/scripts/evidence_engine.py doctor --json
npm test
npm run check:plugin-package
```

The first command checks local tools. The tests check saved examples and behavior. The 20 saved cases describe past outcomes. They do not measure live accuracy. The last command checks that both plugin packages match the [source skill](skills/skill-finder/SKILL.md). To test the four public services live, run `SKILL_FINDER_LIVE_TESTS=1 npm test`.

## Example search

Here’s how Skill Finder answered a real request about writing a README for a public GitHub repository.

> Find the best skill to make good README files for public-facing GitHub repos.

**Where it looked.** Skill Finder checked the installed skills first. It found no dedicated README tool, so it searched GitHub for skill files and READMEs, then checked the web and skill marketplaces. It narrowed more than 20 candidates to five and inspected the strongest options.

**What it picked.** [readme-craft](https://github.com/motiful/readme-craft#readme) includes templates for open-source projects and a [45-point review checklist](https://github.com/motiful/readme-craft/blob/main/references/quality-checklist.md). The deciding feature was the review step. It asks the agent to read the page as a first-time visitor and flag anything that makes the project hard to understand or use.

**When the choice changes.** If you want a first draft generated directly from a repository URL or local folder, [ReadmeAI](https://github.com/eli64s/readme-ai#readme) is the better fit.

[How it was built](HOW_THIS_SKILL_WAS_BUILT.md) · [Changes in 1.4.0](CHANGELOG.md) · [Contributing](CONTRIBUTING.md) · [MIT license](LICENSE)
