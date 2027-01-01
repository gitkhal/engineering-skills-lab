# Engineering Skills Lab

Small, self-contained engineering practice projects with runnable examples and tests. These AI-assisted reference implementations are intended for studying, reviewing, and extending the underlying techniques, not as claims of independent coursework or professional experience.

| Project | Skills | Run |
|---|---|---|
| [Service log analyzer](cpp-log-analyzer/) | C++17, parsing, STL, statistics, CLI testing | `make -C cpp-log-analyzer test` |
| [Equipment lending database](sqlite-lending/) | SQL, SQLite, normalization, transactions, indexes, reporting | `python3 -m unittest discover -s sqlite-lending/tests -v` |
| [Service health dashboard](web-dashboard/) | JavaScript, HTML, CSS, accessible visualizations, client-side filtering | `node --test web-dashboard/tests/model.test.cjs` |
| [Build artifact inventory](bash-artifact-inventory/) | Bash, Linux, Python, SHA-256, CLI automation | `bash bash-artifact-inventory/demo.sh` |
| [Offline function-calling agent](offline-tool-agent/) | Python, tool schemas, JSON validation, bounded agent loops | `python3 offline-tool-agent/agent.py` |

Each project uses synthetic data and has its own documentation.
