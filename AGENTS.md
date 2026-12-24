# Working on Keturah

Keturah describes what a model can call in a product, once, in a form that is also MCP. It is useful by itself. [Abigail](https://github.com/gellsmore-svg/Abigail) and
[Jethro](https://github.com/gellsmore-svg/Jethro) are among its present or intended consumers.

Read [BUILD-NEXT.md](BUILD-NEXT.md) for the current direction. It is the only one. [`docs/history/`](docs/history) holds earlier
directions, which explain decisions and give no instructions.

## Principles

- Describe capabilities and enforce the host's boundary. Discovery of a capability is not permission to use it.
- Start from the latest `main` and open a pull request. Graham decides merges to `main`. Do not force-push or reset others' work.
- Change the product model only through SCL's model service. Never claim an approval that nobody gave.
- Say what was really run, and keep failed attempts. Add no unattended work or recurring model cost without being asked.

## Checks

```bash
pip install -e ".[dev]" ruff
ruff check src tests
pytest -q
```
