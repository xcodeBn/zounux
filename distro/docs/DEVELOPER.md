# ZounuxOS Developer Documentation

This document provides information for developers who want to build, modify, or contribute to ZounuxOS.

## Table of Contents

1. [Development Setup](#development-setup)
2. [Building ZounuxOS](#building-zounuxos)
3. [Project Structure](#project-structure)
4. [Kernel Configuration](#kernel-configuration)
5. [Package Management](#package-management)
6. [Customization](#customization)
7. [Contributing](#contributing)

## Development Setup

### Requirements

#### Hardware
- 64-bit processor
- 8GB+ RAM (16GB recommended)
- 100GB+ free disk space
- Fast internet connection

#### Software
- Linux-based host system (Ubuntu 22.04 recommended)
- Build tools and dependencies

### Installing Dependencies

```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install kernel build dependencies
sudo apt install -y \
    build-essential \
    bc \
    bison \
    flex \
    libssl-dev \
    libelf-dev \
    libncurses-dev \
    dwarves \
    git \
    fakeroot \
    kernel-package

# Install ISO build dependencies
sudo apt install -y \
    debootstrap \
    squashfs-tools \
    xorriso \
    grub-pc-bin \
    grub-efi-amd64-bin \
    mtools \
    dosfstools \
    isolinux \
    syslinux

# Install development tools
sudo apt install -y \
    python3 \
    python3-pip \
    python3-gi \
    gir1.2-gtk-3.0 \
    vim \
    code
```

### Cloning the Repository

```bash
# Clone ZounuxOS repository
git clone https://github.com/zounux/zounux.git
cd zounux

# The distro files are in the distro/ directory
cd distro
```

## Building ZounuxOS

### Quick Build

```bash
# Build kernel (optional, time-consuming)
sudo ./distro/scripts/build-kernel.sh

# Build ISO image
sudo ./distro/scripts/build-iso.sh

# Find ISO in distro/iso/output/
ls -lh distro/iso/output/
```

### Custom Build

#### 1. Configure Kernel

Edit kernel configuration:
```bash
cd /path/to/kernel
make menuconfig
```

Save custom configuration:
```bash
cp .config distro/config/kernel/custom.config
```

Modify `build-kernel.sh` to use custom config.

#### 2. Customize Packages

Edit package lists:
```bash
# Base system packages
vim distro/packages/base/system-base.list

# Desktop packages
vim distro/packages/desktop/desktop-environment.list

# Applications
vim distro/packages/apps/user-applications.list

# Drivers
vim distro/packages/drivers/hardware-drivers.list
```

#### 3. Customize Desktop

Modify GNOME settings:
```bash
vim distro/desktop/settings/gnome-defaults.conf
```

Edit theme:
```bash
vim distro/desktop/themes/zounux-theme.css
```

#### 4. Build Custom ISO

```bash
sudo ./distro/scripts/build-iso.sh
```

## Project Structure

```
zounux/
├── arch/              # Linux kernel architecture code
├── drivers/           # Linux kernel drivers
├── fs/                # Linux kernel filesystems
├── kernel/            # Linux kernel core
├── ... (other kernel directories)
└── distro/            # ZounuxOS distribution files
    ├── README.md      # Distribution overview
    ├── config/        # Configuration files
    │   ├── kernel/    # Kernel configurations
    │   ├── system/    # System settings
    │   ├── bootloader/# Bootloader configs
    │   └── users/     # Default user configs
    ├── installer/     # Installation system
    │   ├── gui/       # GTK installer
    │   ├── backend/   # Installation logic
    │   └── resources/ # Installer assets
    ├── desktop/       # Desktop environment
    │   ├── themes/    # Custom themes
    │   ├── wallpapers/# Default wallpapers
    │   ├── icons/     # Icon sets
    │   └── settings/  # Desktop settings
    ├── packages/      # Package lists
    │   ├── base/      # Base system
    │   ├── desktop/   # Desktop environment
    │   ├── apps/      # Applications
    │   └── drivers/   # Hardware drivers
    ├── scripts/       # Build scripts
    │   ├── build-kernel.sh  # Kernel build
    │   ├── build-iso.sh     # ISO creation
    │   └── create-usb.sh    # USB creator
    ├── iso/           # ISO build directory
    │   ├── work/      # Build workspace
    │   └── output/    # Final ISOs
    └── docs/          # Documentation
        ├── USER-GUIDE.md
        ├── INSTALLATION.md
        └── DEVELOPER.md
```

## Kernel Configuration

### Default Configuration

Located in: `distro/config/kernel/desktop.config`

Key features enabled:
- Preemptible kernel for better desktop responsiveness
- 1000 Hz timer frequency
- Modern filesystems (ext4, btrfs, xfs, f2fs)
- Graphics drivers (Intel, AMD, NVIDIA)
- Sound support (HDA, USB audio)
- Power management (ACPI, CPU frequency scaling)
- Security features (SELinux, AppArmor, seccomp)

### Custom Kernel Configuration

#### Method 1: menuconfig

```bash
cd /path/to/kernel
make menuconfig
# Make your changes
# Save and exit
cp .config distro/config/kernel/custom.config
```

#### Method 2: Edit Config File

```bash
vim distro/config/kernel/desktop.config
# Add/modify CONFIG options
# Format: CONFIG_OPTION=y/m/n
```

#### Method 3: Using scripts/config

```bash
cd /path/to/kernel
./scripts/config --enable CONFIG_OPTION
./scripts/config --disable CONFIG_OPTION
./scripts/config --module CONFIG_OPTION
```

### Building Custom Kernel

```bash
# Edit build-kernel.sh to use your config
vim distro/scripts/build-kernel.sh

# Build kernel
sudo ./distro/scripts/build-kernel.sh

# Kernel output in distro/iso/kernel/
```

## Package Management

### Package Lists Format

Package lists are simple text files with one package per line:

```
# Comment line
package-name
another-package
# Another comment
```

### Adding Packages

Edit appropriate list file:
```bash
# For base system
echo "htop" >> distro/packages/base/system-base.list

# For desktop
echo "gnome-tweaks" >> distro/packages/desktop/desktop-environment.list

# For applications
echo "gimp" >> distro/packages/apps/user-applications.list
```

### Creating Custom Package Lists

```bash
# Create new list
vim distro/packages/custom/my-packages.list

# Modify build-iso.sh to include your list
vim distro/scripts/build-iso.sh
# Add your list to the installation section
```

### Repository Configuration

The build system uses Ubuntu repositories by default. To use custom repositories:

1. Edit `distro/scripts/build-iso.sh`
2. Find the sources.list section
3. Add your custom repositories

```bash
# In build-iso.sh, find:
cat > /etc/apt/sources.list << EOF
# Add your custom repos here
deb http://your-repo.com/ubuntu jammy main
EOF
```

## Customization

### Desktop Environment

#### Changing Default Desktop

To use KDE Plasma instead of GNOME:

1. Edit `distro/packages/desktop/desktop-environment.list`:
```bash
# Comment out GNOME packages
# gnome-shell
# gnome-session
# gdm3

# Add KDE packages
plasma-desktop
sddm
dolphin
konsole
```

2. Edit `distro/config/system/default-settings.conf`:
```bash
DESKTOP_ENV="kde"
DISPLAY_MANAGER="sddm"
```

3. Rebuild ISO

#### Custom Theme

Edit `distro/desktop/themes/zounux-theme.css` to customize colors and styles.

Color variables:
```css
@define-color zounux_primary #667eea;
@define-color zounux_secondary #764ba2;
@define-color zounux_accent #a855f7;
```

#### Default Applications

Edit GNOME favorites in `distro/desktop/settings/gnome-defaults.conf`:
```ini
[org.gnome.shell]
favorite-apps=['nautilus.desktop', 'firefox.desktop', ...]
```

### Installer Customization

The installer is written in Python with GTK3.

Located in: `distro/installer/gui/installer.py`

#### Branding

Change colors in CSS section:
```python
css = b"""
    .header {
        background: linear-gradient(to right, #YOUR_COLOR1, #YOUR_COLOR2);
    }
"""
```

#### Steps

Add/remove installation steps by modifying:
```python
def __init__(self):
    # Add custom pages
    self.create_custom_page()
```

#### Backend

Installation logic is in:
```python
def run_installation(self):
    # Add custom installation steps
```

### Boot Configuration

#### GRUB Customization

Edit `distro/scripts/build-iso.sh`, find GRUB configuration section:

```bash
cat > "$WORK_DIR/iso/boot/grub/grub.cfg" << 'EOF'
set timeout=10
set default=0

menuentry "ZounuxOS Live" {
    # Customize boot parameters
    linux /boot/vmlinuz boot=live quiet splash custom_param
    initrd /boot/initrd.img
}
EOF
```

#### Boot Parameters

Common parameters:
- `quiet`: Minimal boot messages
- `splash`: Show splash screen
- `nomodeset`: Disable modesetting (graphics issues)
- `acpi=off`: Disable ACPI (compatibility)

### System Defaults

Edit `distro/config/system/default-settings.conf` to change:
- Default hostname
- Timezone
- Locale
- Services
- Security settings
- Power management

## Contributing

### Development Workflow

1. **Fork Repository**
```bash
# Fork on GitHub, then clone your fork
git clone https://github.com/YOUR_USERNAME/zounux.git
cd zounux
```

2. **Create Branch**
```bash
git checkout -b feature/your-feature-name
```

3. **Make Changes**
```bash
# Edit files
vim distro/...

# Test your changes
sudo ./distro/scripts/build-iso.sh
```

4. **Commit Changes**
```bash
git add .
git commit -m "Add: Description of your changes"
```

5. **Push and Create PR**
```bash
git push origin feature/your-feature-name
# Create Pull Request on GitHub
```

### Coding Standards

#### Shell Scripts
- Use `#!/bin/bash`
- Set `set -e` for error handling
- Comment complex sections
- Use functions for organization
- Quote variables: `"$variable"`

#### Python
- Follow PEP 8 style guide
- Use type hints where appropriate
- Document functions with docstrings
- Keep functions focused and small

#### Configuration Files
- Use comments to explain options
- Group related settings
- Provide examples
- Keep consistent formatting

### Testing

#### Test Kernel Build
```bash
sudo ./distro/scripts/build-kernel.sh
# Check for errors
```

#### Test ISO Build
```bash
sudo ./distro/scripts/build-iso.sh
# Verify ISO creation
```

#### Test ISO in VM
```bash
# Using QEMU
qemu-system-x86_64 \
    -m 4G \
    -smp 2 \
    -enable-kvm \
    -cdrom distro/iso/output/zounux-*.iso \
    -boot d
```

#### Test Installation
1. Boot ISO in VM
2. Run full installation
3. Test installed system
4. Verify all features work

### Documentation

When contributing, update relevant documentation:
- Code comments
- README files
- User guides
- Developer docs

### Commit Message Format

```
Type: Short description (50 chars max)

Detailed explanation of changes if needed.
Include motivation and context.

Fixes #123
```

Types:
- `Add`: New feature
- `Fix`: Bug fix
- `Update`: Update existing feature
- `Remove`: Remove feature
- `Docs`: Documentation only
- `Style`: Formatting, no code change
- `Refactor`: Code restructure
- `Test`: Add tests
- `Build`: Build system changes

## Build System Details

### Kernel Build Process

1. Check dependencies
2. Apply ZounuxOS configuration
3. Build kernel image
4. Build kernel modules
5. Create initramfs
6. Copy to output directory

### ISO Build Process

1. Check dependencies and root privileges
2. Prepare workspace
3. Bootstrap base system (debootstrap)
4. Configure system in chroot
5. Install desktop environment
6. Install installer application
7. Apply customizations
8. Create squashfs filesystem
9. Set up bootloader
10. Generate ISO image
11. Calculate checksum

### Build Time Estimates

- Kernel build: 15-60 minutes
- ISO build: 30-90 minutes
- Total: 45-150 minutes

Depends on:
- CPU speed and cores
- Disk speed (SSD recommended)
- Internet speed (for package downloads)
- RAM (affects build parallelism)

## Advanced Topics

### Cross-Building

Building for different architectures:

```bash
# Install cross-compiler
sudo apt install gcc-aarch64-linux-gnu

# Set architecture
export ARCH=arm64
export CROSS_COMPILE=aarch64-linux-gnu-

# Build kernel
make defconfig
make -j$(nproc)
```

### Custom Repositories

Host your own package repository:

1. Create repository structure
2. Build packages
3. Generate Packages file
4. Serve via HTTP
5. Add to sources.list in build script

### Automated Builds

Create CI/CD pipeline:

```yaml
# .gitlab-ci.yml example
build_iso:
  script:
    - sudo ./distro/scripts/build-iso.sh
  artifacts:
    paths:
      - distro/iso/output/*.iso
```

### Debugging

#### Kernel Debug
```bash
# Enable debug symbols
./scripts/config --enable CONFIG_DEBUG_INFO

# Build with debug
make -j$(nproc)
```

#### Installer Debug
```python
# Add logging
import logging
logging.basicConfig(level=logging.DEBUG)
```

#### Chroot Debugging
```bash
# Enter build chroot
sudo chroot distro/iso/work/chroot /bin/bash

# Test commands interactively
```

## Resources

### Linux Kernel
- [kernel.org](https://kernel.org)
- [Linux Kernel Newbies](https://kernelnewbies.org)
- [KernelConfig](https://www.kernelconfig.io)

### Debian/Ubuntu Packaging
- [Debian Wiki](https://wiki.debian.org)
- [Ubuntu Wiki](https://wiki.ubuntu.com)
- [Debian Policy](https://www.debian.org/doc/debian-policy)

### Live System Building
- [Debian Live Manual](https://live-team.pages.debian.net/live-manual)
- [Ubuntu Custom ISO](https://help.ubuntu.com/community/LiveCDCustomization)

### GNOME Development
- [GNOME Developer](https://developer.gnome.org)
- [GTK Documentation](https://docs.gtk.org)

## Support

### Getting Help

- **Documentation**: Read the docs first
- **Issue Tracker**: Search existing issues
- **Forum**: Ask the community
- **IRC**: Real-time chat with developers

### Reporting Bugs

Include:
- Hardware specifications
- Build environment details
- Complete error messages
- Steps to reproduce
- Logs and screenshots

---

**Happy Hacking!** We look forward to your contributions.

*Build something amazing with ZounuxOS!*
