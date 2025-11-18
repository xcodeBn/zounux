# ZounuxOS System Tools

Comprehensive suite of system management utilities designed for everyday users.

## Overview

ZounuxOS includes a powerful set of graphical tools for system management, making Linux administration intuitive and accessible to everyone.

## Available Tools

### 1. Task Manager
**File**: `task-manager/zounux-taskmanager.py`
**Launch**: Applications → System → Task Manager

#### Features
- Real-time process monitoring
- CPU and memory usage tracking
- Process management (end, kill processes)
- System performance statistics
- Process details and information
- Multiple tabs: Processes, Performance, System Info
- Search and filter processes
- Sortable columns
- Process state visualization

#### Usage
- **View Processes**: Browse all running processes with CPU/memory usage
- **End Process**: Right-click process → End Process (graceful termination)
- **Kill Process**: Right-click process → Force Kill (immediate termination)
- **Process Details**: Click "Details" to view comprehensive process information
- **Performance**: View real-time CPU, memory, swap, and disk usage
- **System Info**: View system specifications and configuration

#### Keyboard Shortcuts
- `Ctrl+F`: Search processes
- `F5`: Refresh

---

### 2. Network Manager
**File**: `network-manager/zounux-network.py`
**Launch**: Applications → System → Network Manager

#### Features
- WiFi network management
- Ethernet configuration
- VPN setup and management
- Network statistics
- DNS configuration
- Proxy settings
- Hostname management
- Connection monitoring

#### Tabs

**WiFi**
- Enable/disable WiFi
- Scan for networks
- Connect to networks
- View signal strength
- Manage saved networks

**Ethernet**
- View interface status
- Configure IP settings
- Manage connections

**VPN**
- Add VPN connections
- Connect/disconnect VPNs
- Manage VPN profiles

**Settings**
- Set hostname
- Configure DNS servers
- Set up proxy

**Statistics**
- Network traffic monitoring
- Bytes sent/received
- Packet statistics
- Error and drop counts

#### Usage
- **Connect to WiFi**: WiFi tab → Select network → Enter password → Connect
- **Configure DNS**: Settings tab → Enter DNS servers → Apply
- **Add VPN**: VPN tab → Add VPN → Enter details → Save
- **View Stats**: Statistics tab → Monitor network usage

---

### 3. Package Manager
**File**: `package-manager/zounux-packages.py`
**Launch**: Applications → System → Package Manager

#### Features
- Browse available packages
- Install/remove software
- Update system
- Search packages
- Category browsing
- Package details
- Update notifications
- Cache management

#### Tabs

**Browse**
- Browse all available packages
- Filter by category
- Search by name/description
- View package details
- One-click installation

**Installed**
- View installed packages
- Remove packages
- Clean cache
- Remove unused packages

**Updates**
- Check for updates
- Update individual packages
- Update all packages
- View update history

#### Categories
- Development
- Graphics
- Internet
- Multimedia
- Office
- Games
- System
- Utilities

#### Usage
- **Install Software**: Browse/Search → Find package → Click Install
- **Update System**: Updates tab → Update All
- **Remove Software**: Installed tab → Find package → Remove
- **Clean Cache**: Installed tab → Clean Cache

---

### 4. System Cleaner
**File**: `system-cleaner/zounux-cleaner.py`
**Launch**: Applications → System → System Cleaner

#### Features
- Disk space analysis
- Cache cleaning
- Trash management
- Temporary files removal
- Old kernel cleanup
- Log file management
- Package cache cleaning
- Thumbnail cache cleaning

#### Cleanable Items
- **Package Cache**: Downloaded package files (~/.cache/apt)
- **Thumbnail Cache**: Image thumbnails (~/.cache/thumbnails)
- **Browser Cache**: Web browser cached data
- **Trash**: Deleted files in trash
- **Old Kernels**: Unused kernel versions
- **Log Files**: System and application logs
- **Temporary Files**: Temporary system files

#### Usage
1. Launch System Cleaner
2. Review disk space usage for each category
3. Select items to clean (checkboxes)
4. Click "Clean Selected"
5. Confirm cleaning action
6. View freed space

**Pro Tips**:
- Run weekly for optimal performance
- Keep at least one old kernel
- Don't clean logs if troubleshooting
- Review items before cleaning

---

### 5. Disk Manager
**File**: `disk-manager/zounux-disks.py`
**Launch**: Applications → System → Disk Manager

#### Features
- Disk and partition overview
- Storage usage visualization
- Mount/unmount partitions
- Disk analysis
- Partition information
- Filesystem details
- Storage cleanup

#### Information Displayed
- Total/Used/Free space
- Filesystem type
- Mount point
- Device name
- Mount options
- Usage percentage

