# ZounuxOS Boot System Documentation

## Overview

ZounuxOS features a modern, beautiful boot system with GRUB bootloader, Plymouth splash screen, and optimal boot configuration.

## Boot Components

### 1. GRUB Bootloader

**Location**: `/boot/grub/`
**Configuration**: `/etc/default/grub`
**Theme**: `/boot/grub/themes/zounux/`

#### Features
- Modern purple gradient theme
- Support for UEFI and Legacy BIOS
- Automatic OS detection (dual-boot ready)
- Clean, user-friendly menu
- Custom background and logo
- 5-second timeout (configurable)

#### Installation

```bash
# Install bootloader
sudo /path/to/distro/scripts/install-bootloader.sh
```

The script automatically:
- Detects UEFI vs BIOS mode
- Installs appropriate GRUB version
- Applies ZounuxOS theme
- Configures Plymouth
- Detects other operating systems
- Optimizes for ThinkPad (if detected)

#### Manual Configuration

Edit `/etc/default/grub`:

```bash
# Boot timeout
GRUB_TIMEOUT=5

# Quiet boot with splash screen
GRUB_CMDLINE_LINUX_DEFAULT="quiet splash"

# Theme
GRUB_THEME="/boot/grub/themes/zounux/theme.txt"

# OS detection
GRUB_DISABLE_OS_PROBER=false
```

Apply changes:
```bash
sudo update-grub
```

### 2. Plymouth Boot Splash

**Location**: `/usr/share/plymouth/themes/zounux/`
**Configuration**: `/etc/plymouth/plymouthd.conf`

#### Features
- Animated boot splash
- Progress bar
- Spinning loader
- Smooth fade transitions
- Consistent branding

#### Set Plymouth Theme

```bash
# List available themes
plymouth-set-default-theme --list

# Set ZounuxOS theme
sudo plymouth-set-default-theme -R zounux

# Update initramfs
sudo update-initramfs -u
```

### 3. Boot Parameters

#### Common Parameters

**Quiet Boot**:
```
quiet splash loglevel=3
```

**Debug Boot**:
```
debug loglevel=7
```

**Safe Graphics**:
```
nomodeset
```

**ThinkPad Specific**:
```
thinkpad_acpi.fan_control=1
```

#### Edit Boot Parameters

**Temporary (this boot only)**:
1. Press `E` in GRUB menu
2. Edit kernel line
3. Press `Ctrl+X` to boot

**Permanent**:
1. Edit `/etc/default/grub`
2. Modify `GRUB_CMDLINE_LINUX_DEFAULT`
3. Run `sudo update-grub`

## Boot Modes

### UEFI Boot

**Features**:
- Faster boot
- Secure Boot support
- GPT partition table
- EFI System Partition (ESP)

**Installation**:
```bash
grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=ZounuxOS
```

**ESP Location**: `/boot/efi` (FAT32, 512MB+)

### Legacy BIOS Boot

**Features**:
- Compatible with older hardware
- MBR partition table
- No secure boot

**Installation**:
```bash
grub-install --target=i386-pc /dev/sdX
```

## Dual Boot Configuration

### With Windows

#### Before Installing ZounuxOS
1. **In Windows**:
   - Disable Fast Startup
   - Disable Secure Boot (if issues)
   - Shrink Windows partition (Disk Management)
   - Create free space for ZounuxOS

2. **During ZounuxOS Installation**:
   - Choose "Install alongside Windows"
   - Or manually partition free space

#### After Installation
- GRUB will show both OSes
- Default: ZounuxOS
- Timeout: 5 seconds
- Windows entry: "Windows Boot Manager"

#### Change Default OS
```bash
# Edit GRUB config
sudo nano /etc/default/grub

# Set default (0 = first entry)
GRUB_DEFAULT=0

# For Windows (usually entry #2)
GRUB_DEFAULT=1

# Update GRUB
sudo update-grub
```

### With Other Linux Distributions

ZounuxOS will automatically detect other Linux installations.

**Manual Entry**:
Edit `/etc/grub.d/40_custom`:
```
menuentry "Other Linux" {
    set root='hd0,gpt2'
    linux /boot/vmlinuz root=/dev/sda2
    initrd /boot/initrd.img
}
```

Update GRUB:
```bash
sudo update-grub
```

## Boot Troubleshooting

### GRUB Not Showing

**Cause**: GRUB not installed or misconfigured

**Solution**:
```bash
# Boot from live USB
# Mount root partition
sudo mount /dev/sdX /mnt

# Reinstall GRUB
sudo grub-install --boot-directory=/mnt/boot /dev/sdX
sudo chroot /mnt update-grub
```

