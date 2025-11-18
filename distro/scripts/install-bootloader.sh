#!/bin/bash
# ZounuxOS Bootloader Installation Script
# Installs and configures GRUB with custom theme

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

detect_boot_mode() {
    print_info "Detecting boot mode..."

    if [ -d /sys/firmware/efi ]; then
        BOOT_MODE="UEFI"
        print_success "UEFI mode detected"
    else
        BOOT_MODE="BIOS"
        print_success "Legacy BIOS mode detected"
    fi
}

detect_disk() {
    print_info "Detecting installation disk..."

    # Get root partition
    ROOT_PART=$(df / | tail -1 | awk '{print $1}')
    ROOT_DISK=$(echo "$ROOT_PART" | sed 's/[0-9]*$//' | sed 's/p$//')

    print_success "Root partition: $ROOT_PART"
    print_success "Installation disk: $ROOT_DISK"
}

install_grub_packages() {
    print_info "Installing GRUB packages..."

    apt-get update
    if [ "$BOOT_MODE" = "UEFI" ]; then
        apt-get install -y grub-efi-amd64 grub-efi-amd64-signed shim-signed
    else
        apt-get install -y grub-pc
    fi

    apt-get install -y os-prober

    print_success "GRUB packages installed"
}

install_grub_bootloader() {
    print_info "Installing GRUB bootloader..."

    if [ "$BOOT_MODE" = "UEFI" ]; then
        # UEFI installation
        grub-install --target=x86_64-efi --efi-directory=/boot/efi --bootloader-id=ZounuxOS --recheck
    else
        # BIOS installation
        grub-install --target=i386-pc "$ROOT_DISK" --recheck
    fi

    print_success "GRUB bootloader installed"
}

install_theme() {
    print_info "Installing ZounuxOS GRUB theme..."

    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    THEME_DIR="/boot/grub/themes/zounux"

    # Create theme directory
    mkdir -p "$THEME_DIR"

    # Copy theme files
    if [ -f "$SCRIPT_DIR/../config/bootloader/grub/theme.txt" ]; then
        cp "$SCRIPT_DIR/../config/bootloader/grub/theme.txt" "$THEME_DIR/"
    fi

    # Create placeholder images (in production, use actual images)
    # Background
    if ! [ -f "$THEME_DIR/background.png" ]; then
        # Create 1920x1080 gradient background
        convert -size 1920x1080 gradient:'#1e1e2e-#313244' "$THEME_DIR/background.png" 2>/dev/null || \
        echo "Note: Install ImageMagick to generate theme images"
    fi

    # Logo
    if ! [ -f "$THEME_DIR/logo.png" ]; then
        # Placeholder logo
        touch "$THEME_DIR/logo.png"
    fi

    print_success "Theme installed"
}

configure_grub() {
    print_info "Configuring GRUB..."

    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    CONFIG_FILE="/etc/default/grub"

    # Backup existing config
    if [ -f "$CONFIG_FILE" ]; then
        cp "$CONFIG_FILE" "$CONFIG_FILE.backup.$(date +%s)"
    fi

    # Copy our configuration
    if [ -f "$SCRIPT_DIR/../config/bootloader/grub/grub-default" ]; then
        cp "$SCRIPT_DIR/../config/bootloader/grub/grub-default" "$CONFIG_FILE"
    fi

    # Detect other operating systems
    print_info "Scanning for other operating systems..."
    os-prober || true

    # Generate GRUB configuration
    print_info "Generating GRUB configuration..."
    update-grub

    print_success "GRUB configured"
}

install_plymouth() {
    print_info "Installing Plymouth boot splash..."

    apt-get install -y plymouth plymouth-themes

    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    PLYMOUTH_DIR="/usr/share/plymouth/themes/zounux"

    # Create Plymouth theme directory
    mkdir -p "$PLYMOUTH_DIR"

    # Copy theme files
    if [ -f "$SCRIPT_DIR/../config/bootloader/plymouth/zounux.plymouth" ]; then
        cp "$SCRIPT_DIR/../config/bootloader/plymouth/zounux.plymouth" "$PLYMOUTH_DIR/"
    fi

    if [ -f "$SCRIPT_DIR/../config/bootloader/plymouth/zounux.script" ]; then
        cp "$SCRIPT_DIR/../config/bootloader/plymouth/zounux.script" "$PLYMOUTH_DIR/"
    fi

    # Set as default theme
    plymouth-set-default-theme -R zounux 2>/dev/null || \
        print_warning "Plymouth theme setup incomplete - will be configured on first boot"

    print_success "Plymouth installed"
}

optimize_for_thinkpad() {
    print_info "Detecting ThinkPad hardware..."

    if dmidecode -s system-product-name 2>/dev/null | grep -i "ThinkPad" > /dev/null; then
        print_success "ThinkPad detected! Applying optimizations..."

        # Add ThinkPad-specific kernel parameters
        if ! grep -q "thinkpad_acpi.fan_control=1" /etc/default/grub; then
            sed -i 's/GRUB_CMDLINE_LINUX_DEFAULT="/GRUB_CMDLINE_LINUX_DEFAULT="thinkpad_acpi.fan_control=1 /' /etc/default/grub
            update-grub
            print_success "ThinkPad kernel parameters added"
        fi
    else
        print_info "Not a ThinkPad, skipping specific optimizations"
    fi
}

main() {
    echo ""
    echo "╔═══════════════════════════════════════╗"
    echo "║   ZounuxOS Bootloader Installer     ║"
    echo "╚═══════════════════════════════════════╝"
    echo ""

    check_root
    detect_boot_mode
    detect_disk
    install_grub_packages
    install_grub_bootloader
    install_theme
    configure_grub
    install_plymouth
    optimize_for_thinkpad

    echo ""
    print_success "Bootloader installation complete!"
    echo ""
    echo "Boot configuration:"
    echo "  Mode: $BOOT_MODE"
    echo "  Disk: $ROOT_DISK"
    echo "  Theme: ZounuxOS"
    echo "  Splash: Plymouth"
    echo ""
    print_info "Reboot to see the new bootloader"
    echo ""
}

main "$@"
