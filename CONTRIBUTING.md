# Contributing to QueueAssist
QueueAssist is a project
developed for CEN4010.

## Development Setup

1. Clone the repository.
2. Create and activate a Python virtual environment.
3. Install dependencies from requirements.txt.
4. Configure environment variables using .env.example.
5. Run the automated test suite.
6. Launch the Streamlit application.

See README.md for detailed installation instructions.

## Development Guidelines

- Follow the existing modular architecture.
- Keep Python code readable and maintainable.
- Use concise comments without unnecessary decorative formatting.
- Keep business logic separate from the user interface.
- Preserve centralized authorization checks.
- Validate AI-generated outputs before using them.
- Maintain human oversight of recommendations.
- Use meaningful variable and function names.
- Document significant architectural changes.

## Testing Requirements

Before committing changes, run:

```bash
python -m pytest -v
```

For coverage analysis, run:

```bash
python -m pytest --cov=src --cov-report=term-missing
```

New functionality should include relevant automated tests.

Bug fixes should include regression tests when appropriate.

## Security Guidelines

- Never commit API keys or credentials.
- Never commit the private .env file.
- Never use real customer information.
- Never bypass authorization controls.
- Never allow AI recommendations to replace human authority.
- Avoid storing sensitive information in audit records.

## AI-Assisted Development

AI tools may be used to assist with development, debugging,
testing, and documentation.

AI-generated suggestions must be reviewed and tested before
being incorporated into the project.

Significant AI contributions, revisions, rejected suggestions,
and limitations should be recorded in docs/ai_assistance_log.md.

## Git Commit Guidelines

Use descriptive commit messages that explain the purpose
of each change.

Examples:

- Implement customer queue management
- Add authorization regression tests
- Improve AI fallback validation
- Update architecture documentation

Avoid committing generated files, local databases,
virtual environments, or private configuration files.

## Project Scope

QueueAssist is a single-user educational prototype.
Production deployment and real customer data processing
are outside the current project scope.
