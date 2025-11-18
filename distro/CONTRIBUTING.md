# Contributing to ZounuxOS

Thank you for your interest in contributing to ZounuxOS! This document provides guidelines and instructions for contributing to the project.

## Table of Contents

1. [Code of Conduct](#code-of-conduct)
2. [Getting Started](#getting-started)
3. [How to Contribute](#how-to-contribute)
4. [Development Workflow](#development-workflow)
5. [Coding Standards](#coding-standards)
6. [Testing](#testing)
7. [Documentation](#documentation)
8. [Community](#community)

## Code of Conduct

### Our Pledge

We are committed to providing a welcoming and inclusive environment for everyone, regardless of:
- Age, body size, disability, ethnicity
- Gender identity and expression
- Level of experience
- Nationality, personal appearance, race, religion
- Sexual identity and orientation

### Our Standards

**Positive behaviors:**
- Using welcoming and inclusive language
- Being respectful of differing viewpoints
- Accepting constructive criticism gracefully
- Focusing on what's best for the community
- Showing empathy towards others

**Unacceptable behaviors:**
- Harassment, trolling, or insulting comments
- Public or private harassment
- Publishing others' private information
- Other unprofessional conduct

### Enforcement

Project maintainers will enforce these standards and may take appropriate action, including warning or temporary/permanent bans.

Report violations to: conduct@zounux.org

## Getting Started

### Prerequisites

Before contributing, ensure you have:
- Linux-based development environment
- Git installed and configured
- Basic understanding of Linux systems
- GitHub account

### Setting Up Development Environment

1. **Fork the Repository**
   ```bash
   # Fork on GitHub, then clone
   git clone https://github.com/YOUR_USERNAME/zounux.git
   cd zounux
   ```

2. **Add Upstream Remote**
   ```bash
   git remote add upstream https://github.com/zounux/zounux.git
   git remote -v
   ```

3. **Install Dependencies**
   ```bash
   sudo apt update
   sudo apt install -y build-essential git debootstrap squashfs-tools xorriso
   # See docs/DEVELOPER.md for complete list
   ```

4. **Verify Setup**
   ```bash
   # Try building kernel
   ./distro/scripts/build-kernel.sh --help
   ```

## How to Contribute

### Ways to Contribute

#### Code Contributions
- Bug fixes
- New features
- Performance improvements
- Code refactoring
- Build system improvements

#### Non-Code Contributions
- Documentation improvements
- Bug reports
- Feature requests
- Testing and QA
- Translations
- Design and artwork
- Community support

### What to Work On

#### Good First Issues
Look for issues tagged with:
- `good-first-issue`
- `beginner-friendly`
- `documentation`
- `help-wanted`

#### High Priority Areas
- Hardware driver support
- Performance optimization
- Accessibility features
- Security improvements
- Bug fixes

## Development Workflow

### 1. Find or Create an Issue

Before starting work:
- Check if an issue exists
- If not, create one describing the problem/feature
- Discuss your approach in the issue
- Wait for maintainer feedback

### 2. Create a Branch

```bash
# Update your fork
git checkout main
git fetch upstream
git merge upstream/main

# Create feature branch
git checkout -b feature/your-feature-name
```

Branch naming conventions:
- `feature/description` - New features
- `fix/description` - Bug fixes
- `docs/description` - Documentation
- `refactor/description` - Code refactoring
- `test/description` - Testing improvements

### 3. Make Changes

```bash
# Make your changes
vim distro/...

# Test your changes
sudo ./distro/scripts/build-iso.sh

# Commit changes
git add .
git commit -m "Type: Description"
```

### 4. Write Good Commit Messages

Format:
```
Type: Short description (50 chars max)

Longer explanation if needed. Wrap at 72 characters.
Explain what and why, not how.

Fixes #123
Relates to #456
```

Types:
- `Add`: New feature or file
- `Fix`: Bug fix
- `Update`: Modify existing feature
- `Remove`: Delete feature or file
- `Docs`: Documentation only
- `Style`: Formatting, no code change
- `Refactor`: Code restructure
- `Test`: Add or modify tests
- `Build`: Build system changes
- `CI`: Continuous integration changes

Examples:
```bash
git commit -m "Add: Support for additional WiFi drivers

Include firmware packages for Realtek and Broadcom WiFi adapters
to improve out-of-box hardware support.

Fixes #234"
```

```bash
git commit -m "Fix: Installer crash on manual partitioning

Handle edge case where user creates partition without mount point.
Add validation before proceeding to next step.

Fixes #567"
```

### 5. Keep Your Branch Updated

```bash
# Regularly sync with upstream
git fetch upstream
git rebase upstream/main
```

If conflicts occur:
```bash
# Resolve conflicts in your editor
# After resolving:
git add .
git rebase --continue
```

### 6. Push Your Changes

```bash
git push origin feature/your-feature-name
```

### 7. Create Pull Request

1. Go to your fork on GitHub
2. Click "Pull Request"
3. Fill out the PR template:
   - Description of changes
   - Related issues
   - Testing done
   - Screenshots (if UI changes)
4. Submit PR

### PR Title Format
```
Type: Brief description

Examples:
Add: WiFi driver support for Realtek adapters
Fix: Installer partition validation
Update: GNOME default settings
Docs: Improve installation guide
```

### PR Description Template
```markdown
## Description
Brief description of changes

## Related Issues
Fixes #123
Relates to #456

## Changes Made
- Change 1
- Change 2
- Change 3

## Testing
- [ ] Built kernel successfully
- [ ] Built ISO successfully
- [ ] Tested in VM
- [ ] Tested on real hardware
- [ ] All features work as expected

## Screenshots
(if applicable)

## Checklist
- [ ] Code follows style guidelines
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] No breaking changes (or documented)
```

### 8. Code Review

- Respond to reviewer feedback promptly
- Make requested changes in new commits
- Push updates to same branch
- Be open to suggestions
- Ask questions if unclear

### 9. Merge

Once approved:
- Maintainer will merge your PR
- Your contribution is live!
- Delete your branch

## Coding Standards

### Shell Scripts

```bash
#!/bin/bash
# Description of script
# Author: Your Name

set -e  # Exit on error

# Constants in UPPER_CASE
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

# Functions with descriptive names
function do_something() {
    local param=$1

    # Quote variables
    echo "Processing: $param"

    # Use [[ ]] for tests
    if [[ -f "$param" ]]; then
        echo "File exists"
    fi
}

# Main execution
main() {
    do_something "$@"
}

main "$@"
```

### Python

```python
#!/usr/bin/env python3
"""
Module description.

Author: Your Name
"""

import sys
from typing import List, Optional


class MyClass:
    """Class description."""

    def __init__(self, param: str) -> None:
        """Initialize the class."""
        self.param = param

    def do_something(self, value: int) -> bool:
        """
        Do something with value.

        Args:
            value: The value to process

        Returns:
            True if successful, False otherwise
        """
        return True


def main() -> None:
    """Main entry point."""
    pass


if __name__ == "__main__":
    main()
```

### Configuration Files

```ini
# ZounuxOS Configuration File
# Description of this config

[Section]
# Comment explaining option
option_name=value

# Another option
another_option=value
```

### Documentation

Use Markdown for all documentation:

```markdown
# Title

Brief description.

## Section

Detailed information.

### Subsection

- Bullet points
- Clear explanations

```bash
# Code examples with syntax highlighting
command --option
```

**Important notes** in bold.

*Emphasis* in italics.
```

## Testing

### Before Submitting

1. **Build Testing**
   ```bash
   # Test kernel build
   sudo ./distro/scripts/build-kernel.sh

   # Test ISO build
   sudo ./distro/scripts/build-iso.sh
   ```

2. **VM Testing**
   ```bash
   # Test in QEMU
   qemu-system-x86_64 \
       -m 4G \
       -smp 2 \
       -enable-kvm \
       -cdrom distro/iso/output/zounux-*.iso
   ```

3. **Installation Testing**
   - Boot ISO in VM
   - Complete installation
   - Test all features
   - Check for errors

4. **Functionality Testing**
   - Test new features work
   - Verify bug fixes
   - Check no regressions
   - Test edge cases

### Test Checklist

- [ ] Code compiles without errors
- [ ] No new warnings introduced
- [ ] ISO boots successfully
- [ ] Installer works correctly
- [ ] System runs stable
- [ ] No performance degradation
- [ ] Documentation accurate

## Documentation

### When to Update Docs

Update documentation when:
- Adding new features
- Changing behavior
- Fixing bugs that affect usage
- Improving existing docs
- Adding examples

### Documentation Locations

- `/distro/README.md` - Distribution overview
- `/distro/docs/USER-GUIDE.md` - User documentation
- `/distro/docs/INSTALLATION.md` - Installation guide
- `/distro/docs/DEVELOPER.md` - Developer documentation
- `/distro/CONTRIBUTING.md` - This file
- Code comments - Inline documentation

### Documentation Style

- Clear and concise
- Beginner-friendly language
- Include examples
- Use proper formatting
- Test all commands
- Keep updated

## Community

### Communication Channels

- **Forum**: https://forum.zounux.org
- **IRC**: #zounux on Libera.Chat
- **Matrix**: #zounux:matrix.org
- **Mailing List**: dev@lists.zounux.org
- **Social Media**: @zounuxos

### Getting Help

- Read existing documentation first
- Search closed issues for solutions
- Ask in community channels
- Be patient and respectful
- Provide enough context

### Helping Others

- Answer questions on forum
- Help with bug triage
- Review pull requests
- Improve documentation
- Welcome newcomers

## Recognition

### Contributors

All contributors are recognized:
- Listed in CONTRIBUTORS.md
- Mentioned in release notes
- Credits in about dialog
- Hall of fame on website

### Becoming a Maintainer

Active contributors may be invited to become maintainers:
- Consistent quality contributions
- Community involvement
- Good communication
- Understanding of project goals

## Legal

### License Agreement

By contributing, you agree that:
- Your contributions are your original work
- You have rights to submit the contribution
- Contributions are under project licenses:
  - Code: GPL-2.0
  - Documentation: CC BY-SA 4.0
  - Artwork: CC BY-SA 4.0

### Signed Commits

We encourage signed commits:
```bash
# Set up GPG key
gpg --gen-key

# Configure git
git config --global user.signingkey YOUR_KEY_ID
git config --global commit.gpgsign true

# Commit with signature
git commit -S -m "Your message"
```

## Questions?

### FAQ

**Q: How long until my PR is reviewed?**
A: Usually within a week. Be patient during busy periods.

**Q: Can I work on multiple issues?**
A: Yes, but finish existing PRs first.

**Q: What if I disagree with review feedback?**
A: Discuss respectfully. Explain your reasoning.

**Q: Can I add dependencies?**
A: Only if necessary. Discuss in issue first.

**Q: How do I become a maintainer?**
A: Contribute regularly, help community, show commitment.

### Still Have Questions?

- Check documentation
- Ask on forum
- Join IRC/Matrix
- Email: dev@zounux.org

## Thank You!

Thank you for contributing to ZounuxOS! Every contribution, no matter how small, makes a difference. Together we're building something great!

---

**Happy Contributing!**

*ZounuxOS Team*
