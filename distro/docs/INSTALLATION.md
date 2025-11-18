# ZounuxOS Installation Guide

This guide walks you through installing ZounuxOS on your computer.

## Table of Contents

1. [Before You Begin](#before-you-begin)
2. [System Requirements](#system-requirements)
3. [Preparing Installation Media](#preparing-installation-media)
4. [Installation Process](#installation-process)
5. [Post-Installation](#post-installation)
6. [Dual Boot Setup](#dual-boot-setup)
7. [Troubleshooting](#troubleshooting)

## Before You Begin

### Important Notes

⚠️ **Backup Your Data**: Always backup important files before installing a new operating system.

⚠️ **Check Compatibility**: Verify your hardware is compatible with Linux.

⚠️ **Secure Boot**: May need to be disabled in BIOS for some systems.

### What You'll Need

- USB drive (4GB or larger)
- ZounuxOS ISO image
- 30 minutes of time
- Internet connection (recommended)

## System Requirements

### Minimum Requirements

- **Processor**: 64-bit dual-core processor (2 GHz)
- **RAM**: 2 GB
- **Storage**: 20 GB available space
- **Graphics**: OpenGL 2.0 capable graphics card
- **Display**: 1024x768 resolution
- **Boot**: UEFI or BIOS

### Recommended Requirements

- **Processor**: 64-bit quad-core processor (2.5 GHz or faster)
- **RAM**: 4 GB or more
- **Storage**: 40 GB or more SSD
- **Graphics**: Modern GPU with OpenGL 3.0+
- **Display**: 1920x1080 or higher
- **Internet**: Broadband connection

### Supported Hardware

#### Processors
- Intel Core 2 Duo or newer
- AMD Athlon 64 or newer
- ARM64 (limited support)

#### Graphics
- Intel HD Graphics (most models)
- AMD Radeon (most models)
- NVIDIA GeForce (most models with appropriate drivers)

#### Network
- Most WiFi cards supported
- Ethernet always supported
- Bluetooth 4.0+

## Preparing Installation Media

### Downloading ZounuxOS

1. Visit [zounux.org/download](http://zounux.org/download)
2. Download the latest ISO image
3. Verify checksum (SHA256):
   ```bash
   sha256sum zounux-1.0.0-amd64.iso
   ```

### Creating Bootable USB

#### On Linux

Using `dd`:
```bash
sudo dd if=zounux-1.0.0-amd64.iso of=/dev/sdX bs=4M status=progress && sync
```
Replace `/dev/sdX` with your USB device (e.g., `/dev/sdb`).

⚠️ **Warning**: Double-check the device name! Wrong device will erase that disk!

Using Startup Disk Creator:
1. Open Startup Disk Creator
2. Select the ISO file
3. Select USB drive
4. Click "Make Startup Disk"

#### On Windows

Using Rufus:
1. Download Rufus from [rufus.ie](https://rufus.ie)
2. Insert USB drive
3. Select ZounuxOS ISO
4. Choose "GPT" partition scheme for UEFI
5. Click "Start"

Using Etcher:
1. Download Etcher from [balena.io/etcher](https://balena.io/etcher)
2. Select ISO image
3. Select USB drive
4. Click "Flash"

#### On macOS

Using `dd`:
1. Open Terminal
2. Find USB device: `diskutil list`
3. Unmount: `diskutil unmountDisk /dev/diskX`
4. Write image:
   ```bash
   sudo dd if=zounux-1.0.0-amd64.iso of=/dev/rdiskX bs=4m
   ```
5. Eject: `diskutil eject /dev/diskX`

## Installation Process

### Booting from USB

1. **Insert USB drive** into your computer
2. **Restart** your computer
3. **Enter boot menu**:
   - Dell: F12
   - HP: F9 or Esc
   - Lenovo: F12
   - Acer: F12
   - ASUS: F8 or Esc
4. **Select USB drive** from boot menu
5. **Boot ZounuxOS Live**

### BIOS Settings

If USB won't boot:

1. Enter BIOS/UEFI (usually F2, F10, or Del during startup)
2. Disable **Secure Boot** (if needed)
3. Enable **USB Boot**
4. Change **Boot Order** (USB first)
5. Save and exit

### Live Session

Once booted, you'll see the ZounuxOS desktop:

- Test the system without installing
- Check hardware compatibility
- Connect to WiFi
- When ready, launch **Install ZounuxOS** from desktop

### Step-by-Step Installation

#### 1. Welcome Screen

- Read the welcome message
- Click **Next** to continue

#### 2. Language Selection

- Choose your preferred language
- This affects system language and locale
- Click **Next**

#### 3. Location & Timezone

- Select your region and city
- This sets your timezone
- Click **Next**

#### 4. Keyboard Layout

- Select your keyboard layout
- Test in the provided field
- Click **Next**

#### 5. Installation Type

**Option A: Erase Disk and Install (Recommended for Beginners)**
- Erases entire disk
- Automatic partitioning
- Easiest option
- ⚠️ All data will be lost!

**Option B: Manual Partitioning (Advanced)**
- Create custom partitions
- For dual-boot setups
- Requires knowledge of partitioning

**Recommended Partition Scheme (Manual):**
- `/boot/efi`: 512 MB (FAT32) - for UEFI systems
- `/`: 30+ GB (ext4) - root partition
- `swap`: 4-8 GB (swap) - for hibernation
- `/home`: Remaining space (ext4) - user files

Click **Next** after selection

#### 6. User Account Setup

Create your user account:
- **Full Name**: Your display name
- **Username**: Login name (lowercase, no spaces)
- **Computer Name**: Your PC's network name
- **Password**: Strong password
- **Confirm Password**: Re-enter password

Tips:
- Use a strong password (8+ characters, mixed case, numbers)
- Remember this password!
- Choose a memorable computer name

Click **Next**

#### 7. Review Summary

Review your choices:
- Language and location
- Keyboard layout
- Disk and partitions
- User account

Click **Install** to begin installation

⚠️ **Last Chance**: This is your last opportunity to cancel!

#### 8. Installation Progress

The installer will:
1. Partition the disk
2. Format partitions
3. Install base system
4. Install desktop environment
5. Install applications
6. Configure bootloader
7. Set up user account

This takes 10-30 minutes depending on your hardware.

☕ **Grab a coffee!** The installation will run automatically.

#### 9. Installation Complete

- Click **Restart Now**
- Remove USB drive when prompted
- System will reboot into ZounuxOS

## Post-Installation

### First Boot

1. **Login**: Enter your password
2. **Welcome Tour**: Optional tour of features
3. **System Updates**: Check for updates
4. **Additional Drivers**: Install if needed

### Essential First Steps

#### 1. Update System

Open Terminal (`Ctrl + Alt + T`):
```bash
sudo apt update && sudo apt upgrade -y
```

#### 2. Install Additional Drivers

Some hardware needs proprietary drivers:
```bash
sudo ubuntu-drivers autoinstall
```

Or use GUI:
- Settings → Additional Drivers
- Select recommended driver
- Apply changes and reboot

#### 3. Configure System Settings

- Display resolution: Settings → Display
- Sound output: Settings → Sound
- Power settings: Settings → Power
- Privacy settings: Settings → Privacy

#### 4. Install Additional Software

Open Software Center and install:
- Web browsers
- Office tools
- Media players
- Development tools
- Games

#### 5. Set Up Backups

Configure automatic backups:
1. Open **Backups** application
2. Choose backup location
3. Select folders to backup
4. Set schedule
5. Run first backup

## Dual Boot Setup

### Installing Alongside Windows

#### Before Installation

1. **Backup Windows**: Always backup important data
2. **Defragment Disk**: Run Windows defragmentation
3. **Disable Fast Startup**:
   - Control Panel → Power Options
   - Choose what power buttons do
   - Disable "Turn on fast startup"
4. **Create Free Space**:
   - Use Windows Disk Management
   - Shrink Windows partition
   - Leave at least 30GB unallocated

#### During Installation

1. Choose **Manual Partitioning**
2. Select free space
3. Create partitions:
   - `/boot/efi`: Use existing Windows EFI partition
   - `/`: 30+ GB (ext4)
   - `swap`: 4-8 GB
   - `/home`: Remaining space (ext4)
4. Install bootloader to EFI partition
5. Complete installation

#### After Installation

GRUB bootloader will show both operating systems:
- ZounuxOS (default)
- Windows Boot Manager

To change default:
```bash
sudo nano /etc/default/grub
```
Edit `GRUB_DEFAULT=0` (0 = first entry)
Update GRUB:
```bash
sudo update-grub
```

### Installing Alongside macOS

1. **Backup macOS**: Time Machine backup
2. **Partition Disk**: Use Disk Utility
3. **Install rEFInd**: Boot manager for macOS
4. **Follow standard installation**
5. **Select manual partitioning**

## Troubleshooting

### Installation Fails

**Problem**: Installer crashes or freezes

**Solutions**:
1. Verify ISO checksum
2. Recreate USB drive
3. Try different USB port
4. Check RAM with memtest86+
5. Try "Safe Graphics" boot option

### Cannot Boot After Installation

**Problem**: Computer boots to old OS or black screen

**Solutions**:
1. Check boot order in BIOS
2. Ensure USB is removed
3. Disable Secure Boot
4. Repair bootloader:
   ```bash
   sudo grub-install /dev/sda
   sudo update-grub
   ```

### Graphics Issues

**Problem**: Low resolution or blank screen

**Solutions**:
1. Boot with `nomodeset` parameter
2. Install graphics drivers after boot
3. Use integrated graphics initially
4. Check for BIOS updates

### WiFi Not Working

**Problem**: No WiFi networks detected

**Solutions**:
1. Check if WiFi is hardware-enabled (laptop switch)
2. Install WiFi drivers:
   ```bash
   sudo apt install linux-firmware
   ```
3. Use USB WiFi adapter temporarily
4. Connect via Ethernet for driver installation

### Slow Installation

**Problem**: Installation taking very long

**Causes**:
- Slow USB drive
- Slow hard drive
- Verification processes

**Normal Duration**: 15-45 minutes depending on hardware

### Partition Errors

**Problem**: Cannot create partitions

**Solutions**:
1. Ensure disk has free space
2. Remove all partitions if doing clean install
3. Check disk health with SMART tools
4. Try different disk

## Getting Help

### Support Resources

- **Documentation**: [docs.zounux.org](http://docs.zounux.org)
- **Forum**: [forum.zounux.org](http://forum.zounux.org)
- **IRC**: #zounux on Libera.Chat
- **Wiki**: [wiki.zounux.org](http://wiki.zounux.org)

### Reporting Bugs

Found a bug during installation?

1. Visit [github.com/zounux/issues](http://github.com/zounux/issues)
2. Search existing issues
3. Create new issue with:
   - Hardware specifications
   - Installation method
   - Error messages
   - Screenshots if possible

---

**Welcome to ZounuxOS!** Enjoy your new operating system.

*Happy Computing!*
