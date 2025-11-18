#!/bin/bash
# ZounuxOS ThinkPad Hardware Setup
# Configures optimal settings for Lenovo ThinkPad laptops

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
}

print_warning() {
    echo -e "${YELLOW}[WARNING]${NC} $1"
}

print_error() {
    echo -e "${RED}[ERROR]${NC} $1"
}

check_root() {
    if [ "$EUID" -ne 0 ]; then
        print_error "This script must be run as root"
        exit 1
    fi
}

detect_thinkpad() {
    print_info "Detecting ThinkPad..."

    if dmidecode -s system-product-name 2>/dev/null | grep -i "ThinkPad" > /dev/null; then
        THINKPAD_MODEL=$(dmidecode -s system-product-name)
        print_success "ThinkPad detected: $THINKPAD_MODEL"
        return 0
    else
        print_error "This is not a ThinkPad. Exiting."
        exit 1
    fi
}

install_thinkpad_packages() {
    print_info "Installing ThinkPad-specific packages..."

    apt-get update
    apt-get install -y \
        tp-smapi-dkms \
        acpi-call-dkms \
        tlp \
        tlp-rdw \
        powertop \
        thermald \
        lm-sensors \
        fancontrol \
        i8kutils

    print_success "ThinkPad packages installed"
}

configure_tlp() {
    print_info "Configuring TLP (power management)..."

    cat > /etc/tlp.conf << 'EOF'
# ZounuxOS TLP Configuration for ThinkPad
# Optimized for battery life and performance balance

TLP_ENABLE=1
TLP_DEFAULT_MODE=AC
TLP_PERSISTENT_DEFAULT=0

# CPU Frequency Scaling
CPU_SCALING_GOVERNOR_ON_AC=performance
CPU_SCALING_GOVERNOR_ON_BAT=powersave

CPU_ENERGY_PERF_POLICY_ON_AC=performance
CPU_ENERGY_PERF_POLICY_ON_BAT=power

CPU_MIN_PERF_ON_AC=0
CPU_MAX_PERF_ON_AC=100
CPU_MIN_PERF_ON_BAT=0
CPU_MAX_PERF_ON_BAT=60

CPU_BOOST_ON_AC=1
CPU_BOOST_ON_BAT=0

# Platform Profile
PLATFORM_PROFILE_ON_AC=performance
PLATFORM_PROFILE_ON_BAT=low-power

# Battery Care (ThinkPad-specific)
START_CHARGE_THRESH_BAT0=75
STOP_CHARGE_THRESH_BAT0=80
START_CHARGE_THRESH_BAT1=75
STOP_CHARGE_THRESH_BAT1=80

# Enable battery conservation for longer lifespan
RESTORE_THRESHOLDS_ON_BAT=1

# Disk
DISK_IDLE_SECS_ON_AC=0
DISK_IDLE_SECS_ON_BAT=2

DISK_IOSCHED=mq-deadline

# SATA Link Power Management
SATA_LINKPWR_ON_AC="med_power_with_dipm max_performance"
SATA_LINKPWR_ON_BAT="med_power_with_dipm min_power"

# PCI Express Active State Power Management
PCIE_ASPM_ON_AC=default
PCIE_ASPM_ON_BAT=powersupersave

# Graphics
RADEON_DPM_STATE_ON_AC=performance
RADEON_DPM_STATE_ON_BAT=battery

RADEON_POWER_PROFILE_ON_AC=default
RADEON_POWER_PROFILE_ON_BAT=low

# WiFi Power Saving
WIFI_PWR_ON_AC=off
WIFI_PWR_ON_BAT=on

# Sound Power Saving
SOUND_POWER_SAVE_ON_AC=0
SOUND_POWER_SAVE_ON_BAT=1
SOUND_POWER_SAVE_CONTROLLER=Y

# Runtime Power Management
RUNTIME_PM_ON_AC=on
RUNTIME_PM_ON_BAT=auto

# USB Autosuspend
USB_AUTOSUSPEND=1
USB_BLACKLIST_PHONE=1
USB_BLACKLIST_PRINTER=1
USB_BLACKLIST_WWAN=0

# Bluetooth
DEVICES_TO_DISABLE_ON_STARTUP=""
DEVICES_TO_ENABLE_ON_STARTUP="bluetooth wifi"

DEVICES_TO_DISABLE_ON_BAT_NOT_IN_USE="bluetooth"
DEVICES_TO_ENABLE_ON_BAT_NOT_IN_USE=""
EOF

    # Enable TLP service
    systemctl enable tlp.service
    systemctl start tlp.service

    print_success "TLP configured and started"
}

