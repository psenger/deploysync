# Contributing to DeploySync

Thank you for your interest in contributing to DeploySync! This document provides guidelines and instructions for contributing.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Code Standards](#code-standards)
- [Testing](#testing)
- [Submitting Changes](#submitting-changes)
- [Priority Areas](#priority-areas)

## Code of Conduct

We are committed to providing a welcoming and inclusive environment. Please be respectful and constructive in all interactions. We welcome contributors of all experience levels.

**Our standards:**
- Be respectful and inclusive
- Provide constructive feedback
- Focus on what's best for the project
- Show empathy towards others

## Getting Started

### Prerequisites

- Python 3.8 or higher
- Git
- A GitHub account

### Development Setup

1. **Fork the repository**

   Click the "Fork" button on GitHub to create your own copy.

2. **Clone your fork**

   ```bash
   git clone https://github.com/YOUR_USERNAME/deploysync.git
   cd deploysync
   ```

3. **Create a virtual environment**

   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

4. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   pip install -e .
   ```

5. **Verify installation**

   ```bash
   python -c "import deploysync; print(deploysync.__version__)"
   pytest
   ```

## Making Changes

### Branch Naming

Create descriptive branch names:

```bash
# Features
git checkout -b feature/add-cli-interface
git checkout -b feature/yaml-config-support

# Bug fixes
git checkout -b fix/drift-calculation-edge-case
git checkout -b fix/env-variable-parsing

# Documentation
git checkout -b docs/improve-api-reference
git checkout -b docs/add-examples

# Refactoring
git checkout -b refactor/simplify-detector-logic
```

### Commit Messages

Follow conventional commit format:

```
<type>(<scope>): <description>

[optional body]

[optional footer]
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `test`: Adding or updating tests
- `refactor`: Code refactoring
- `style`: Formatting changes
- `chore`: Maintenance tasks

**Examples:**

```bash
feat(detector): add support for array comparison
fix(config): handle empty ignore_keys list
docs(readme): add batch detection example
test(models): add edge case tests for ConfigDrift
refactor(detector): extract comparison logic to separate method
```

## Code Standards

### Style Guide

- Follow [PEP 8](https://pep8.org/) style guidelines
- Maximum line length: 100 characters
- Use 4 spaces for indentation (no tabs)

### Type Hints

Use type hints for all public functions and methods:

```python
def detect_drift(
    self,
    source_env: Environment,
    target_env: Environment
) -> ConfigDrift:
    """Detect drift between two environments."""
    ...
```

### Docstrings

Use docstrings for all public classes and methods:

```python
def calculate_drift_percentage(
    self,
    source: Dict[str, Any],
    target: Dict[str, Any],
    differences: List[Dict[str, Any]]
) -> float:
    """Calculate drift percentage based on configuration differences.

    Args:
        source: Source configuration dictionary
        target: Target configuration dictionary
        differences: List of detected differences

    Returns:
        Drift percentage as a float between 0.0 and 100.0

    Raises:
        ValueError: If configurations are invalid
    """
    ...
```

### Code Organization

- Keep functions focused and single-purpose
- Limit function length to ~50 lines
- Use meaningful variable names
- Add comments for complex logic only

## Testing

### Running Tests

```bash
# Run all tests
pytest

# Run with verbose output
pytest -v

# Run specific test file
pytest tests/test_detector.py

# Run specific test class
pytest tests/test_models.py::TestEnvironment

# Run specific test
pytest tests/test_models.py::TestEnvironment::test_create_valid_environment
```

### Coverage Requirements

```bash
# Run with coverage report
pytest --cov=deploysync --cov-report=term-missing
```

**Minimum coverage requirements:**
- Core modules (`models.py`, `detector.py`, `config.py`): **80%**
- Overall project: **70%**

### Writing Tests

- All new features must include tests
- Bug fixes must include regression tests
- Use descriptive test names
- Follow the existing test structure

**Test structure example:**

```python
class TestDriftDetector:
    """Tests for DriftDetector class."""

    def test_detect_drift_identical_configs(self, default_config):
        """Test that identical configurations produce zero drift."""
        detector = DriftDetector(default_config)
        # ... test implementation

    def test_detect_drift_with_differences(self, default_config):
        """Test drift detection with configuration differences."""
        detector = DriftDetector(default_config)
        # ... test implementation
```

## Submitting Changes

### Pull Request Process

1. **Update your branch**

   ```bash
   git fetch upstream
   git rebase upstream/main
   ```

2. **Run tests locally**

   ```bash
   pytest
   pytest --cov=deploysync
   ```

3. **Push your changes**

   ```bash
   git push origin your-branch-name
   ```

4. **Create a Pull Request**

   - Use a clear, descriptive title
   - Reference any related issues
   - Describe what changes you made and why

### Pull Request Template

```markdown
## Description

[Describe your changes]

## Type of Change

- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Refactoring
- [ ] Other (describe)

## Testing

- [ ] Tests pass locally
- [ ] New tests added (if applicable)
- [ ] Coverage maintained/improved

## Checklist

- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated (if needed)
```

### Review Process

1. A maintainer will review your PR
2. Address any feedback or requested changes
3. Once approved, your PR will be merged

## Priority Areas

We especially welcome contributions in these areas:

### High Priority

- **CLI Interface** — Command-line tool for drift detection
- **YAML/JSON Config** — File-based configuration support
- **Documentation** — Improvements and examples

### Medium Priority

- **Integration Tests** — End-to-end testing scenarios
- **Performance** — Optimization for large configurations
- **Error Messages** — Improved user-facing error messages

### Good First Issues

- Add docstrings to existing code
- Improve test coverage
- Fix typos in documentation
- Add usage examples

## Questions?

If you have questions about contributing:

1. Check existing [issues](https://github.com/psenger/deploysync/issues)
2. Open a new issue with your question
3. Tag it with the `question` label

---

Thank you for contributing to DeploySync!
