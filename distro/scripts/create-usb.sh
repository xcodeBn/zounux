#!/bin/bash
# ZounuxOS USB Creator
# Creates a bootable USB drive from ISO image

set -e

# Colors
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m'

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

show_help() {
    cat << EOF
ZounuxOS USB Creator

Usage: $0 [OPTIONS] <device>

Create a bootable USB drive from ZounuxOS ISO image.

Arguments:
    <device>        USB device (e.g., /dev/sdb)

Options:
    -i, --iso FILE  Path to ISO file (default: auto-detect latest)
    -f, --force     Skip confirmation prompts
    -h, --help      Show this help message

Examples:
    $0 /dev/sdb
    $0 --iso zounux-1.0.0-amd64.iso /dev/sdb
    $0 -f /dev/sdb

⚠️  WARNING: All data on the USB drive will be erased!

EOF
}

check_root() {
    if [ "$EUID" -ne 0 ]; then
        print_error "This script must be run as root"
        echo "Try: sudo $0 $@"
        exit 1
    fi
}

check_dependencies() {
    local deps=("dd" "sync" "lsblk" "parted")
    local missing=()

    for dep in "${deps[@]}"; do
        if ! command -v "$dep" &> /dev/null; then
            missing+=("$dep")
        fi
    done

    if [ ${#missing[@]} -ne 0 ]; then
        print_error "Missing dependencies: ${missing[*]}"
        exit 1
    fi
}

find_iso() {
    local script_dir="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    local iso_dir="$(dirname "$script_dir")/iso/output"

    if [ -d "$iso_dir" ]; then
        local iso=$(ls -t "$iso_dir"/*.iso 2>/dev/null | head -1)
        if [ -n "$iso" ]; then
            echo "$iso"
            return 0
        fi
    fi

    # Search current directory
    local iso=$(ls -t *.iso 2>/dev/null | head -1)
    if [ -n "$iso" ]; then
        echo "$iso"
        return 0
    fi

    return 1
}

verify_device() {
    local device=$1

    # Check if device exists
    if [ ! -b "$device" ]; then
        print_error "Device $device does not exist or is not a block device"
        exit 1
    fi

    # Check if it's a USB device
    local device_type=$(lsblk -ndo TRAN "$device" 2>/dev/null)
    if [ "$device_type" != "usb" ]; then
        print_warning "Device $device does not appear to be a USB device!"
        read -p "Continue anyway? [y/N] " -n 1 -r
        echo
        if [[ ! $REPLY =~ ^[Yy]$ ]]; then
            exit 1
        fi
    fi

    # Check if device is mounted
    if mount | grep -q "^$device"; then
        print_info "Device is mounted, unmounting..."
        umount "$device"* 2>/dev/null || true
    fi
}

show_device_info() {
    local device=$1

    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  USB Device Information"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"

    lsblk "$device" -o NAME,SIZE,TYPE,MOUNTPOINT,MODEL

    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
}

confirm_write() {
    local device=$1
    local iso=$2

    print_warning "⚠️  ALL DATA ON $device WILL BE PERMANENTLY ERASED!"
    echo ""
    echo "  ISO File: $(basename "$iso")"
    echo "  Device:   $device"
    echo ""
    read -p "Are you absolutely sure you want to continue? [yes/NO] " -r

    if [ "$REPLY" != "yes" ]; then
        print_info "Operation cancelled"
        exit 0
    fi
}

write_iso() {
    local iso=$1
    local device=$2

    print_info "Writing ISO to $device..."
    print_info "This may take several minutes, please be patient..."

    # Write ISO using dd with progress
    if dd --version 2>&1 | grep -q "GNU"; then
        # GNU dd supports status=progress
        dd if="$iso" of="$device" bs=4M status=progress oflag=sync
    else
        # Fallback for non-GNU dd
        dd if="$iso" of="$device" bs=4M oflag=sync
    fi

    # Ensure all writes are flushed
    sync

    print_success "ISO written successfully"
}

verify_write() {
    local device=$1

    print_info "Verifying write..."

    # Simple verification - check if device is bootable
    if fdisk -l "$device" 2>/dev/null | grep -q "EFI System"; then
        print_success "Verification passed"
        return 0
    else
        print_warning "Could not verify bootable status"
        return 1
    fi
}

main() {
    local iso=""
    local device=""
    local force=false

    # Parse arguments
    while [[ $# -gt 0 ]]; do
        case $1 in
            -i|--iso)
                iso="$2"
                shift 2
                ;;
            -f|--force)
                force=true
                shift
                ;;
            -h|--help)
                show_help
                exit 0
                ;;
            -*)
                print_error "Unknown option: $1"
                show_help
                exit 1
                ;;
            *)
                device="$1"
                shift
                ;;
        esac
    done

    # Show header
    echo ""
    echo "╔═══════════════════════════════════════╗"
    echo "║   ZounuxOS USB Creator               ║"
    echo "╚═══════════════════════════════════════╝"
    echo ""

    # Check prerequisites
    check_root "$@"
    check_dependencies

    # Validate device argument
    if [ -z "$device" ]; then
        print_error "No device specified"
        echo ""
        echo "Available devices:"
        lsblk -d -o NAME,SIZE,TYPE,TRAN | grep -E "(NAME|usb)"
        echo ""
        echo "Usage: $0 <device>"
        exit 1
    fi

    # Find ISO if not specified
    if [ -z "$iso" ]; then
        print_info "No ISO specified, searching for ZounuxOS ISO..."
        iso=$(find_iso)
        if [ -z "$iso" ]; then
            print_error "Could not find ZounuxOS ISO"
            echo "Please specify ISO file with: $0 --iso <file> $device"
            exit 1
        fi
        print_info "Found ISO: $iso"
    fi

    # Verify ISO exists
    if [ ! -f "$iso" ]; then
        print_error "ISO file not found: $iso"
        exit 1
    fi

    # Verify device
    verify_device "$device"

    # Show device information
    show_device_info "$device"

    # Confirm operation
    if [ "$force" = false ]; then
        confirm_write "$device" "$iso"
    fi

    # Write ISO
    write_iso "$iso" "$device"

    # Verify
    verify_write "$device" || true

    # Done
    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  Bootable USB Created Successfully!"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  Device: $device"
    echo "  ISO:    $(basename "$iso")"
    echo ""
    echo "  Your USB drive is now ready to boot."
    echo "  You can safely remove it now."
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""

    print_success "Done!"
}

# Run main function
main "$@"