configure_trackpoint() {
    print_info "Configuring TrackPoint..."

    # Create udev rule for TrackPoint
    cat > /etc/udev/rules.d/10-trackpoint.rules << 'EOF'
# TrackPoint configuration
ACTION=="add", SUBSYSTEM=="input", ATTR{name}=="TPPS/2 IBM TrackPoint", \
  ATTR{device/sensitivity}="200", \
  ATTR{device/speed}="120", \
  ATTR{device/inertia}="6", \
  ATTR{device/press_to_select}="0"
EOF

    # Create Xorg configuration
    mkdir -p /etc/X11/xorg.conf.d/
    cat > /etc/X11/xorg.conf.d/20-thinkpad.conf << 'EOF'
# TrackPoint configuration for X11
Section "InputClass"
    Identifier "TrackPoint"
    MatchProduct "TrackPoint"
    MatchDevicePath "/dev/input/event*"
    Option "EmulateWheel" "true"
    Option "EmulateWheelButton" "2"
    Option "XAxisMapping" "6 7"
    Option "YAxisMapping" "4 5"
    Option "Emulate3Buttons" "false"
EndSection
EOF

    udevadm control --reload-rules
    udevadm trigger

    print_success "TrackPoint configured"
}

configure_fan_control() {
    print_info "Configuring fan control..."

    # Load thinkpad_acpi module with fan control
    if ! grep -q "thinkpad_acpi" /etc/modules; then
        echo "thinkpad_acpi" >> /etc/modules
    fi

    # Create modprobe configuration
    cat > /etc/modprobe.d/thinkpad_acpi.conf << 'EOF'
# ThinkPad ACPI module configuration
options thinkpad_acpi fan_control=1
EOF

    modprobe -r thinkpad_acpi 2>/dev/null || true
    modprobe thinkpad_acpi fan_control=1

    print_success "Fan control configured"
}

configure_thermal() {
    print_info "Configuring thermal management..."

    # Enable and start thermald
    systemctl enable thermald
    systemctl start thermald

    # Create thermal configuration
    mkdir -p /etc/thermald/
    cat > /etc/thermald/thermal-conf.xml << 'EOF'
<?xml version="1.0"?>
<ThermalConfiguration>
  <Platform>
    <Name>ThinkPad</Name>
    <ProductName>*</ProductName>
    <Preference>PERFORMANCE</Preference>
    <ThermalZones>
      <ThermalZone>
        <Type>cpu</Type>
        <TripPoints>
          <TripPoint>
            <SensorType>x86_pkg_temp</SensorType>
            <Temperature>75000</Temperature>
            <type>passive</type>
            <CoolingDevice>
              <index>0</index>
              <type>intel_powerclamp</type>
              <influence>100</influence>
              <SamplingPeriod>2</SamplingPeriod>
            </CoolingDevice>
          </TripPoint>
        </TripPoints>
      </ThermalZone>
    </ThermalZones>
  </Platform>
</ThermalConfiguration>
EOF

    print_success "Thermal management configured"
}

configure_keyboard_backlight() {
    print_info "Configuring keyboard backlight..."

    # Create udev rule for keyboard backlight
    cat > /etc/udev/rules.d/90-thinkpad-backlight.rules << 'EOF'
# Allow users to control keyboard backlight
SUBSYSTEM=="leds", ACTION=="add", KERNEL=="tpacpi::kbd_backlight", \
  RUN+="/bin/chmod 666 /sys/class/leds/%k/brightness"
EOF

    udevadm control --reload-rules
    udevadm trigger

    print_success "Keyboard backlight access configured"
}

