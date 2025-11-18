#!/bin/bash
# ZounuxOS ISO Build Script
# Creates a bootable ISO image

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
PURPLE='\033[0;35m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
ISO_DIR="$ROOT_DIR/iso"
WORK_DIR="$ISO_DIR/work"
OUTPUT_DIR="$ISO_DIR/output"
CHROOT_DIR="$WORK_DIR/chroot"
ISO_NAME="zounux-1.0.0-amd64.iso"

# Distribution info
DISTRO_NAME="ZounuxOS"
DISTRO_VERSION="1.0.0"
DISTRO_CODENAME="Pioneer"

# Functions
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

print_step() {
    echo -e "${PURPLE}[STEP]${NC} $1"
}

check_dependencies() {
    print_info "Checking build dependencies..."

    local deps=(
        "debootstrap"
        "squashfs-tools"
        "xorriso"
        "grub-pc-bin"
        "grub-efi-amd64-bin"
        "mtools"
    )

    local missing=()

    for dep in "${deps[@]}"; do
        if ! command -v "$dep" &> /dev/null && ! dpkg -l | grep -q "$dep"; then
            missing+=("$dep")
        fi
    done

    if [ ${#missing[@]} -ne 0 ]; then
        print_error "Missing dependencies: ${missing[*]}"
        print_info "Install with: sudo apt install ${missing[*]}"
        exit 1
    fi

    print_success "All dependencies are installed"
}

check_root() {
    if [ "$EUID" -ne 0 ]; then
        print_error "This script must be run as root"
        exit 1
    fi
}

prepare_workspace() {
    print_step "Preparing workspace..."

    # Clean previous build
    if [ -d "$WORK_DIR" ]; then
        print_info "Cleaning previous build..."
        rm -rf "$WORK_DIR"
    fi

    # Create directories
    mkdir -p "$WORK_DIR"/{chroot,iso/{live,boot/grub}}
    mkdir -p "$OUTPUT_DIR"

    print_success "Workspace prepared"
}

bootstrap_system() {
    print_step "Bootstrapping base system..."

    print_info "Running debootstrap (this may take a while)..."

    # Bootstrap Ubuntu/Debian base
    debootstrap \
        --arch=amd64 \
        --variant=minbase \
        jammy \
        "$CHROOT_DIR" \
        http://archive.ubuntu.com/ubuntu/

    print_success "Base system bootstrapped"
}

configure_system() {
    print_step "Configuring system..."

    # Mount necessary filesystems
    mount --bind /dev "$CHROOT_DIR/dev"
    mount --bind /run "$CHROOT_DIR/run"
    mount -t proc none "$CHROOT_DIR/proc"
    mount -t sysfs none "$CHROOT_DIR/sys"
    mount -t devpts none "$CHROOT_DIR/dev/pts"

    # Copy package lists
    cp "$ROOT_DIR/packages/base/system-base.list" "$CHROOT_DIR/tmp/"
    cp "$ROOT_DIR/packages/desktop/desktop-environment.list" "$CHROOT_DIR/tmp/"
    cp "$ROOT_DIR/packages/apps/user-applications.list" "$CHROOT_DIR/tmp/"
    cp "$ROOT_DIR/packages/drivers/hardware-drivers.list" "$CHROOT_DIR/tmp/"

    # Configure system in chroot
    chroot "$CHROOT_DIR" /bin/bash -c "
        set -e

        # Set hostname
        echo 'zounux-live' > /etc/hostname

        # Configure apt sources
        cat > /etc/apt/sources.list << EOF
deb http://archive.ubuntu.com/ubuntu/ jammy main restricted universe multiverse
deb http://archive.ubuntu.com/ubuntu/ jammy-updates main restricted universe multiverse
deb http://archive.ubuntu.com/ubuntu/ jammy-security main restricted universe multiverse
EOF

        # Update package list
        export DEBIAN_FRONTEND=noninteractive
        apt-get update

        # Install base packages
        echo 'Installing base system packages...'
        apt-get install -y systemd systemd-sysv dbus

        # Install Linux kernel
        apt-get install -y linux-image-generic linux-headers-generic

        # Install additional packages from lists
        # Note: In production, parse the package lists and install
        apt-get install -y \
            grub-efi-amd64 \
            network-manager \
            sudo \
            nano \
            bash-completion

        # Configure locales
        apt-get install -y locales
        locale-gen en_US.UTF-8
        update-locale LANG=en_US.UTF-8

        # Create live user
        useradd -m -s /bin/bash -G sudo zounux
        echo 'zounux:zounux' | chpasswd
        echo 'zounux ALL=(ALL) NOPASSWD:ALL' >> /etc/sudoers

        # Set up autologin for live session
        mkdir -p /etc/systemd/system/getty@tty1.service.d
        cat > /etc/systemd/system/getty@tty1.service.d/autologin.conf << EOF
[Service]
ExecStart=
ExecStart=-/sbin/agetty --autologin zounux --noclear %I \\\$TERM
EOF

        # Clean up
        apt-get clean
        rm -rf /var/lib/apt/lists/*
    "

    print_success "System configured"
}

install_desktop() {
    print_step "Installing desktop environment..."

    chroot "$CHROOT_DIR" /bin/bash -c "
        set -e
        export DEBIAN_FRONTEND=noninteractive

        apt-get update

        # Install Xorg
        apt-get install -y xorg

        # Install GNOME (basic)
        apt-get install -y \
            gnome-shell \
            gnome-session \
            gdm3 \
            nautilus \
            gnome-terminal \
            gnome-control-center

        # Enable GDM
        systemctl enable gdm

        # Clean up
        apt-get clean
        rm -rf /var/lib/apt/lists/*
    "

    # Copy custom configurations
    if [ -f "$ROOT_DIR/desktop/settings/gnome-defaults.conf" ]; then
        print_info "Copying custom desktop settings..."
        mkdir -p "$CHROOT_DIR/etc/skel/.config/dconf"
        cp "$ROOT_DIR/desktop/settings/gnome-defaults.conf" \
           "$CHROOT_DIR/etc/skel/.config/dconf/user.conf"
    fi

    print_success "Desktop environment installed"
}

install_installer() {
    print_step "Installing ZounuxOS installer..."

    # Copy installer to chroot
    mkdir -p "$CHROOT_DIR/usr/share/zounux-installer"
    cp "$ROOT_DIR/installer/gui/installer.py" \
       "$CHROOT_DIR/usr/share/zounux-installer/"

    # Create desktop entry
    cat > "$CHROOT_DIR/usr/share/applications/zounux-installer.desktop" << EOF
[Desktop Entry]
Version=1.0
Type=Application
Name=Install ZounuxOS
Comment=Install ZounuxOS to your computer
Exec=sudo python3 /usr/share/zounux-installer/installer.py
Icon=system-software-install
Terminal=false
Categories=System;
EOF

    # Install Python GTK dependencies
    chroot "$CHROOT_DIR" /bin/bash -c "
        set -e
        export DEBIAN_FRONTEND=noninteractive
        apt-get update
        apt-get install -y python3 python3-gi gir1.2-gtk-3.0
        apt-get clean
    "

    print_success "Installer installed"
}

create_squashfs() {
    print_step "Creating compressed filesystem..."

    # Unmount chroot filesystems
    umount -l "$CHROOT_DIR/dev/pts" || true
    umount -l "$CHROOT_DIR/dev" || true
    umount -l "$CHROOT_DIR/run" || true
    umount -l "$CHROOT_DIR/proc" || true
    umount -l "$CHROOT_DIR/sys" || true

    print_info "Compressing filesystem (this may take a while)..."

    mksquashfs "$CHROOT_DIR" "$WORK_DIR/iso/live/filesystem.squashfs" \
        -comp xz \
        -b 1M \
        -Xdict-size 100% \
        -e boot

    print_success "Filesystem compressed"
}

setup_bootloader() {
    print_step "Setting up bootloader..."

    # Copy kernel and initrd
    cp "$CHROOT_DIR/boot"/vmlinuz-* "$WORK_DIR/iso/boot/vmlinuz"
    cp "$CHROOT_DIR/boot"/initrd.img-* "$WORK_DIR/iso/boot/initrd.img"

    # Create GRUB configuration
    cat > "$WORK_DIR/iso/boot/grub/grub.cfg" << 'EOF'
set timeout=10
set default=0

menuentry "ZounuxOS Live" {
    linux /boot/vmlinuz boot=live quiet splash
    initrd /boot/initrd.img
}

menuentry "ZounuxOS Live (Safe Mode)" {
    linux /boot/vmlinuz boot=live nomodeset
    initrd /boot/initrd.img
}
EOF

    print_success "Bootloader configured"
}

create_iso() {
    print_step "Creating ISO image..."

    print_info "Building ISO (this may take a few minutes)..."

    grub-mkrescue -o "$OUTPUT_DIR/$ISO_NAME" "$WORK_DIR/iso" \
        --modules="linux normal iso9660 biosdisk memdisk search tar ls all_video efi_gop efi_uga" \
        --locales="" \
        --fonts="" \
        --themes=""

    # Calculate checksum
    print_info "Calculating checksum..."
    cd "$OUTPUT_DIR"
    sha256sum "$ISO_NAME" > "$ISO_NAME.sha256"

    print_success "ISO image created"
}

show_info() {
    local iso_size=$(du -h "$OUTPUT_DIR/$ISO_NAME" | cut -f1)
    local sha256=$(cat "$OUTPUT_DIR/$ISO_NAME.sha256" | cut -d' ' -f1)

    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  $DISTRO_NAME $DISTRO_VERSION ISO Build Complete"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  ISO File: $OUTPUT_DIR/$ISO_NAME"
    echo "  ISO Size: $iso_size"
    echo "  SHA256: ${sha256:0:16}..."
    echo ""
    echo "  To create a bootable USB:"
    echo "  sudo dd if=$OUTPUT_DIR/$ISO_NAME of=/dev/sdX bs=4M status=progress"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
}

cleanup() {
    print_info "Cleaning up..."

    # Unmount any remaining mounts
    umount -l "$CHROOT_DIR"/* 2>/dev/null || true

    print_success "Cleanup complete"
}

# Main execution
main() {
    echo ""
    echo "╔═══════════════════════════════════════╗"
    echo "║   ZounuxOS ISO Build System          ║"
    echo "║   Version $DISTRO_VERSION                        ║"
    echo "╚═══════════════════════════════════════╝"
    echo ""

    check_root
    check_dependencies
    prepare_workspace
    bootstrap_system
    configure_system
    install_desktop
    install_installer
    create_squashfs
    setup_bootloader
    create_iso
    cleanup
    show_info

    print_success "Build complete!"
}

# Trap errors and cleanup
trap cleanup EXIT

# Run main function
main "$@"
