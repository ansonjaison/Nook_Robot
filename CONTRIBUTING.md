# Contributing to Nook

Thanks for taking the time to contribute. Nook is a lightweight, open-source Telegram archival bot &mdash; contributions that keep it focused, minimal, and well-structured are always welcome.

---

## Table of Contents

- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Contribution Workflow](#contribution-workflow)
- [Commit Message Style](#commit-message-style)
- [Code Standards](#code-standards)
- [Reporting Issues](#reporting-issues)
- [Feature Requests](#feature-requests)
- [Pull Request Checklist](#pull-request-checklist)
- [Project Structure](#project-structure)
- [License](#license)

---

## Getting Started

1. **Fork** the repository on GitHub.
2. **Clone** your fork locally:
   ```bash
   git clone https://github.com/ansonjaison/Nook_Robot.git
   cd Nook_Robot
   ```
3. Add the upstream remote so you can pull future changes:
   ```bash
   git remote add upstream https://github.com/ansonjaison/Nook_Robot.git
   ```

---

## Development Setup

### Prerequisites

- Python 3.10+
- A Telegram Bot Token from [@BotFather](https://t.me/botfather)

### Install dependencies

```bash
pip install -r requirements.txt
```

### Configure environment

Create a `.env` file in the project root:

```env
BOT_TOKEN=your_telegram_bot_token_here
ADMIN_IDS=your_telegram_user_id_here
```

> `ADMIN_IDS` is your numeric Telegram user ID (comma-separated for multiple admins). Use [@userinfobot](https://t.me/userinfobot) to find it.

### Run locally

```bash
python bot.py
```

> **Note:** The bot requires an active internet connection and will go offline when the script stops. Use a VPS or cloud service for persistent hosting.

---

## Contribution Workflow

Always work from a **feature branch** &mdash; never commit directly to `main`.

```bash
# 1. Sync your fork with upstream
git fetch upstream
git checkout main
git merge upstream/main

# 2. Create a descriptive feature branch
git checkout -b feat/your-feature-name

# 3. Make your changes, then stage and commit
git add .
git commit -m "feat: short description of what changed"

# 4. Push to your fork
git push origin feat/your-feature-name

# 5. Open a Pull Request on GitHub
#    Base: ansonjaison/Nook_Robot -> main
#    Compare: YOUR_USERNAME/Nook_Robot -> feat/your-feature-name
```

---

## Commit Message Style

Follow [Conventional Commits](https://www.conventionalcommits.org/):

| Prefix | When to use |
|--------|-------------|
| `feat:` | A new feature or command |
| `fix:` | A bug fix |
| `refactor:` | Code change that neither fixes a bug nor adds a feature |
| `docs:` | Documentation only changes |
| `chore:` | Dependency updates, config changes, tooling |
| `perf:` | Performance improvement |
| `test:` | Adding or updating tests |

**Examples:**
```
feat: add /pin command to bookmark files
fix: resolve duplicate entries on album upload
docs: update self-hosting guide in README
refactor: extract search logic into services/search.py
```

Keep the subject line under **72 characters**. Add a body if the change needs context.

---

## Code Standards

- **Python style:** Follow [PEP 8](https://peps.python.org/pep-0008/). Use `snake_case` for variables and functions, `PascalCase` for classes.
- **Async-first:** All handlers must be `async`. Do not use blocking calls inside handlers.
- **Database:** Use the existing `database/` layer. Do not write raw SQL in handlers.
- **No new dependencies** without discussion in an issue first &mdash; keep the requirement footprint small.
- **No print statements** in production paths. Use the `logging` module.
- **Type hints** on all new function signatures where practical.

```python
# Good
async def handle_upload(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    ...

# Avoid
def handle_upload(update, context):
    print("upload received")
    ...
```

---

## Reporting Issues

- **Do not** open a public GitHub issue
- Contact the maintainer via Telegram bot [@AnsonJaison_bot](https://t.me/AnsonJaison_bot) or [GitHub](https://github.com/ansonjaison)
- Include: description, steps to reproduce, potential impact
- Allow reasonable time for a fix before public disclosure

```
**Nook version / commit:**
**Python version:**
**OS / hosting environment:**
**Steps to reproduce:**
**Expected behavior:**
**Actual behavior:**
**Relevant logs (if any):**
```

> Remove any bot tokens, user IDs, or sensitive data before posting logs.

---

## Feature Requests

Open a [GitHub Issue](https://github.com/ansonjaison/Nook_Robot/issues/new) with the label `enhancement`. Describe:

- **What** the feature does
- **Why** it belongs in Nook (fits the "minimal archival tool" scope)
- **How** you imagine it working (command, flow, edge cases)

Features that significantly expand the bot's scope or add heavy dependencies may be declined to keep Nook lightweight.

---

## Pull Request Checklist

Before submitting a PR, confirm:

- [ ] Branch is up to date with `upstream/main`
- [ ] Code follows the style guide above
- [ ] No new runtime dependencies added without prior discussion
- [ ] All existing commands still work (manual smoke test)
- [ ] Commit messages follow Conventional Commits format
- [ ] PR description explains **what** changed and **why**
- [ ] Sensitive data (tokens, IDs) is not included anywhere

---

## Project Structure

```
Nook_Robot/
├── bot.py              # Entry point — registers handlers and starts polling
├── config.py           # Environment variable loading
├── requirements.txt    # Python dependencies
│
├── handlers/           # Telegram update handlers (commands, messages, callbacks)
├── services/           # Business logic (search, archival, permission checks)
├── database/           # SQLite access layer and schema
├── models/             # Data models / type definitions
├── core/               # Shared utilities (rate limiting, helpers)
├── middleware/          # Pre-handler middleware (allowlist checks, logging)
├── callbacks/          # Inline keyboard callback handlers
├── keyboards/          # Inline and reply keyboard builders
├── migrations/         # Database schema migrations
├── cache/              # In-memory cache helpers
│
├── index.html          # Landing page (static, deployed separately)
└── assets/             # Landing page static assets
```

---

## License

By contributing, you agree that your contributions will be licensed under the same [MIT License](./LICENSE) that covers the project.

Before contributing or deploying, read **[LEGAL.md](./LEGAL.md)** for the full Telegram ToS compliance notes, copyright responsibilities, and no-warranty disclaimer.

---

*Nook is built to stay small and purposeful. When in doubt, do less, do it well.*
