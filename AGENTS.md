# appkit-copilotkit

Agent chats and generated user interfaces for Reflex. One repository, two packages on PyPI
with one version, used by appkit and other apps:

- `components/appkit-a2ui`: A2UI catalogs, compiler, checks, renderer and FastMCP helpers.
  Works alone, so it must never import appkit-copilotkit, a login or a database.
- `components/appkit-copilotkit`: the CopilotKit chat as Reflex components, and its runtime
  in Python. Uses appkit-a2ui, appkit-user, appkit-commons and appkit-mantine.

Usage patterns: agent-plugin/skills/. Notes: docs/developer/.
`agent-plugin/` is the published agent plugin, not a skill of this repository. Update the
skill of a package when its public API changes, then run `task skill:sync` to copy both into
the `jenreh-reflex` plugin.

## Before you write code

- Never guess. If you are unsure about a library, API, tool or behavior, read
  the docs first (Context7 or a matching skill), because training data can be
  out of date. If you still can't confirm it, say so.
- Before you write, change or review Python, load the `python-coding` and
  `python-clean-code` skills. They hold this project's style and design rules.

## Commands

- `task test`: pytest, coverage must stay at 80% or more.
- `task test:examples`: the tests of the example apps.
- `task example:a2ui` and `task example:chat`: start an example from the root.
- `task lint`: ruff (rewrites files), ty and import-linter.
- `task pyi`: generates the stubs again. Run it after a change of component props.
- Add dependencies with `uv add --package <name>`, so uv.lock stays in step.

## Things the code doesn't tell you

- appkit-copilotkit needs Python 3.14, appkit-a2ui supports 3.13. CI tests appkit-a2ui alone
  with only what it declares.
- If import-linter reports a broken contract, fix the import and not the contract.
- The id of the Mantine catalog contains `jenreh/appkit`. Never change it. It is a name, not
  a link, and stored conversations contain it.
- The npm versions are pinned together: `COPILOTKIT_VERSION` in appkit-copilotkit and
  `A2UI_LIB_DEPENDENCIES` in appkit-a2ui. Update both in one commit.
- Every component of `catalog.json` needs a renderer in `a2ui_mantine.jsx`. A test checks it.
- A JSX file that is loaded with `import()` brings its npm packages only if a component
  lists them in `lib_dependencies`. Check new ones in an app that uses nothing else.
- `import appkit_copilotkit` must stay cheap. The components load only when
  `copilotkit` is used, because their import copies files into the app.
- The examples have fixed ports. If Reflex chose another one, the login would refuse the
  chats with the error 403.
- The screenshots in `docs/images` come from the examples. The chats in them use the scripts
  of the tests instead of a model. Make new ones when a page changes.
- Real models are slow and random, so tests use `FunctionModel`. Check a change of a
  prompt or a tool with a real model too.
- appkit creates the tables of the conversations with its own Alembic migration. A changed
  column needs a migration there.
- Grep sibling projects before you remove or rename public API.
- Branch names follow BRANCHING.md, because GitHub rejects others.

## Documentation

- Write pages in `docs/` so that [pypress](https://github.com/jenreh/pypress)
  renders them.
- When you add, rename or remove a page, update `nav` and `sidebar` in
  `docs/pypress.json`, because pypress doesn't do it for you.
- Link to files outside `docs/` with their full GitHub URL, because pypress
  serves only `docs/`.
- Use `> [!NOTE]` alerts, not `:::` containers, which GitHub shows as plain
  text. Put `<name>` placeholders in backticks, or they disappear.

## Security

- No credentials or default passwords in code.
- Don't log secret values, prompts or tool arguments. Never use f-strings in logger calls.
- What a model or an MCP server sends is never trusted. Check it before the browser draws it.
- In workflows, pass GitHub event data to `run:` through `env:`, to prevent
  script injection.
- Pin actions by SHA, images by version and hooks by frozen SHA.

## Commits and releases

- Write Conventional Commits (`<type>(<scope>): <summary>`), because release
  notes and the version number come from them. A hook and CI check this.
- Mark every breaking change with `!` after the type and add a
  `BREAKING CHANGE: <what breaks>` footer. Breaking means a user of the package
  has to change something: a public name or signature, a setting, an extra, or
  stored data that an older version wrote.
- Release with `task release:build` (see docs/developer/release.md). Run
  `task release:suggest` first and show the user the suggested version. Don't
  write release notes by hand.

## Working style

- Work test-driven for every new behavior and bug fix.
- If an existing test fails, fix the code unless the test contradicts the
  intended behavior.
- Keep diffs small. Update README or docs/ when behavior changes.
