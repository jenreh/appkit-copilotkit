# Developer guide

## Set up

You need [uv](https://docs.astral.sh/uv/) and [Task](https://taskfile.dev).
The dev container has both.

```sh
task init
```

| Command | Does |
| --- | --- |
| `task example:a2ui`, `task example:chat` | Start an [example](../examples/index.md) |
| `task test` | Runs the tests of the packages with coverage |
| `task test:examples` | Runs the tests of the examples |
| `task lint` | Formats the code, checks the types and the [import rules](architecture.md#import-rules) |
| `task pyi` | Generates the [stubs](#stubs) again |
| `task pre-commit` | Runs every hook, including the secret scan |

`task --list` shows all commands.

## Rules

- appkit-copilotkit supports Python 3.14 and newer, appkit-a2ui 3.13 and newer.
- Coverage stays at 80% or more.
- appkit-a2ui works alone. See [Import rules](architecture.md#import-rules).
- Commits follow Conventional Commits, branch names follow
  [BRANCHING.md](https://github.com/jenreh/appkit-copilotkit/blob/main/BRANCHING.md).

## Try a change

The [examples](../examples/index.md) use the packages of your checkout. Python changes work after
a restart. Look at a change of a JSX file in the browser, because the tests don't run it.

To use the checkout in another app, name both packages in its `pyproject.toml`:

```toml
[tool.uv.sources]
appkit-a2ui = { workspace = "<path to your checkout>" }
appkit-copilotkit = { workspace = "<path to your checkout>" }
```

## Stubs

Reflex creates the arguments of a component at runtime, so editors can't see them. The `.pyi`
files next to the components describe them. Run `task pyi` after a change and commit the result.

## Preview the documentation

The pages are rendered by [pypress](https://github.com/jenreh/pypress). Run
`uv run pypress docs`. Update `docs/pypress.json` when you add a page.

## Skills

`agent-plugin/skills/` has one skill per package. Update the skill when the public API changes.
`task skill:sync` copies both into the plugin `jenreh-reflex` of a local checkout of
agent-skills. Review and commit the result there.

## History

The packages were developed in [appkit](https://github.com/jenreh/appkit) under `components/` and
moved here with their history.