### Black Screen After GRUB

**Cause**: Graphics driver issue

**Solution**:
1. In GRUB, press `E`
2. Add `nomodeset` to kernel line
3. Boot and install proper drivers

### Slow Boot

**Check boot time**:
```bash
systemd-analyze
```

**Check services**:
```bash
systemd-analyze blame
```

**Disable slow services**:
```bash
sudo systemctl disable service-name
```

### Boot Into Recovery

1. In GRUB menu, select "Advanced options"
2. Choose "Recovery mode"
3. Select repair option

## Boot Optimization

### Fast Boot

**Enable**:
```bash
# Edit GRUB
sudo nano /etc/default/grub

# Add
GRUB_TIMEOUT=0
GRUB_HIDDEN_TIMEOUT=0
GRUB_HIDDEN_TIMEOUT_QUIET=true

# Update
sudo update-grub
```

### Parallel Service Startup

Already enabled in ZounuxOS (systemd default).

### Disable Unnecessary Services

```bash
# List enabled services
systemctl list-unit-files --state=enabled

# Disable service
sudo systemctl disable service-name
```

## Kernel Boot Parameters

### Performance
```
intel_pstate=active
```

### Security
```
apparmor=1 security=apparmor
```

### Laptop/ThinkPad
```
thinkpad_acpi.fan_control=1
acpi_osi="!Windows 2012"
```

### Graphics
```
# Intel
i915.enable_guc=3

# AMD
amdgpu.ppfeaturemask=0xffffffff

# NVIDIA
nvidia-drm.modeset=1
```

## Boot Files

### Important Files

| File | Purpose |
|------|---------|
| `/boot/grub/grub.cfg` | GRUB configuration (auto-generated) |
| `/etc/default/grub` | GRUB settings |
| `/etc/grub.d/` | GRUB menu scripts |
| `/boot/vmlinuz-*` | Linux kernel |
| `/boot/initrd.img-*` | Initial RAM disk |
| `/boot/efi/` | UEFI boot files |

### Backup Boot Configuration

```bash
# Backup GRUB config
sudo cp /etc/default/grub /etc/default/grub.backup

# Backup GRUB folder
sudo tar czf grub-backup.tar.gz /boot/grub/
```

### Restore Boot Configuration

```bash
# Restore GRUB config
sudo cp /etc/default/grub.backup /etc/default/grub
sudo update-grub

# Reinstall GRUB (if needed)
sudo grub-install /dev/sdX
```

## Advanced Topics

### Custom Boot Entries

Create `/etc/grub.d/40_custom`:
```bash
menuentry "Memory Test" {
    linux16 /boot/memtest86+.bin
}

menuentry "System Rescue" {
    set root='hd0,gpt1'
    linux /rescue/vmlinuz
    initrd /rescue/initrd.img
}
```

### Boot from ISO

```bash
menuentry "Ubuntu Live" {
    set isofile="/path/to/ubuntu.iso"
    loopback loop $isofile
    linux (loop)/casper/vmlinuz boot=casper iso-scan/filename=$isofile
    initrd (loop)/casper/initrd
}
```

### Secure Boot

**Check Status**:
```bash
mokutil --sb-state
```

**Enable** (if supported):
```bash
# Install signed packages
sudo apt install grub-efi-amd64-signed shim-signed

# Reinstall GRUB
sudo grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=ZounuxOS
```

## Theme Customization

### GRUB Theme

Edit `/boot/grub/themes/zounux/theme.txt`:

```
# Colors
desktop-color: "#1e1e2e"

# Font
title-font: "DejaVu Sans Bold 32"

# Positions
+ boot_menu {
  left = 15%
  top = 25%
  width = 70%
  height = 50%
}
```

Create custom images:
- `background.png` - 1920x1080 background
- `logo.png` - 128x128 logo
- `select_*.png` - Selection highlight

Apply changes:
```bash
sudo update-grub
```

### Plymouth Theme

Edit `/usr/share/plymouth/themes/zounux/zounux.script`:

```javascript
// Change colors
Window.SetBackgroundTopColor(r, g, b);
Window.SetBackgroundBottomColor(r, g, b);
```

Update:
```bash
sudo update-initramfs -u
```

## Support

### Get Help

```bash
# GRUB version
grub-install --version

# Check GRUB configuration
sudo grub-mkconfig -o /dev/null

# Plymouth version
plymouth --version

# Boot log
journalctl -b
```

### Common Issues

See [TROUBLESHOOTING.md](TROUBLESHOOTING.md) for detailed solutions.

---

**ZounuxOS Boot System** - Making boot beautiful and fast!
