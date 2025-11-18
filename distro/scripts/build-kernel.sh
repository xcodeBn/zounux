#!/bin/bash
# ZounuxOS Kernel Build Script
# Builds a custom kernel optimized for desktop use

set -e

# Colors for output
RED='\033[0;31m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

# Configuration
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ROOT_DIR="$(dirname "$SCRIPT_DIR")"
KERNEL_DIR="$(dirname "$ROOT_DIR")"
CONFIG_DIR="$ROOT_DIR/config/kernel"
BUILD_DIR="$KERNEL_DIR/build"
OUTPUT_DIR="$ROOT_DIR/iso/kernel"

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

check_dependencies() {
    print_info "Checking build dependencies..."

    local deps=("gcc" "make" "bc" "bison" "flex" "libelf-dev" "libssl-dev")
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

prepare_config() {
    print_info "Preparing kernel configuration..."

    cd "$KERNEL_DIR"

    # Start with default config
    make defconfig

    # Apply ZounuxOS desktop configuration
    if [ -f "$CONFIG_DIR/desktop.config" ]; then
        print_info "Applying ZounuxOS desktop configuration..."

        while IFS= read -r line; do
            # Skip comments and empty lines
            [[ "$line" =~ ^#.*$ ]] || [[ -z "$line" ]] && continue

            # Extract config option
            config_opt=$(echo "$line" | cut -d'=' -f1)

            # Apply to .config
            scripts/config --enable "$config_opt" 2>/dev/null || true
        done < "$CONFIG_DIR/desktop.config"

        # Run olddefconfig to resolve dependencies
        make olddefconfig

        print_success "Configuration applied"
    else
        print_warning "Desktop configuration not found, using defaults"
    fi
}

build_kernel() {
    print_info "Building kernel..."

    cd "$KERNEL_DIR"

    # Get number of CPU cores
    local cores=$(nproc)
    print_info "Building with $cores cores"

    # Build kernel, modules, and device tree blobs
    make -j"$cores" bzImage modules

    print_success "Kernel built successfully"
}

install_kernel() {
    print_info "Preparing kernel for installation..."

    mkdir -p "$OUTPUT_DIR"

    cd "$KERNEL_DIR"

    # Copy kernel image
    cp arch/x86/boot/bzImage "$OUTPUT_DIR/vmlinuz"

    # Install modules to temporary directory
    make INSTALL_MOD_PATH="$OUTPUT_DIR/modules" modules_install

    # Create initramfs (if tools available)
    if command -v mkinitramfs &> /dev/null; then
        print_info "Creating initramfs..."
        mkinitramfs -o "$OUTPUT_DIR/initrd.img"
    else
        print_warning "mkinitramfs not found, skipping initramfs creation"
    fi

    print_success "Kernel installed to $OUTPUT_DIR"
}

show_info() {
    cd "$KERNEL_DIR"

    local version=$(make kernelversion)

    echo ""
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  ZounuxOS Kernel Build Complete"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo "  Kernel Version: $version"
    echo "  Build Directory: $BUILD_DIR"
    echo "  Output Directory: $OUTPUT_DIR"
    echo ""
    echo "  Files:"
    echo "    - vmlinuz: $OUTPUT_DIR/vmlinuz"
    echo "    - initrd:  $OUTPUT_DIR/initrd.img"
    echo "    - modules: $OUTPUT_DIR/modules/"
    echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
    echo ""
}

# Main execution
main() {
    echo ""
    echo "╔═══════════════════════════════════════╗"
    echo "║   ZounuxOS Kernel Build System       ║"
    echo "╚═══════════════════════════════════════╝"
    echo ""

    check_dependencies
    prepare_config
    build_kernel
    install_kernel
    show_info

    print_success "Kernel build complete!"
}

# Run main function
main "$@"
