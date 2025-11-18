#!/usr/bin/env python3
"""
ZounuxOS Graphical Installer
Modern, user-friendly installation system
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib, Gdk
import subprocess
import os
import sys
import json
import threading

class ZounuxInstaller(Gtk.Window):
    def __init__(self):
        super().__init__(title="ZounuxOS Installer")
        self.set_default_size(800, 600)
        self.set_position(Gtk.WindowPosition.CENTER)
        self.set_resizable(False)

        # Installation state
        self.install_data = {
            'language': 'English',
            'timezone': 'UTC',
            'keyboard': 'us',
            'username': '',
            'password': '',
            'hostname': 'zounux',
            'disk': None,
            'partition_scheme': 'auto'
        }

        self.current_page = 0
        self.pages = []

        # Apply custom styling
        self.apply_custom_style()

        # Create main container
        self.main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(self.main_box)

        # Create header
        self.create_header()

        # Create content area
        self.content_stack = Gtk.Stack()
        self.content_stack.set_transition_type(Gtk.StackTransitionType.SLIDE_LEFT_RIGHT)
        self.content_stack.set_transition_duration(300)
        self.main_box.pack_start(self.content_stack, True, True, 0)

        # Create pages
        self.create_welcome_page()
        self.create_language_page()
        self.create_location_page()
        self.create_keyboard_page()
        self.create_disk_page()
        self.create_user_page()
        self.create_summary_page()
        self.create_install_page()
        self.create_complete_page()

        # Create navigation footer
        self.create_footer()

        # Show first page
        self.content_stack.set_visible_child(self.pages[0])

    def apply_custom_style(self):
        """Apply custom GTK CSS styling"""
        css_provider = Gtk.CssProvider()
        css = b"""
        window {
            background: #f5f5f5;
        }

        .header {
            background: linear-gradient(to right, #667eea, #764ba2);
            color: white;
            padding: 20px;
        }

        .header-title {
            font-size: 24px;
            font-weight: bold;
        }

        .header-subtitle {
            font-size: 14px;
            opacity: 0.9;
        }

        .page-title {
            font-size: 28px;
            font-weight: bold;
            color: #333;
            margin: 20px;
        }

        .page-subtitle {
            font-size: 14px;
            color: #666;
            margin-bottom: 30px;
        }

        .welcome-box {
            background: white;
            border-radius: 10px;
            padding: 40px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }

        .btn-primary {
            background: #667eea;
            color: white;
            border-radius: 5px;
            padding: 10px 20px;
            font-weight: bold;
        }

        .btn-primary:hover {
            background: #5568d3;
        }

        .install-progress {
            margin: 20px;
        }
        """
        css_provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def create_header(self):
        """Create installer header"""
        header_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        header_box.get_style_context().add_class('header')

        title = Gtk.Label()
        title.set_markup('<span class="header-title">ZounuxOS</span>')
        title.get_style_context().add_class('header-title')
        title.set_halign(Gtk.Align.START)
        header_box.pack_start(title, False, False, 0)

        subtitle = Gtk.Label(label="Simple. Modern. Powerful.")
        subtitle.get_style_context().add_class('header-subtitle')
        subtitle.set_halign(Gtk.Align.START)
        header_box.pack_start(subtitle, False, False, 0)

        self.main_box.pack_start(header_box, False, False, 0)

    def create_welcome_page(self):
        """Create welcome page"""
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        page.set_halign(Gtk.Align.CENTER)
        page.set_valign(Gtk.Align.CENTER)

        welcome_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        welcome_box.get_style_context().add_class('welcome-box')

        # Logo placeholder
        logo = Gtk.Label()
        logo.set_markup('<span size="48000">🚀</span>')
        welcome_box.pack_start(logo, False, False, 0)

        title = Gtk.Label()
        title.set_markup('<span size="x-large" weight="bold">Welcome to ZounuxOS</span>')
        welcome_box.pack_start(title, False, False, 0)

        description = Gtk.Label(
            label="A modern Linux distribution designed for everyone.\n"
                  "This installer will guide you through the installation process."
        )
        description.set_line_wrap(True)
        description.set_justify(Gtk.Justification.CENTER)
        welcome_box.pack_start(description, False, False, 0)

        # Feature list
        features_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        features = [
            "✓ Easy installation process",
            "✓ Modern and beautiful interface",
            "✓ Automatic hardware detection",
            "✓ Pre-installed essential applications"
        ]

        for feature in features:
            label = Gtk.Label(label=feature)
            label.set_halign(Gtk.Align.START)
            features_box.pack_start(label, False, False, 0)

        welcome_box.pack_start(features_box, False, False, 0)

        page.pack_start(welcome_box, False, False, 0)

        self.content_stack.add_named(page, "welcome")
        self.pages.append(page)

    def create_language_page(self):
        """Create language selection page"""
        page = self.create_page_template(
            "Choose Your Language",
            "Select your preferred language for the system"
        )

        # Language list
        languages = [
            "English", "Español", "Français", "Deutsch",
            "Italiano", "Português", "中文", "日本語",
            "한국어", "Русский", "العربية"
        ]

        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        listbox = Gtk.ListBox()
        listbox.set_selection_mode(Gtk.SelectionMode.SINGLE)

        for lang in languages:
            row = Gtk.ListBoxRow()
            label = Gtk.Label(label=lang)
            label.set_halign(Gtk.Align.START)
            label.set_margin_start(20)
            label.set_margin_end(20)
            label.set_margin_top(10)
            label.set_margin_bottom(10)
            row.add(label)
            listbox.add(row)

        listbox.select_row(listbox.get_row_at_index(0))
        scrolled.add(listbox)
        page.pack_start(scrolled, True, True, 0)

        self.content_stack.add_named(page, "language")
        self.pages.append(page)

    def create_location_page(self):
        """Create timezone/location selection page"""
        page = self.create_page_template(
            "Select Your Location",
            "Choose your timezone for accurate time settings"
        )

        # Timezone selection
        tz_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)

        region_label = Gtk.Label(label="Region:")
        region_label.set_halign(Gtk.Align.START)
        tz_box.pack_start(region_label, False, False, 0)

        region_combo = Gtk.ComboBoxText()
        regions = ["America", "Europe", "Asia", "Africa", "Australia", "Pacific"]
        for region in regions:
            region_combo.append_text(region)
        region_combo.set_active(0)
        tz_box.pack_start(region_combo, False, False, 0)

        city_label = Gtk.Label(label="City:")
        city_label.set_halign(Gtk.Align.START)
        tz_box.pack_start(city_label, False, False, 0)

        city_combo = Gtk.ComboBoxText()
        cities = ["New_York", "Los_Angeles", "Chicago", "Denver"]
        for city in cities:
            city_combo.append_text(city)
        city_combo.set_active(0)
        tz_box.pack_start(city_combo, False, False, 0)

        page.pack_start(tz_box, False, False, 0)

        self.content_stack.add_named(page, "location")
        self.pages.append(page)

    def create_keyboard_page(self):
        """Create keyboard layout selection page"""
        page = self.create_page_template(
            "Keyboard Layout",
            "Select your keyboard layout"
        )

        # Test input
        test_entry = Gtk.Entry()
        test_entry.set_placeholder_text("Test your keyboard here...")
        page.pack_start(test_entry, False, False, 0)

        # Layout list
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        listbox = Gtk.ListBox()
        layouts = [
            "English (US)", "English (UK)", "German", "French",
            "Spanish", "Italian", "Portuguese", "Russian"
        ]

        for layout in layouts:
            row = Gtk.ListBoxRow()
            label = Gtk.Label(label=layout)
            label.set_halign(Gtk.Align.START)
            label.set_margin_start(20)
            label.set_margin_end(20)
            label.set_margin_top(10)
            label.set_margin_bottom(10)
            row.add(label)
            listbox.add(row)

        listbox.select_row(listbox.get_row_at_index(0))
        scrolled.add(listbox)
        page.pack_start(scrolled, True, True, 0)

        self.content_stack.add_named(page, "keyboard")
        self.pages.append(page)

    def create_disk_page(self):
        """Create disk partitioning page"""
        page = self.create_page_template(
            "Installation Location",
            "Choose where to install ZounuxOS"
        )

        # Partition options
        options_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)

        # Automatic partitioning
        auto_radio = Gtk.RadioButton.new_with_label_from_widget(None,
            "Erase disk and install ZounuxOS (Recommended for beginners)")
        options_box.pack_start(auto_radio, False, False, 0)

        # Manual partitioning
        manual_radio = Gtk.RadioButton.new_from_widget(auto_radio)
        manual_radio.set_label("Manual partitioning (Advanced)")
        options_box.pack_start(manual_radio, False, False, 0)

        # Disk selection
        disk_label = Gtk.Label(label="\nSelect disk:")
        disk_label.set_halign(Gtk.Align.START)
        options_box.pack_start(disk_label, False, False, 0)

        disk_combo = Gtk.ComboBoxText()
        disk_combo.append_text("/dev/sda - 256 GB")
        disk_combo.append_text("/dev/nvme0n1 - 512 GB")
        disk_combo.set_active(0)
        options_box.pack_start(disk_combo, False, False, 0)

        # Warning
        warning = Gtk.Label()
        warning.set_markup('<span color="red">⚠ All data on the selected disk will be erased!</span>')
        options_box.pack_start(warning, False, False, 0)

        page.pack_start(options_box, False, False, 0)

        self.content_stack.add_named(page, "disk")
        self.pages.append(page)

    def create_user_page(self):
        """Create user account setup page"""
        page = self.create_page_template(
            "Create Your Account",
            "Set up your user account and password"
        )

        # Form
        form_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)

        # Full name
        name_label = Gtk.Label(label="Full Name:")
        name_label.set_halign(Gtk.Align.START)
        form_box.pack_start(name_label, False, False, 0)

        self.name_entry = Gtk.Entry()
        self.name_entry.set_placeholder_text("John Doe")
        form_box.pack_start(self.name_entry, False, False, 0)

        # Username
        username_label = Gtk.Label(label="Username:")
        username_label.set_halign(Gtk.Align.START)
        form_box.pack_start(username_label, False, False, 0)

        self.username_entry = Gtk.Entry()
        self.username_entry.set_placeholder_text("johndoe")
        form_box.pack_start(self.username_entry, False, False, 0)

        # Computer name
        hostname_label = Gtk.Label(label="Computer Name:")
        hostname_label.set_halign(Gtk.Align.START)
        form_box.pack_start(hostname_label, False, False, 0)

        self.hostname_entry = Gtk.Entry()
        self.hostname_entry.set_placeholder_text("zounux-pc")
        form_box.pack_start(self.hostname_entry, False, False, 0)

        # Password
        password_label = Gtk.Label(label="Password:")
        password_label.set_halign(Gtk.Align.START)
        form_box.pack_start(password_label, False, False, 0)

        self.password_entry = Gtk.Entry()
        self.password_entry.set_visibility(False)
        self.password_entry.set_placeholder_text("Enter password")
        form_box.pack_start(self.password_entry, False, False, 0)

        # Confirm password
        confirm_label = Gtk.Label(label="Confirm Password:")
        confirm_label.set_halign(Gtk.Align.START)
        form_box.pack_start(confirm_label, False, False, 0)

        self.confirm_entry = Gtk.Entry()
        self.confirm_entry.set_visibility(False)
        self.confirm_entry.set_placeholder_text("Confirm password")
        form_box.pack_start(self.confirm_entry, False, False, 0)

        page.pack_start(form_box, False, False, 0)

        self.content_stack.add_named(page, "user")
        self.pages.append(page)

    def create_summary_page(self):
        """Create installation summary page"""
        page = self.create_page_template(
            "Review Your Choices",
            "Please review before starting installation"
        )

        summary_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)

        self.summary_label = Gtk.Label()
        self.summary_label.set_halign(Gtk.Align.START)
        self.summary_label.set_line_wrap(True)
        summary_box.pack_start(self.summary_label, False, False, 0)

        page.pack_start(summary_box, False, False, 0)

        self.content_stack.add_named(page, "summary")
        self.pages.append(page)

    def create_install_page(self):
        """Create installation progress page"""
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        page.set_margin_start(50)
        page.set_margin_end(50)
        page.set_margin_top(50)
        page.set_margin_bottom(50)

        title = Gtk.Label()
        title.set_markup('<span size="x-large" weight="bold">Installing ZounuxOS</span>')
        page.pack_start(title, False, False, 0)

        subtitle = Gtk.Label(label="Please wait while we install your system...")
        page.pack_start(subtitle, False, False, 0)

        # Progress bar
        self.progress_bar = Gtk.ProgressBar()
        self.progress_bar.set_show_text(True)
        page.pack_start(self.progress_bar, False, False, 0)

        # Status label
        self.status_label = Gtk.Label(label="Preparing installation...")
        self.status_label.set_halign(Gtk.Align.START)
        page.pack_start(self.status_label, False, False, 0)

        # Log view
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)

        self.log_view = Gtk.TextView()
        self.log_view.set_editable(False)
        self.log_view.set_cursor_visible(False)
        self.log_view.set_wrap_mode(Gtk.WrapMode.WORD)
        scrolled.add(self.log_view)

        page.pack_start(scrolled, True, True, 0)

        self.content_stack.add_named(page, "install")
        self.pages.append(page)

    def create_complete_page(self):
        """Create installation complete page"""
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        page.set_halign(Gtk.Align.CENTER)
        page.set_valign(Gtk.Align.CENTER)

        # Success icon
        icon = Gtk.Label()
        icon.set_markup('<span size="72000">✓</span>')
        page.pack_start(icon, False, False, 0)

        title = Gtk.Label()
        title.set_markup('<span size="x-large" weight="bold">Installation Complete!</span>')
        page.pack_start(title, False, False, 0)

        message = Gtk.Label(
            label="ZounuxOS has been successfully installed on your computer.\n"
                  "Please restart your computer to start using ZounuxOS."
        )
        message.set_line_wrap(True)
        message.set_justify(Gtk.Justification.CENTER)
        page.pack_start(message, False, False, 0)

        # Restart button
        restart_btn = Gtk.Button(label="Restart Now")
        restart_btn.get_style_context().add_class('btn-primary')
        restart_btn.connect("clicked", self.on_restart_clicked)
        page.pack_start(restart_btn, False, False, 0)

        self.content_stack.add_named(page, "complete")
        self.pages.append(page)

    def create_page_template(self, title, subtitle):
        """Create a standard page template"""
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        page.set_margin_start(50)
        page.set_margin_end(50)
        page.set_margin_top(30)
        page.set_margin_bottom(30)

        title_label = Gtk.Label()
        title_label.set_markup(f'<span size="x-large" weight="bold">{title}</span>')
        title_label.set_halign(Gtk.Align.START)
        page.pack_start(title_label, False, False, 0)

        subtitle_label = Gtk.Label(label=subtitle)
        subtitle_label.set_halign(Gtk.Align.START)
        subtitle_label.get_style_context().add_class('page-subtitle')
        page.pack_start(subtitle_label, False, False, 0)

        return page

    def create_footer(self):
        """Create navigation footer"""
        footer = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        footer.set_margin_start(20)
        footer.set_margin_end(20)
        footer.set_margin_top(10)
        footer.set_margin_bottom(10)

        self.back_btn = Gtk.Button(label="← Back")
        self.back_btn.connect("clicked", self.on_back_clicked)
        footer.pack_start(self.back_btn, False, False, 0)

        # Spacer
        footer.pack_start(Gtk.Label(), True, True, 0)

        self.next_btn = Gtk.Button(label="Next →")
        self.next_btn.get_style_context().add_class('btn-primary')
        self.next_btn.connect("clicked", self.on_next_clicked)
        footer.pack_start(self.next_btn, False, False, 0)

        self.main_box.pack_start(footer, False, False, 0)

        self.update_navigation_buttons()

    def update_navigation_buttons(self):
        """Update navigation button states"""
        self.back_btn.set_sensitive(self.current_page > 0)

        if self.current_page == len(self.pages) - 2:  # Summary page
            self.next_btn.set_label("Install")
        elif self.current_page == len(self.pages) - 1:  # Install/Complete page
            self.next_btn.set_visible(False)
        else:
            self.next_btn.set_label("Next →")
            self.next_btn.set_visible(True)

    def on_back_clicked(self, button):
        """Handle back button click"""
        if self.current_page > 0:
            self.current_page -= 1
            self.content_stack.set_visible_child(self.pages[self.current_page])
            self.update_navigation_buttons()

    def on_next_clicked(self, button):
        """Handle next button click"""
        if self.current_page < len(self.pages) - 1:
            self.current_page += 1

            # Update summary page before showing
            if self.current_page == len(self.pages) - 3:  # Summary page
                self.update_summary()

            # Start installation
            if self.current_page == len(self.pages) - 2:  # Install page
                self.start_installation()

            self.content_stack.set_visible_child(self.pages[self.current_page])
            self.update_navigation_buttons()

    def update_summary(self):
        """Update installation summary"""
        summary = f"""<b>Installation Summary:</b>

Language: {self.install_data['language']}
Timezone: {self.install_data['timezone']}
Keyboard: {self.install_data['keyboard']}

Username: {self.username_entry.get_text() or 'user'}
Hostname: {self.hostname_entry.get_text() or 'zounux'}

Disk: {self.install_data['disk'] or '/dev/sda'}
Partition Scheme: Automatic

<b>The following will be installed:</b>
• ZounuxOS Base System
• GNOME Desktop Environment
• Essential Applications
• Hardware Drivers
"""
        self.summary_label.set_markup(summary)

    def start_installation(self):
        """Start the installation process"""
        self.back_btn.set_sensitive(False)

        # Run installation in separate thread
        thread = threading.Thread(target=self.run_installation)
        thread.daemon = True
        thread.start()

    def run_installation(self):
        """Run installation process (mock)"""
        steps = [
            ("Partitioning disk...", 0.1),
            ("Formatting partitions...", 0.2),
            ("Installing base system...", 0.4),
            ("Installing desktop environment...", 0.6),
            ("Installing applications...", 0.75),
            ("Configuring system...", 0.85),
            ("Installing bootloader...", 0.95),
            ("Finalizing installation...", 1.0)
        ]

        for step, progress in steps:
            GLib.idle_add(self.update_progress, step, progress)
            import time
            time.sleep(2)  # Simulate work

        # Move to complete page
        GLib.idle_add(self.installation_complete)

    def update_progress(self, status, progress):
        """Update installation progress"""
        self.status_label.set_text(status)
        self.progress_bar.set_fraction(progress)

        # Add to log
        buffer = self.log_view.get_buffer()
        buffer.insert(buffer.get_end_iter(), f"{status}\n")

        return False

    def installation_complete(self):
        """Handle installation completion"""
        self.current_page = len(self.pages) - 1
        self.content_stack.set_visible_child(self.pages[self.current_page])
        return False

    def on_restart_clicked(self, button):
        """Handle restart button click"""
        # In production, this would run: subprocess.run(['reboot'])
        Gtk.main_quit()

def main():
    """Main entry point"""
    # Check if running as root
    if os.geteuid() != 0:
        print("Installer must be run as root!")
        sys.exit(1)

    installer = ZounuxInstaller()
    installer.connect("destroy", Gtk.main_quit)
    installer.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
