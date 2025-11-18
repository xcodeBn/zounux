#!/usr/bin/env python3
"""
ZounuxOS Package Manager
User-friendly package installation and management
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib, Gdk, Pango
import subprocess
import threading
import json
import os

class PackageInfo:
    """Store package information"""
    def __init__(self, name, version="", description="", installed=False, size=""):
        self.name = name
        self.version = version
        self.description = description
        self.installed = installed
        self.size = size
        self.category = "Other"

class ZounuxPackageManager(Gtk.Window):
    def __init__(self):
        super().__init__(title="ZounuxOS Package Manager")
        self.set_default_size(1100, 750)
        self.set_position(Gtk.WindowPosition.CENTER)

        # State
        self.packages = {}
        self.filter_category = "All"
        self.filter_text = ""
        self.filter_installed = False

        # Apply styling
        self.apply_styling()

        # Create UI
        self.create_ui()

        # Load packages
        GLib.idle_add(self.load_packages)

    def apply_styling(self):
        """Apply custom CSS styling"""
        css_provider = Gtk.CssProvider()
        css = b"""
        window {
            background: #1e1e2e;
        }

        .header-bar {
            background: linear-gradient(to right, #667eea, #764ba2);
            color: white;
            padding: 15px;
        }

        .package-card {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 8px;
            padding: 15px;
            margin: 8px;
        }

        .package-card:hover {
            background: #45475a;
            border-color: #667eea;
        }

        .installed-badge {
            background: #a6e3a1;
            color: #1e1e2e;
            border-radius: 12px;
            padding: 4px 12px;
            font-weight: bold;
            font-size: 11px;
        }

        .category-badge {
            background: #667eea;
            color: white;
            border-radius: 12px;
            padding: 4px 12px;
            font-size: 11px;
        }

        button {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 8px 16px;
            color: #cdd6f4;
        }

        button:hover {
            background: #45475a;
            border-color: #667eea;
        }

        .install-button {
            background: #a6e3a1;
            color: #1e1e2e;
            border: none;
        }

        .install-button:hover {
            background: #b4e7b4;
        }

        .remove-button {
            background: #f38ba8;
            color: #1e1e2e;
            border: none;
        }

        .remove-button:hover {
            background: #f5c2e7;
        }

        .update-button {
            background: #f9e2af;
            color: #1e1e2e;
            border: none;
        }

        entry {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 10px;
            color: #cdd6f4;
        }

        .sidebar {
            background: #313244;
            border-right: 1px solid #45475a;
        }

        .sidebar row {
            padding: 12px;
            border-radius: 0;
        }

        .sidebar row:hover {
            background: #45475a;
        }

        .sidebar row:selected {
            background: #667eea;
            color: white;
        }
        """
        css_provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def create_ui(self):
        """Create main UI"""
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(main_box)

        # Header
        header = self.create_header()
        main_box.pack_start(header, False, False, 0)

        # Main content
        paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        main_box.pack_start(paned, True, True, 0)

        # Sidebar
        sidebar = self.create_sidebar()
        paned.add1(sidebar)
        paned.set_position(200)

        # Content area with notebook
        notebook = Gtk.Notebook()
        notebook.set_show_tabs(True)
        paned.add2(notebook)

        # Browse tab
        browse_page = self.create_browse_page()
        notebook.append_page(browse_page, Gtk.Label(label="Browse"))

        # Installed tab
        installed_page = self.create_installed_page()
        notebook.append_page(installed_page, Gtk.Label(label="Installed"))

        # Updates tab
        updates_page = self.create_updates_page()
        notebook.append_page(updates_page, Gtk.Label(label="Updates"))

        # Status bar
        statusbar = self.create_statusbar()
        main_box.pack_start(statusbar, False, False, 0)

    def create_header(self):
        """Create header bar"""
        header_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        header_box.get_style_context().add_class('header-bar')
        header_box.set_margin_start(10)
        header_box.set_margin_end(10)
        header_box.set_margin_top(10)
        header_box.set_margin_bottom(10)

        # Title
        title = Gtk.Label()
        title.set_markup('<span size="large" weight="bold">📦 Package Manager</span>')
        header_box.pack_start(title, False, False, 0)

        # Spacer
        header_box.pack_start(Gtk.Label(), True, True, 0)

        # Search
        self.search_entry = Gtk.SearchEntry()
        self.search_entry.set_placeholder_text("Search packages...")
        self.search_entry.set_size_request(300, -1)
        self.search_entry.connect("search-changed", self.on_search_changed)
        header_box.pack_start(self.search_entry, False, False, 0)

        return header_box

    def create_sidebar(self):
        """Create category sidebar"""
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled.get_style_context().add_class('sidebar')
        scrolled.set_size_request(200, -1)

        self.category_list = Gtk.ListBox()
        self.category_list.set_selection_mode(Gtk.SelectionMode.SINGLE)
        self.category_list.connect("row-selected", self.on_category_selected)

        categories = [
            ("All", "📦"),
            ("Development", "💻"),
            ("Graphics", "🎨"),
            ("Internet", "🌐"),
            ("Multimedia", "🎵"),
            ("Office", "📄"),
            ("Games", "🎮"),
            ("System", "⚙️"),
            ("Utilities", "🔧")
        ]

        for name, icon in categories:
            row = Gtk.ListBoxRow()
            box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            box.set_margin_start(10)
            box.set_margin_end(10)
            box.set_margin_top(8)
            box.set_margin_bottom(8)

            icon_label = Gtk.Label(label=icon)
            box.pack_start(icon_label, False, False, 0)

            name_label = Gtk.Label(label=name)
            name_label.set_halign(Gtk.Align.START)
            box.pack_start(name_label, True, True, 0)

            row.add(box)
            row.category = name
            self.category_list.add(row)

        self.category_list.select_row(self.category_list.get_row_at_index(0))

        scrolled.add(self.category_list)
        return scrolled

    def create_browse_page(self):
        """Create package browse page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)

        # Toolbar
        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)

        refresh_btn = Gtk.Button(label="🔄 Refresh")
        refresh_btn.connect("clicked", self.on_refresh_clicked)
        toolbar.pack_start(refresh_btn, False, False, 0)

        toolbar.pack_start(Gtk.Label(), True, True, 0)

        self.package_count_label = Gtk.Label(label="0 packages")
        toolbar.pack_start(self.package_count_label, False, False, 0)

        box.pack_start(toolbar, False, False, 0)

        # Package list
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.package_list_box = Gtk.ListBox()
        self.package_list_box.set_selection_mode(Gtk.SelectionMode.NONE)
        scrolled.add(self.package_list_box)

        box.pack_start(scrolled, True, True, 0)

        return box

    def create_installed_page(self):
        """Create installed packages page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)

        # Toolbar
        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)

        clean_btn = Gtk.Button(label="🧹 Clean Cache")
        clean_btn.connect("clicked", self.on_clean_cache)
        toolbar.pack_start(clean_btn, False, False, 0)

        autoremove_btn = Gtk.Button(label="🗑️ Remove Unused")
        autoremove_btn.connect("clicked", self.on_autoremove)
        toolbar.pack_start(autoremove_btn, False, False, 0)

        toolbar.pack_start(Gtk.Label(), True, True, 0)

        self.installed_count_label = Gtk.Label(label="0 installed")
        toolbar.pack_start(self.installed_count_label, False, False, 0)

        box.pack_start(toolbar, False, False, 0)

        # Installed list
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.installed_list_box = Gtk.ListBox()
        self.installed_list_box.set_selection_mode(Gtk.SelectionMode.NONE)
        scrolled.add(self.installed_list_box)

        box.pack_start(scrolled, True, True, 0)

        return box

    def create_updates_page(self):
        """Create updates page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)

        # Toolbar
        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)

        check_btn = Gtk.Button(label="🔍 Check for Updates")
        check_btn.connect("clicked", self.on_check_updates)
        toolbar.pack_start(check_btn, False, False, 0)

        toolbar.pack_start(Gtk.Label(), True, True, 0)

        update_all_btn = Gtk.Button(label="⬆️ Update All")
        update_all_btn.get_style_context().add_class('update-button')
        update_all_btn.connect("clicked", self.on_update_all)
        toolbar.pack_start(update_all_btn, False, False, 0)

        box.pack_start(toolbar, False, False, 0)

        # Updates list
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.updates_list_box = Gtk.ListBox()
        self.updates_list_box.set_selection_mode(Gtk.SelectionMode.NONE)
        scrolled.add(self.updates_list_box)

        box.pack_start(scrolled, True, True, 0)

        return box

    def create_statusbar(self):
        """Create status bar"""
        statusbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        statusbar.set_margin_start(10)
        statusbar.set_margin_end(10)
        statusbar.set_margin_top(5)
        statusbar.set_margin_bottom(5)

        self.status_label = Gtk.Label(label="Ready")
        self.status_label.set_halign(Gtk.Align.START)
        statusbar.pack_start(self.status_label, True, True, 0)

        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.set_size_request(200, -1)
        self.progress_bar.set_show_text(True)
        self.progress_bar.set_no_show_all(True)
        statusbar.pack_start(self.progress_bar, False, False, 0)

        return statusbar

    def load_packages(self):
        """Load package database"""
        self.set_status("Loading packages...")

        # Mock package data
        mock_packages = [
            PackageInfo("firefox", "120.0", "Fast and private web browser", False, "85 MB"),
            PackageInfo("gimp", "2.10", "GNU Image Manipulation Program", True, "120 MB"),
            PackageInfo("vlc", "3.0.18", "Multimedia player", True, "65 MB"),
            PackageInfo("code", "1.85", "Visual Studio Code editor", False, "95 MB"),
            PackageInfo("libreoffice", "7.5", "Office suite", True, "450 MB"),
            PackageInfo("blender", "4.0", "3D creation suite", False, "280 MB"),
            PackageInfo("inkscape", "1.3", "Vector graphics editor", False, "75 MB"),
            PackageInfo("audacity", "3.4", "Audio editor", False, "45 MB"),
            PackageInfo("thunderbird", "115.0", "Email client", False, "75 MB"),
            PackageInfo("telegram", "4.14", "Messaging app", True, "55 MB"),
        ]

        # Assign categories
        categories = {
            "firefox": "Internet",
            "thunderbird": "Internet",
            "telegram": "Internet",
            "gimp": "Graphics",
            "inkscape": "Graphics",
            "blender": "Graphics",
            "vlc": "Multimedia",
            "audacity": "Multimedia",
            "libreoffice": "Office",
            "code": "Development"
        }

        for pkg in mock_packages:
            pkg.category = categories.get(pkg.name, "Other")
            self.packages[pkg.name] = pkg

        # Update UI
        GLib.idle_add(self.update_package_lists)
        GLib.idle_add(self.set_status, "Ready")

        return False

    def update_package_lists(self):
        """Update all package lists"""
        # Clear lists
        for child in self.package_list_box.get_children():
            self.package_list_box.remove(child)
        for child in self.installed_list_box.get_children():
            self.installed_list_box.remove(child)

        # Filter packages
        filtered_packages = []
        installed_packages = []

        for pkg in self.packages.values():
            # Category filter
            if self.filter_category != "All" and pkg.category != self.filter_category:
                continue

            # Search filter
            if self.filter_text and self.filter_text.lower() not in pkg.name.lower() \
                    and self.filter_text.lower() not in pkg.description.lower():
                continue

            filtered_packages.append(pkg)
            if pkg.installed:
                installed_packages.append(pkg)

        # Sort alphabetically
        filtered_packages.sort(key=lambda p: p.name)
        installed_packages.sort(key=lambda p: p.name)

        # Add to browse list
        for pkg in filtered_packages:
            row = self.create_package_row(pkg)
            self.package_list_box.add(row)

        # Add to installed list
        for pkg in installed_packages:
            row = self.create_package_row(pkg, show_install=False)
            self.installed_list_box.add(row)

        self.package_list_box.show_all()
        self.installed_list_box.show_all()

        # Update counts
        self.package_count_label.set_text(f"{len(filtered_packages)} packages")
        self.installed_count_label.set_text(f"{len(installed_packages)} installed")

        return False

    def create_package_row(self, pkg, show_install=True):
        """Create package list row"""
        row = Gtk.ListBoxRow()
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        box.get_style_context().add_class('package-card')
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(5)
        box.set_margin_bottom(5)

        # Icon placeholder
        icon_label = Gtk.Label(label="📦")
        icon_label.set_size_request(32, 32)
        box.pack_start(icon_label, False, False, 0)

        # Package info
        info_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)

        # Name and version
        name_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        name_label = Gtk.Label()
        name_label.set_markup(f'<b>{pkg.name}</b>')
        name_label.set_halign(Gtk.Align.START)
        name_box.pack_start(name_label, False, False, 0)

        version_label = Gtk.Label(label=pkg.version)
        version_label.set_halign(Gtk.Align.START)
        version_label.set_opacity(0.7)
        name_box.pack_start(version_label, False, False, 0)

        if pkg.installed:
            installed_badge = Gtk.Label()
            installed_badge.set_markup('<span class="installed-badge">✓ Installed</span>')
            name_box.pack_start(installed_badge, False, False, 0)

        category_badge = Gtk.Label()
        category_badge.set_markup(f'<span class="category-badge">{pkg.category}</span>')
        name_box.pack_start(category_badge, False, False, 0)

        info_box.pack_start(name_box, False, False, 0)

        # Description
        desc_label = Gtk.Label(label=pkg.description)
        desc_label.set_halign(Gtk.Align.START)
        desc_label.set_opacity(0.8)
        desc_label.set_line_wrap(True)
        desc_label.set_max_width_chars(60)
        info_box.pack_start(desc_label, False, False, 0)

        # Size
        size_label = Gtk.Label(label=f"Size: {pkg.size}")
        size_label.set_halign(Gtk.Align.START)
        size_label.set_opacity(0.6)
        info_box.pack_start(size_label, False, False, 0)

        box.pack_start(info_box, True, True, 0)

        # Actions
        if show_install:
            if pkg.installed:
                remove_btn = Gtk.Button(label="Remove")
                remove_btn.get_style_context().add_class('remove-button')
                remove_btn.connect("clicked", self.on_remove_package, pkg)
                box.pack_start(remove_btn, False, False, 0)
            else:
                install_btn = Gtk.Button(label="Install")
                install_btn.get_style_context().add_class('install-button')
                install_btn.connect("clicked", self.on_install_package, pkg)
                box.pack_start(install_btn, False, False, 0)
        else:
            remove_btn = Gtk.Button(label="Remove")
            remove_btn.get_style_context().add_class('remove-button')
            remove_btn.connect("clicked", self.on_remove_package, pkg)
            box.pack_start(remove_btn, False, False, 0)

        details_btn = Gtk.Button(label="Details")
        details_btn.connect("clicked", self.on_show_details, pkg)
        box.pack_start(details_btn, False, False, 0)

        row.add(box)
        return row

    def set_status(self, message):
        """Set status bar message"""
        self.status_label.set_text(message)

    def show_progress(self, show=True):
        """Show/hide progress bar"""
        if show:
            self.progress_bar.show()
        else:
            self.progress_bar.hide()

    # Event handlers
    def on_category_selected(self, listbox, row):
        """Handle category selection"""
        if row:
            self.filter_category = row.category
            self.update_package_lists()

    def on_search_changed(self, entry):
        """Handle search text change"""
        self.filter_text = entry.get_text()
        self.update_package_lists()

    def on_refresh_clicked(self, button):
        """Handle refresh button"""
        self.set_status("Refreshing package list...")
        self.show_progress()
        # In production: apt update
        GLib.timeout_add(1000, self.load_packages)
        GLib.timeout_add(1500, self.show_progress, False)

    def on_install_package(self, button, pkg):
        """Handle package installation"""
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=0,
            type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=f"Install {pkg.name}?"
        )
        dialog.format_secondary_text(
            f"This will install {pkg.name} {pkg.version}\n"
            f"Download size: {pkg.size}"
        )

        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.YES:
            self.set_status(f"Installing {pkg.name}...")
            self.show_progress()

            # Mock installation
            def install():
                import time
                time.sleep(2)
                pkg.installed = True
                GLib.idle_add(self.update_package_lists)
                GLib.idle_add(self.set_status, f"{pkg.name} installed successfully")
                GLib.idle_add(self.show_progress, False)

            thread = threading.Thread(target=install)
            thread.daemon = True
            thread.start()

    def on_remove_package(self, button, pkg):
        """Handle package removal"""
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=0,
            type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=f"Remove {pkg.name}?"
        )
        dialog.format_secondary_text(
            f"This will remove {pkg.name} from your system."
        )

        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.YES:
            self.set_status(f"Removing {pkg.name}...")
            self.show_progress()

            # Mock removal
            def remove():
                import time
                time.sleep(1)
                pkg.installed = False
                GLib.idle_add(self.update_package_lists)
                GLib.idle_add(self.set_status, f"{pkg.name} removed successfully")
                GLib.idle_add(self.show_progress, False)

            thread = threading.Thread(target=remove)
            thread.daemon = True
            thread.start()

    def on_show_details(self, button, pkg):
        """Show package details"""
        dialog = Gtk.Dialog(title=f"{pkg.name} - Details", parent=self)
        dialog.set_default_size(500, 400)

        box = dialog.get_content_area()
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)

        grid = Gtk.Grid()
        grid.set_row_spacing(10)
        grid.set_column_spacing(20)

        details = {
            "Name": pkg.name,
            "Version": pkg.version,
            "Category": pkg.category,
            "Size": pkg.size,
            "Status": "Installed" if pkg.installed else "Not installed",
            "Description": pkg.description
        }

        row = 0
        for key, value in details.items():
            label = Gtk.Label()
            label.set_markup(f'<b>{key}:</b>')
            label.set_halign(Gtk.Align.START)
            grid.attach(label, 0, row, 1, 1)

            value_label = Gtk.Label(label=value)
            value_label.set_halign(Gtk.Align.START)
            value_label.set_line_wrap(True)
            value_label.set_max_width_chars(40)
            grid.attach(value_label, 1, row, 1, 1)

            row += 1

        box.pack_start(grid, True, True, 0)

        dialog.add_button("Close", Gtk.ResponseType.CLOSE)
        dialog.show_all()
        dialog.run()
        dialog.destroy()

    def on_check_updates(self, button):
        """Check for updates"""
        self.set_status("Checking for updates...")
        self.show_progress()
        GLib.timeout_add(2000, self.show_message, "System is up to date!")
        GLib.timeout_add(2000, self.show_progress, False)
        GLib.timeout_add(2000, self.set_status, "Ready")

    def on_update_all(self, button):
        """Update all packages"""
        self.set_status("Updating all packages...")
        self.show_progress()
        GLib.timeout_add(3000, self.show_message, "All packages updated!")
        GLib.timeout_add(3000, self.show_progress, False)
        GLib.timeout_add(3000, self.set_status, "Ready")

    def on_clean_cache(self, button):
        """Clean package cache"""
        self.set_status("Cleaning package cache...")
        self.show_progress()
        GLib.timeout_add(1000, self.show_message, "Cache cleaned successfully!")
        GLib.timeout_add(1000, self.show_progress, False)
        GLib.timeout_add(1000, self.set_status, "Ready")

    def on_autoremove(self, button):
        """Remove unused packages"""
        self.set_status("Removing unused packages...")
        self.show_progress()
        GLib.timeout_add(1500, self.show_message, "Unused packages removed!")
        GLib.timeout_add(1500, self.show_progress, False)
        GLib.timeout_add(1500, self.set_status, "Ready")

    def show_message(self, message):
        """Show info message"""
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=0,
            type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=message
        )
        dialog.run()
        dialog.destroy()
        return False

def main():
    """Main entry point"""
    app = ZounuxPackageManager()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
