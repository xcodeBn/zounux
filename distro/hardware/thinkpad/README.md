# ZounuxOS ThinkPad Support

## Overview

ZounuxOS provides comprehensive, optimized support for Lenovo ThinkPad laptops with automatic hardware detection and configuration.

## Automatic ThinkPad Detection

ZounuxOS automatically detects ThinkPad hardware and applies optimizations during:
- System installation
- Bootloader installation
- First boot

## Features

### Power Management
- **TLP**: Advanced power management
- **Battery Conservation**: 75-80% charging threshold
- **Power Profiles**: Performance, Balanced, Power Saver
- **Intelligent CPU Scaling**: Automatic frequency adjustment
- **Runtime Power Management**: Aggressive power saving

### Hardware Support

#### TrackPoint
- Pre-configured sensitivity and speed
- Middle-button scrolling
- Customizable in Power Manager

#### Keyboard
- Backlight control
- Function key behavior
- Brightness control

#### Battery
- Dual battery support
- Charge thresholds
- Battery health monitoring
- Conservation mode

#### Thermal Management
- Automatic fan control
- Temperature monitoring
- Throttling prevention
- Silent operation when cool

#### Display
- Brightness control
- Auto-brightness
- Color calibration support

#### Audio
- Built-in speakers
- Microphone
- Headphone jack with auto-switch

### ThinkPad-Specific Tools

#### Power Manager
- Battery conservation mode
- TrackPoint configuration
- Keyboard backlight control
- Power profile selection

#### Hardware Info
- Detailed ThinkPad model information
- Battery health status
- Sensor readings

## Installation

### Automatic Setup

During ZounuxOS installation, ThinkPad hardware is automatically detected and configured.

### Manual Setup

If you installed on a ThinkPad without automatic detection:

```bash
cd /path/to/distro/hardware/thinkpad
sudo ./thinkpad-setup.sh
```

This script:
- Detects ThinkPad model
- Installs required packages
- Configures TLP
- Sets up TrackPoint
- Enables fan control
- Configures thermal management
- Optimizes kernel parameters
- Creates utility scripts

## Configuration

### Power Management (TLP)

**Configuration File**: `/etc/tlp.conf`

#### Battery Care

```bash
# Charging thresholds (prevents overcharging)
START_CHARGE_THRESH_BAT0=75
STOP_CHARGE_THRESH_BAT0=80
```

#### CPU Performance

```bash
# AC Power
CPU_SCALING_GOVERNOR_ON_AC=performance
CPU_BOOST_ON_AC=1

# Battery
CPU_SCALING_GOVERNOR_ON_BAT=powersave
CPU_BOOST_ON_BAT=0
```

#### Apply Changes

```bash
sudo tlp start
```

### TrackPoint

**Sensitivity** (0-255):
```bash
echo 200 > /sys/devices/platform/i8042/serio1/serio2/sensitivity
```

**Speed** (0-255):
```bash
echo 120 > /sys/devices/platform/i8042/serio1/serio2/speed
```

**Persistent Configuration**: `/etc/udev/rules.d/10-trackpoint.rules`

### Fan Control

**Manual Control**:
```bash
# Automatic
sudo thinkpad-fan auto

# Full speed
sudo thinkpad-fan full

# Check status
thinkpad-fan
```

**Configuration**: `/etc/modprobe.d/thinkpad_acpi.conf`

### Keyboard Backlight

**Control**:
```bash
# Set brightness (0-2)
echo 1 > /sys/class/leds/tpacpi::kbd_backlight/brightness
```

**Levels**:
- 0: Off
- 1: Low
- 2: High

## Supported Models

### Tested Models
- ThinkPad T Series (T14, T480, T490, T14s)
- ThinkPad X Series (X1 Carbon, X13, X270, X280)
- ThinkPad P Series (P14s, P1, P15)
- ThinkPad L Series (L13, L14, L15)
- ThinkPad E Series (E14, E15)

### Feature Support

| Feature | T Series | X Series | P Series | L Series | E Series |
|---------|----------|----------|----------|----------|----------|
| TrackPoint | ✓ | ✓ | ✓ | ✓ | ✓ |
| Fan Control | ✓ | ✓ | ✓ | ✓ | ✓ |
| Battery Threshold | ✓ | ✓ | ✓ | ✓ | ✓ |
| Keyboard Backlight | ✓ | ✓ | ✓ | ✓ | ⚠️ |
| Fingerprint | ⚠️ | ⚠️ | ⚠️ | ⚠️ | ⚠️ |

✓ = Fully supported
⚠️ = Partial/model-dependent
✗ = Not supported

## Utility Commands

### Battery Information
```bash
thinkpad-battery
```

