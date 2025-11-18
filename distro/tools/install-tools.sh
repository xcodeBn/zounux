#!/bin/bash
# ZounuxOS System Tools Installer
# Installs all ZounuxOS system utilities

set -e

RED='\033[0;31m'
GREEN='\033[0;32m'
BLUE='\033[0;34m'
NC='\033[0m'

print_info() {
    echo -e "${BLUE}[INFO]${NC} $1"
}

print_success() {
    echo -e "${GREEN}[SUCCESS]${NC} $1"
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

install_dependencies() {
    print_info "Installing dependencies..."

    apt-get update
    apt-get install -y \
        python3 \
        python3-gi \
        python3-psutil \
        gir1.2-gtk-3.0

    print_success "Dependencies installed"
}

install_tools() {
    print_info "Installing ZounuxOS system tools..."

    # Create tools directory
    mkdir -p /usr/share/zounux-tools

    # Copy all tools
    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

    cp -r "$SCRIPT_DIR"/task-manager /usr/share/zounux-tools/
    cp -r "$SCRIPT_DIR"/network-manager /usr/share/zounux-tools/
    cp -r "$SCRIPT_DIR"/package-manager /usr/share/zounux-tools/
    cp -r "$SCRIPT_DIR"/system-cleaner /usr/share/zounux-tools/
    cp -r "$SCRIPT_DIR"/disk-manager /usr/share/zounux-tools/
    cp -r "$SCRIPT_DIR"/startup-manager /usr/share/zounux-tools/

    # Make executable
    chmod +x /usr/share/zounux-tools/*/zounux-*.py

    print_success "Tools installed"
}

install_desktop_entries() {
    print_info "Installing desktop entries..."

    SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
    DESKTOP_DIR="$(dirname "$SCRIPT_DIR")/desktop/applications"

    # Install desktop files
    cp "$DESKTOP_DIR"/*.desktop /usr/share/applications/

    # Update desktop database
    update-desktop-database /usr/share/applications/

    print_success "Desktop entries installed"
}

create_menu_structure() {
    print_info "Creating menu structure..."

    # Create ZounuxOS Tools menu category
    cat > /usr/share/desktop-directories/zounux-tools.directory << EOF
[Desktop Entry]
Version=1.0
Type=Directory
Name=ZounuxOS Tools
Icon=applications-system
EOF

    print_success "Menu structure created"
}

main() {
    echo ""
    echo "╔═══════════════════════════════════════╗"
    echo "║   ZounuxOS Tools Installer           ║"
    echo "╚═══════════════════════════════════════╝"
    echo ""

    check_root
    install_dependencies
    install_tools
    install_desktop_entries
    create_menu_structure

    echo ""
    print_success "Installation complete!"
    echo ""
    echo "Available tools:"
    echo "  • Task Manager (System Monitor)"
    echo "  • Network Manager"
    echo "  • Package Manager"
    echo "  • System Cleaner"
    echo "  • Disk Manager"
    echo "  • Startup Applications"
    echo ""
    echo "Find them in: Applications → System"
    echo ""
}

main "$@"
