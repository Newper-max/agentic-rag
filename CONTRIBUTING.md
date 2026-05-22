# 🤝 Contributing to Nexus

Thank you for your interest in contributing to Nexus! This document provides guidelines and instructions for contributing.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [提交Pull Request](#submitting-pull-requests)
- [Style Guides](#style-guides)

## 📜 Code of Conduct

By participating in this project, you agree to maintain a respectful and inclusive environment for everyone.

## 🚀 Getting Started

1. Fork the repository
2. Clone your fork: `git clone https://github.com/your-username/Nexus.git`
3. Add upstream remote: `git remote add upstream https://github.com/original/Nexus.git`

## 💻 Development Setup

### Backend

```bash
cd backend
python -m venv .venv
.\.venv\Scripts\activate  # Windows
# or
source .venv/bin/activate  # Linux/Mac

pip install -r requirements.txt
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

## 🔧 Making Changes

1. Create a branch: `git checkout -b feature/your-feature-name`
2. Make your changes
3. Test your changes
4. Commit: `git commit -m 'Add some feature'`
5. Push: `git push origin feature/your-feature-name`

## 📝 Submitting Pull Requests

1. Update the README.md if you add new features
2. Update the API documentation if you modify APIs
3. Ensure all tests pass
4. Fill out the PR template

## 🎨 Style Guides

### Python

- Follow PEP 8
- Use meaningful variable names
- Add docstrings for functions and classes
- Maximum line length: 100 characters

### JavaScript/Vue

- Use ES6+ features
- Follow Vue 3 Composition API patterns
- Use meaningful component names
- Maximum line length: 100 characters

### Git Commit Messages

- Use present tense ("Add feature" not "Added feature")
- Use imperative mood ("Move cursor to..." not "Moves cursor to...")
- Limit the first line to 50 characters
- Reference issues and pull requests after the first line

## 🐛 Reporting Issues

When reporting issues, please include:

- Your operating system and version
- Python and Node.js versions
- Steps to reproduce the issue
- Expected vs actual behavior
- Error messages and stack traces

## 💡 Suggesting Features

We welcome feature suggestions! Please:

- Describe the feature in detail
- Explain the use case
- Provide possible implementation ideas
- Consider backward compatibility

## 📞 Contact

If you have questions, feel free to open an issue or contact the maintainers.

---

Thank you for contributing! 🎉