Output:
```
=== Battery Status ===
CAPACITY=85
STATUS=Discharging

=== Charging Thresholds ===
Start: 75
Stop: 80
```

### Fan Control
```bash
# Auto mode
thinkpad-fan auto

# Manual full speed
thinkpad-fan full

# Status
thinkpad-fan
```

### TLP Commands
```bash
# Status
sudo tlp-stat

# Battery info
sudo tlp-stat -b

# Start TLP
sudo tlp start

# AC mode
sudo tlp ac

# Battery mode
sudo tlp bat
```

### Power Profiles
```bash
# List profiles
system76-power profile list

# Set performance
system76-power profile performance

# Set balanced
system76-power profile balanced

# Set battery
system76-power profile battery
```

## Advanced Configuration

### Custom Fan Curves

Create `/etc/thinkfan.conf`:
```
sensors:
  - tpacpi: /proc/acpi/ibm/thermal

fans:
  - tpacpi: /proc/acpi/ibm/fan

levels:
  - [0, 0, 55]
  - [1, 48, 60]
  - [2, 50, 61]
  - [3, 52, 63]
  - [4, 56, 65]
  - [5, 59, 66]
  - [7, 63, 32767]
```

### Undervolting (Intel)

**Warning**: May cause instability. Test carefully.

```bash
# Install intel-undervolt
sudo apt install intel-undervolt

# Configure
sudo nano /etc/intel-undervolt.conf

# Apply
sudo intel-undervolt apply
```

### BIOS Updates

**Via Linux** (fwupd):
```bash
# Check for updates
fwupdmgr get-updates

# Update
fwupdmgr update
```

## Troubleshooting

### TrackPoint Not Working

**Check Detection**:
```bash
xinput list | grep -i trackpoint
```

**Reload Driver**:
```bash
sudo modprobe -r psmouse
sudo modprobe psmouse
```

### Fan Always Running

**Check Temperature**:
```bash
sensors
```

**Reset Fan Control**:
```bash
echo level auto > /proc/acpi/ibm/fan
```

### Battery Not Charging Past 80%

This is **normal** with battery conservation enabled.

**Disable Conservation**:
```bash
# Edit TLP config
sudo nano /etc/tlp.conf

# Change thresholds
STOP_CHARGE_THRESH_BAT0=100

# Restart TLP
sudo tlp start
```

### Keyboard Backlight Not Working

**Check Support**:
```bash
ls /sys/class/leds/ | grep kbd
```

**Manual Enable**:
```bash
echo 1 > /sys/class/leds/tpacpi::kbd_backlight/brightness
```

### Thermal Throttling

**Monitor**:
```bash
# Install s-tui
sudo apt install s-tui

# Run
s-tui
```

**Improve Cooling**:
- Clean vents and fan
- Use cooling pad
- Repaste CPU/GPU (advanced)

## Performance Tuning

### Maximum Performance

```bash
# TLP performance mode
sudo tlp ac

# CPU governor
sudo cpupower frequency-set -g performance

# Disable power saving
sudo systemctl stop tlp
```

### Maximum Battery Life

```bash
# TLP battery mode
sudo tlp bat

# Powersave governor
sudo cpupower frequency-set -g powersave

# Disable Bluetooth
rfkill block bluetooth

# Lower screen brightness
xbacklight -set 30
```

## Known Issues

### Fingerprint Readers
- Limited Linux support
- Some models work with fprintd
- Check: https://gitlab.freedesktop.org/libfprint/libfprint

### Thunderbolt Docks
- Most work out-of-box
- May need bolt/boltd for authorization
- Install: `sudo apt install bolt`

### WWAN/LTE
- Generally works with ModemManager
- May need firmware from Windows
- Check: `mmcli -L`

## Resources

### Official Links
- Lenovo Support: https://pcsupport.lenovo.com
- ThinkWiki: http://www.thinkwiki.org
- ArchWiki ThinkPad: https://wiki.archlinux.org/title/Lenovo_ThinkPad

### Community
- r/thinkpad: https://reddit.com/r/thinkpad
- ThinkPad Forums: https://forums.lenovo.com

### Tools
- TLP Project: https://linrunner.de/tlp
- ThinkFan: https://github.com/vmatare/thinkfan
- tp_smapi: https://github.com/teleshoes/tp-smapi

## Reporting Issues

When reporting ThinkPad-specific issues, include:

```bash
# System info
sudo dmidecode -s system-product-name
uname -a

# ThinkPad modules
lsmod | grep thinkpad

# TLP status
sudo tlp-stat

# Battery info
cat /sys/class/power_supply/BAT*/uevent

# Fan status
cat /proc/acpi/ibm/fan

# Thermal sensors
sensors
```

---

**ZounuxOS** - Optimized for your ThinkPad!
