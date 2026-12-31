# Contributing

Issues, documentation and code changes are welcome. For a bug, include steps to reproduce it; for a larger change, open an issue first to discuss the approach. Please follow the [Code of Conduct](CODE_OF_CONDUCT.md).

## Set up and test

Install [Hermes Agent](https://hermes-agent.nousresearch.com/docs) 1.1.0 or later, then check out this repository. Run tests from the repository root with the Hermes runtime's Python and pytest installed in that environment. For a standard Hermes installation on Linux or macOS:

```sh
~/.hermes/hermes-agent/venv/bin/python -m pytest tests
```

If your Hermes installation is elsewhere, use its Python instead. The tests look for the Hermes source at `~/.hermes/hermes-agent`; set `HERMES_AGENT_DIR` if it is elsewhere. Some browser tests need additional Node and browser dependencies and are skipped when their prerequisites are missing; check the test summary.

Tests use temporary Hermes homes and clear inherited `HERMES_KANBAN_*` variables. Never run experiments against real boards: when creating or changing Kanban tests, use a temporary home and clear all inherited `HERMES_KANBAN_*` variables before accessing a database. Do not rely on `HERMES_HOME` alone to isolate a board.

## Submit a change

1. Keep changes generic: owner-specific behavior belongs in configuration or outside the plugin, not in defaults, fixtures or documentation. Use fictional data and do not include credentials or private board content.
2. Add or update tests for behavior changes and run the suite. Describe any skipped checks in the pull request.
3. Open a pull request describing the change, why it is needed and how you tested it. Include screenshots for visible changes when useful.

For vulnerabilities, do not open a public issue or pull request with sensitive details. Follow [SECURITY.md](SECURITY.md) for private reporting.