#### Actions
- **Analyze Disk Usage**: Find what's using space
- **Clean Disk**: Free up space
- **Properties**: View detailed information
- **Unmount**: Safely remove partition

#### Usage
- **View Disk Usage**: Select disk from list → View details
- **Unmount Drive**: Select partition → Unmount button
- **Analyze Space**: Select disk → Analyze button

**Safety Notes**:
- Never unmount root (/) partition
- Ensure no files are in use before unmounting
- Safely eject USB drives before removing

---

### 6. Startup Applications
**File**: `startup-manager/zounux-startup.py`
**Launch**: Applications → System → Startup Applications

#### Features
- Manage autostart applications
- Enable/disable startup items
- Add custom applications
- Edit startup entries
- Remove startup items
- Application details

#### Managing Startup Apps

**Add Application**:
1. Click "+ Add"
2. Enter name
3. Enter command
4. Add description (optional)
5. Click "Add"

**Edit Application**:
1. Find application in list
2. Click "Edit"
3. Modify details
4. Click "Save"

**Remove Application**:
1. Find application in list
2. Click "Remove"
3. Confirm removal

**Enable/Disable**:
- Use checkbox to enable/disable without removing

#### Common Startup Applications
- Network Manager Applet
- Bluetooth Manager
- Cloud Sync Clients
- Clipboard Managers
- Backup Services
- System Monitors

#### Usage Tips
- Disable unused startup apps for faster boot
- Only enable essential applications
- Review startup apps periodically
- Check impact on boot time

---

## Installation

### System Installation

During ZounuxOS installation, all tools are automatically installed to:
```
/usr/share/zounux-tools/
```

Desktop entries are installed to:
```
/usr/share/applications/
```

### Manual Installation

```bash
# Copy tools
sudo cp -r distro/tools/* /usr/share/zounux-tools/

# Install desktop entries
sudo cp distro/desktop/applications/*.desktop /usr/share/applications/

# Update desktop database
sudo update-desktop-database

# Make executable
sudo chmod +x /usr/share/zounux-tools/*/zounux-*.py
```

## Dependencies

All tools require:
- Python 3.8+
- GTK 3.0
- PyGObject (python3-gi)
- psutil (for system monitoring)

Install dependencies:
```bash
sudo apt install python3 python3-gi python3-psutil gir1.2-gtk-3.0
```

## Development

### Structure

```
tools/
├── task-manager/
│   └── zounux-taskmanager.py
├── network-manager/
│   └── zounux-network.py
├── package-manager/
│   └── zounux-packages.py
├── system-cleaner/
│   └── zounux-cleaner.py
├── disk-manager/
│   └── zounux-disks.py
└── startup-manager/
    └── zounux-startup.py
```

### Running Tools

From source directory:
```bash
# Task Manager
python3 distro/tools/task-manager/zounux-taskmanager.py

# Network Manager
python3 distro/tools/network-manager/zounux-network.py

# Package Manager
python3 distro/tools/package-manager/zounux-packages.py

# System Cleaner
python3 distro/tools/system-cleaner/zounux-cleaner.py

# Disk Manager
python3 distro/tools/disk-manager/zounux-disks.py

# Startup Manager
python3 distro/tools/startup-manager/zounux-startup.py
```

### Customization

All tools use consistent theming that can be customized by editing the CSS in each Python file's `apply_styling()` method.

Color scheme:
- Primary: #667eea (purple-blue)
- Secondary: #764ba2 (purple)
- Background: #1e1e2e (dark blue-grey)
- Surface: #313244 (grey)
- Accent: #a855f7 (light purple)

## Troubleshooting

### Tool Won't Launch

**Issue**: Application doesn't start
**Solution**:
```bash
# Check if executable
chmod +x /usr/share/zounux-tools/*/zounux-*.py

# Run from terminal to see errors
python3 /usr/share/zounux-tools/task-manager/zounux-taskmanager.py
```

### Missing Dependencies

**Issue**: Import errors
**Solution**:
```bash
sudo apt install python3-gi python3-psutil gir1.2-gtk-3.0
```

### Permission Errors

**Issue**: Can't modify system files
**Solution**: Some operations require root privileges. The tool will prompt for authentication when needed.

## Contributing

To contribute to ZounuxOS tools:

1. Fork the repository
2. Create feature branch
3. Make changes
4. Test thoroughly
5. Submit pull request

See `distro/CONTRIBUTING.md` for detailed guidelines.

## License

All ZounuxOS system tools are released under GPL-2.0 license, consistent with the Linux kernel and ZounuxOS distribution.

## Support

- Documentation: `/distro/docs/`
- Issues: GitHub issue tracker
- Community: ZounuxOS forums
- Email: support@zounux.org

---

**Created for ZounuxOS 1.0.0 "Pioneer"**

*Making system management accessible to everyone.*
