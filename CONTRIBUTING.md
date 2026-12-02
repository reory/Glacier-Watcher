# Contributing to Glacier Watcher 🏔️

Thank you for your interest in contributing to **Glacier Watcher**! We welcome contributions from developers, domain experts, and open-source enthusiasts.

---

## 🚀 Getting Started

**Fork the Repository** on GitHub.
**Clone your fork** locally:

```bash
git clone https://github.com/reory/glacier_watcher.git
cd glacier_watcher
```

### Set up the virtual environment using uv:

```Bash
uv venv
# Activate:
# macOS/Linux: 
source .venv/bin/activate
# Windows: 
.venv\Scripts\activate
uv sync
```

### Initialise Reflex:

```Bash
uv run reflex init
```

### 🛠️ Development Workflow

Code Style & Quality: 
We strictly enforce code quality using ruff. Before submitting any code, run:

```Bash
uv run ruff check .
```

### Branching Strategy: 

Create a descriptive feature branch for your changes:

```Bash
git checkout -b feature/your-feature-name
```

---

## 📋 Pull Request Guidelines

- Ensure all linter checks pass (uv run ruff check .).

- Keep Pull Requests focused—prefer smaller, self-contained PRs over large multi-feature changes.

- Include a clear title and description detailing what your changes accomplish and why.

- If your PR resolves an existing issue, reference it in the PR description (e.g., Fixes #12).

---

## 💡 Roadmap & Feature Ideas

Looking for somewhere to start? 
Check out the Roadmap Features listed in the README.md or browse open issues on GitHub.

Thank you for helping build accessible, open-source early warning tools!