optimize_ssd() {
    print_info "Optimizing for SSD..."

    # Enable TRIM
    systemctl enable fstrim.timer

    # Add noatime to fstab
    if ! grep -q "noatime" /etc/fstab; then
        sed -i 's/errors=remount-ro/noatime,errors=remount-ro/' /etc/fstab
        print_success "Added noatime to fstab"
    fi

    print_success "SSD optimizations applied"
}

configure_suspend() {
    print_info "Configuring suspend settings..."

    # Configure sleep mode
    cat > /etc/systemd/sleep.conf << 'EOF'
[Sleep]
AllowSuspend=yes
AllowHibernation=yes
AllowSuspendThenHibernate=yes
AllowHybridSleep=yes
EOF

    print_success "Suspend configured"
}

create_thinkpad_scripts() {
    print_info "Creating ThinkPad utility scripts..."

    # Battery status script
    cat > /usr/local/bin/thinkpad-battery << 'EOF'
#!/bin/bash
# ThinkPad Battery Information

echo "=== Battery Status ==="
cat /sys/class/power_supply/BAT*/uevent | grep -E "CAPACITY|STATUS"

echo ""
echo "=== Charging Thresholds ==="
echo "Start: $(cat /sys/class/power_supply/BAT*/charge_start_threshold 2>/dev/null || echo 'N/A')"
echo "Stop:  $(cat /sys/class/power_supply/BAT*/charge_stop_threshold 2>/dev/null || echo 'N/A')"
EOF

    # Fan control script
    cat > /usr/local/bin/thinkpad-fan << 'EOF'
#!/bin/bash
# ThinkPad Fan Control

if [ "$1" = "auto" ]; then
    echo level auto > /proc/acpi/ibm/fan
    echo "Fan set to automatic"
elif [ "$1" = "full" ]; then
    echo level full-speed > /proc/acpi/ibm/fan
    echo "Fan set to full speed"
elif [ -z "$1" ]; then
    cat /proc/acpi/ibm/fan
else
    echo "Usage: thinkpad-fan [auto|full]"
fi
EOF

    chmod +x /usr/local/bin/thinkpad-battery /usr/local/bin/thinkpad-fan

    print_success "Utility scripts created"
}

optimize_grub() {
    print_info "Optimizing GRUB for ThinkPad..."

    # Add ThinkPad-specific kernel parameters
    if [ -f /etc/default/grub ]; then
        if ! grep -q "thinkpad_acpi.fan_control=1" /etc/default/grub; then
            sed -i 's/GRUB_CMDLINE_LINUX_DEFAULT="/GRUB_CMDLINE_LINUX_DEFAULT="thinkpad_acpi.fan_control=1 /' /etc/default/grub
            update-grub
            print_success "GRUB updated with ThinkPad parameters"
        fi
    fi
}

show_summary() {
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  ThinkPad Setup Complete!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  Model: $THINKPAD_MODEL"
    echo ""
    echo "  Optimizations Applied:"
    echo "    ✓ TLP power management"
    echo "    ✓ TrackPoint configuration"
    echo "    ✓ Fan control"
    echo "    ✓ Thermal management"
    echo "    ✓ Keyboard backlight"
    echo "    ✓ SSD optimizations"
    echo "    ✓ Battery care (75-80% charging)"
    echo ""
    echo "  Utility Commands:"
    echo "    thinkpad-battery  - Battery information"
    echo "    thinkpad-fan      - Fan control"
    echo ""
    echo "  Power Profiles:"
    echo "    sudo tlp ac       - AC power mode"
    echo "    sudo tlp bat      - Battery mode"
    echo ""
    print_warning "Reboot recommended to apply all changes"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
}

main() {
    echo ""
    echo "╔═══════════════════════════════════════╗"
    echo "║   ZounuxOS ThinkPad Setup            ║"
    echo "╚═══════════════════════════════════════╝"
    echo ""

    check_root
    detect_thinkpad
    install_thinkpad_packages
    configure_tlp
    configure_trackpoint
    configure_fan_control
    configure_thermal
    configure_keyboard_backlight
    optimize_ssd
    configure_suspend
    create_thinkpad_scripts
    optimize_grub
    show_summary
}

main "$@"
