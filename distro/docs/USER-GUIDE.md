# ZounuxOS User Guide

Welcome to ZounuxOS! This guide will help you get started with your new operating system.

## Table of Contents

1. [Getting Started](#getting-started)
2. [Desktop Overview](#desktop-overview)
3. [Applications](#applications)
4. [System Settings](#system-settings)
5. [File Management](#file-management)
6. [Software Installation](#software-installation)
7. [Troubleshooting](#troubleshooting)

## Getting Started

### First Login

When you first log in to ZounuxOS, you'll be greeted with a clean, modern desktop environment. Take a moment to familiarize yourself with the interface.

### Initial Setup

1. **Check for Updates**: Open the Software Center and check for system updates
2. **Connect to WiFi**: Click the network icon in the top-right corner
3. **Set Your Timezone**: Open Settings → Date & Time
4. **Customize Appearance**: Open Settings → Appearance

## Desktop Overview

### Top Bar

The top bar contains:
- **Activities**: Click to see open windows and search
- **App Menu**: Current application menu
- **System Menu**: Network, sound, power, and settings (top-right)

### Dock (Left Side)

Quick access to your favorite applications:
- File Manager (Nautilus)
- Web Browser (Firefox)
- Terminal
- Software Center
- Office Suite

### Workspaces

Use multiple workspaces to organize your work:
- Switch: `Super + Page Up/Down`
- Move window: `Super + Shift + Page Up/Down`

### Keyboard Shortcuts

| Shortcut | Action |
|----------|--------|
| `Super` | Open Activities overview |
| `Super + Tab` | Switch between applications |
| `Alt + Tab` | Switch between windows |
| `Super + D` | Show desktop |
| `Super + L` | Lock screen |
| `Super + Q` | Close window |
| `Ctrl + Alt + T` | Open terminal |

## Applications

### Included Applications

#### Productivity
- **LibreOffice**: Complete office suite (Writer, Calc, Impress)
- **Gedit**: Text editor
- **Calendar**: Manage your schedule
- **Calculator**: Quick calculations

#### Internet
- **Firefox**: Web browser
- **Thunderbird**: Email client
- **Telegram**: Messaging

#### Media
- **VLC**: Media player for all formats
- **Rhythmbox**: Music player and library
- **Cheese**: Webcam application

#### Graphics
- **GIMP**: Image editing
- **Inkscape**: Vector graphics
- **Eye of GNOME**: Image viewer

#### Utilities
- **Files**: File manager
- **Terminal**: Command line
- **Disk Usage Analyzer**: See disk space usage
- **System Monitor**: View system resources

## System Settings

Access Settings from the system menu (top-right) or search for "Settings".

### Important Settings

#### Display
- Adjust resolution and scaling
- Configure multiple monitors
- Night Light for reduced eye strain

#### Sound
- Input/output device selection
- Volume controls
- Test speakers

#### Network
- WiFi connections
- VPN setup
- Proxy configuration

#### Power
- Battery optimization (laptops)
- Power saving settings
- Suspend and screen blank timing

#### Privacy
- Location services
- Usage statistics
- File history

## File Management

### Using Files (Nautilus)

The file manager helps you organize and access your files.

#### Sidebar Locations
- **Home**: Your personal files
- **Desktop**: Files on your desktop
- **Documents**: Document storage
- **Downloads**: Downloaded files
- **Pictures**: Image storage
- **Videos**: Video storage
- **Music**: Audio files

#### File Operations
- **Copy**: `Ctrl + C`
- **Paste**: `Ctrl + V`
- **Cut**: `Ctrl + X`
- **Undo**: `Ctrl + Z`
- **Select All**: `Ctrl + A`
- **New Folder**: `Ctrl + Shift + N`

#### Searching Files
- Click the search icon or press `Ctrl + F`
- Type your search term
- Filter by type or date

## Software Installation

### Using Software Center

The easiest way to install software:

1. Open **Software** from the dock or Activities
2. Browse categories or search for apps
3. Click an app to see details
4. Click **Install**
5. Wait for installation to complete

### Using Terminal (Advanced)

Update package list:
```bash
sudo apt update
```

Install a package:
```bash
sudo apt install package-name
```

Remove a package:
```bash
sudo apt remove package-name
```

Search for packages:
```bash
apt search keyword
```

### Flatpak Support

ZounuxOS supports Flatpak for additional software:

Enable Flathub:
```bash
flatpak remote-add --if-not-exists flathub https://flathub.org/repo/flathub.flatpakrepo
```

Install a Flatpak:
```bash
flatpak install flathub app.name
```

## Updating Your System

### Automatic Updates

ZounuxOS checks for updates automatically. You'll be notified when updates are available.

### Manual Updates

Using Software Center:
1. Open **Software**
2. Go to **Updates** tab
3. Click **Update All**

Using Terminal:
```bash
sudo apt update && sudo apt upgrade -y
```

## Backup Your Data

### Using Backups (Déjà Dup)

1. Open **Backups** from Applications
2. Set backup location (external drive or cloud)
3. Choose folders to backup
4. Set schedule (daily, weekly, monthly)
5. Run first backup

## Troubleshooting

### System is Slow

1. Check resource usage: Open System Monitor
2. Close unnecessary applications
3. Restart your computer
4. Check for updates

### WiFi Not Working

1. Check if WiFi is enabled (top-right menu)
2. Restart Network Manager:
   ```bash
   sudo systemctl restart NetworkManager
   ```
3. Check driver installation:
   ```bash
   sudo ubuntu-drivers autoinstall
   ```

### Sound Not Working

1. Check volume levels (not muted)
2. Verify output device in Settings → Sound
3. Restart PulseAudio:
   ```bash
   pulseaudio -k
   ```

### Screen Resolution Issues

1. Open Settings → Display
2. Try different resolutions
3. Update graphics drivers:
   ```bash
   sudo ubuntu-drivers autoinstall
   ```

### Application Won't Start

1. Try starting from terminal to see errors
2. Check if dependencies are installed
3. Reinstall the application
4. Check system logs:
   ```bash
   journalctl -xe
   ```

## Getting Help

### Resources

- **Documentation**: `/usr/share/doc/zounux/`
- **Community Forums**: [forums.zounux.org](http://forums.zounux.org)
- **Bug Reports**: [github.com/zounux/issues](http://github.com/zounux/issues)

### Built-in Help

- Press `F1` in most applications for help
- Use `man` command in terminal: `man command-name`
- Check application documentation: `--help` flag

### Community Support

Join our community:
- Forum discussions
- Live chat
- Social media

## Tips & Tricks

### Productivity Tips

1. **Use Multiple Workspaces**: Organize different tasks
2. **Master Keyboard Shortcuts**: Work faster
3. **Pin Favorite Apps**: Right-click → Add to Favorites
4. **Use Search**: Press `Super` and start typing

### Customization

- Change theme: Tweaks → Appearance
- Install extensions: extensions.gnome.org
- Customize keyboard shortcuts: Settings → Keyboard
- Change fonts: Tweaks → Fonts

### Performance

- Enable ZRAM for better memory management
- Use lightweight alternatives for resource-intensive apps
- Clean package cache: `sudo apt autoclean`
- Remove unused packages: `sudo apt autoremove`

## Privacy & Security

### Best Practices

1. **Keep System Updated**: Always install security updates
2. **Use Strong Passwords**: Mix letters, numbers, symbols
3. **Enable Firewall**: Pre-configured and enabled
4. **Be Careful with sudo**: Only use when necessary
5. **Verify Downloads**: Check checksums when possible

### Encryption

For sensitive data, consider:
- Full disk encryption (set during installation)
- Encrypted home directory
- Password manager (GNOME Keyring included)

---

**Congratulations!** You're now ready to enjoy ZounuxOS. Have fun exploring!

*Need more help? Check the FAQ or contact support.*
