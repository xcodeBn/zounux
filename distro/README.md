# ZounuxOS - A Modern Linux Distribution for Everyone

![Version](https://img.shields.io/badge/version-1.0.0--alpha-blue)
![License](https://img.shields.io/badge/license-GPL--2.0-green)

## Overview

ZounuxOS is a user-friendly Linux distribution designed for everyday users. Built on the latest Linux kernel, it combines ease of use with powerful features and a modern, beautiful interface.

## Key Features

- **Easy Installation**: Graphical installer with step-by-step guidance
- **Modern UI**: Beautiful, intuitive desktop environment
- **Hardware Detection**: Automatic driver installation and configuration
- **Pre-installed Apps**: Everything you need out of the box
- **Regular Updates**: Secure and stable with automatic updates
- **Beginner Friendly**: Designed for users new to Linux
- **Fast Performance**: Optimized kernel and system configuration

## Architecture

ZounuxOS consists of several key components:

- **Kernel**: Custom-configured Linux kernel optimized for desktop use
- **Init System**: systemd for fast boot times and service management
- **Package Manager**: APT-based system with custom repository
- **Desktop Environment**: Custom themed GNOME/KDE Plasma
- **Display Manager**: GDM/SDDM with custom login screen
- **Installer**: Calamares-based graphical installer

## Directory Structure

```
distro/
├── config/          # System and kernel configurations
├── installer/       # Installation system
├── desktop/         # Desktop environment customization
├── packages/        # Package lists and repositories
├── scripts/         # Build and deployment scripts
├── iso/            # ISO image generation
└── docs/           # Documentation
```

## Building ZounuxOS

### Prerequisites

- Build system running Linux
- At least 20GB free disk space
- 4GB RAM minimum
- Internet connection

### Build Commands

```bash
# Build the kernel
./distro/scripts/build-kernel.sh

# Build the ISO
./distro/scripts/build-iso.sh

# Create bootable USB
./distro/scripts/create-usb.sh /dev/sdX
```

## Installation

1. Download the ISO image
2. Create bootable USB drive
3. Boot from USB
4. Follow the graphical installer
5. Enjoy ZounuxOS!

## System Requirements

### Minimum
- 64-bit processor
- 2GB RAM
- 20GB disk space
- Graphics card with OpenGL 2.0

### Recommended
- Multi-core 64-bit processor
- 4GB+ RAM
- 40GB+ disk space
- Modern graphics card with OpenGL 3.0+

## Contributing

We welcome contributions! Please see our contributing guidelines.

## License

ZounuxOS is released under GPL-2.0 license, same as the Linux kernel.

## Support

- Documentation: `/distro/docs/`
- Issues: Report via GitHub
- Community: Join our forums

---

Built with ❤️ for everyday users
