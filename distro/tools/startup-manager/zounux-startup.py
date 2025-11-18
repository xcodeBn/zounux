#!/usr/bin/env python3
"""
ZounuxOS Startup Applications Manager
Control which applications start at login
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib, Gdk
import os
import configparser

class StartupApp:
    """Startup application entry"""
    def __init__(self, name, command, enabled=True, comment=""):
        self.name = name
        self.command = command
        self.enabled = enabled
        self.comment = comment

class ZounuxStartupManager(Gtk.Window):
    def __init__(self):
        super().__init__(title="ZounuxOS Startup Applications")
        self.set_default_size(800, 600)
        self.set_position(Gtk.WindowPosition.CENTER)

        self.startup_apps = []
        self.autostart_dir = os.path.expanduser("~/.config/autostart")

        if not os.path.exists(self.autostart_dir):
            os.makedirs(self.autostart_dir)

        self.apply_styling()
        self.create_ui()
        self.load_startup_apps()

    def apply_styling(self):
        """Apply custom CSS"""
        css_provider = Gtk.CssProvider()
        css = b"""
        window { background: #1e1e2e; }
        .header-bar {
            background: linear-gradient(to right, #667eea, #764ba2);
            color: white;
            padding: 15px;
        }
        .app-card {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 8px;
            padding: 15px;
            margin: 5px;
        }
        button {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 8px 16px;
            color: #cdd6f4;
        }
        .add-button {
            background: #a6e3a1;
            color: #1e1e2e;
        }
        .remove-button {
            background: #f38ba8;
            color: #1e1e2e;
        }
        """
        css_provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(), css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def create_ui(self):
        """Create main UI"""
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
        self.add(main_box)

        # Header
        header = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        header.get_style_context().add_class('header-bar')
        header.set_margin_start(10)
        header.set_margin_end(10)
        header.set_margin_top(10)
        header.set_margin_bottom(10)

        title = Gtk.Label()
        title.set_markup('<span size="large" weight="bold">🚀 Startup Applications</span>')
        header.pack_start(title, False, False, 0)
        header.pack_start(Gtk.Label(), True, True, 0)

        add_btn = Gtk.Button(label="+ Add")
        add_btn.get_style_context().add_class('add-button')
        add_btn.connect("clicked", self.on_add_app)
        header.pack_start(add_btn, False, False, 0)

        main_box.pack_start(header, False, False, 0)

        # Instructions
        info_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        info_box.set_margin_start(20)
        info_box.set_margin_end(20)
        info_box.set_margin_top(10)
        info_label = Gtk.Label()
        info_label.set_markup(
            '<i>These applications will start automatically when you log in.</i>'
        )
        info_label.set_halign(Gtk.Align.START)
        info_box.pack_start(info_label, False, False, 0)
        main_box.pack_start(info_box, False, False, 0)

        # App list
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.app_list = Gtk.ListBox()
        self.app_list.set_selection_mode(Gtk.SelectionMode.NONE)
        scrolled.add(self.app_list)

        main_box.pack_start(scrolled, True, True, 10)

    def load_startup_apps(self):
        """Load startup applications"""
        self.app_list.foreach(lambda w: self.app_list.remove(w))
        self.startup_apps.clear()

        # Mock data for demonstration
        mock_apps = [
            StartupApp("Network Manager", "nm-applet", True, "System tray network manager"),
            StartupApp("Bluetooth Manager", "blueman-applet", True, "Bluetooth system tray"),
            StartupApp("Cloud Sync", "nextcloud", False, "Sync files with cloud"),
            StartupApp("Clipboard Manager", "clipit", True, "Enhanced clipboard functionality"),
            StartupApp("Backup Service", "duplicati", False, "Automatic backup service"),
        ]

        for app in mock_apps:
            self.startup_apps.append(app)
            row = self.create_app_row(app)
            self.app_list.add(row)

        self.app_list.show_all()

    def create_app_row(self, app):
        """Create application row"""
        row = Gtk.ListBoxRow()
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        box.get_style_context().add_class('app-card')
        box.set_margin_start(10)
        box.set_margin_end(10)

        # Checkbox
        check = Gtk.CheckButton()
        check.set_active(app.enabled)
        check.connect("toggled", self.on_app_toggled, app)
        box.pack_start(check, False, False, 0)

        # App info
        info_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)

        name_label = Gtk.Label()
        name_label.set_markup(f'<b>{app.name}</b>')
        name_label.set_halign(Gtk.Align.START)
        info_box.pack_start(name_label, False, False, 0)

        if app.comment:
            comment_label = Gtk.Label(label=app.comment)
            comment_label.set_halign(Gtk.Align.START)
            comment_label.set_opacity(0.7)
            info_box.pack_start(comment_label, False, False, 0)

        command_label = Gtk.Label(label=f"Command: {app.command}")
        command_label.set_halign(Gtk.Align.START)
        command_label.set_opacity(0.6)
        info_box.pack_start(command_label, False, False, 0)

        box.pack_start(info_box, True, True, 0)

        # Actions
        edit_btn = Gtk.Button(label="✏️ Edit")
        edit_btn.connect("clicked", self.on_edit_app, app)
        box.pack_start(edit_btn, False, False, 0)

        remove_btn = Gtk.Button(label="🗑️ Remove")
        remove_btn.get_style_context().add_class('remove-button')
        remove_btn.connect("clicked", self.on_remove_app, app)
        box.pack_start(remove_btn, False, False, 0)

        row.add(box)
        return row

    def on_app_toggled(self, checkbox, app):
        """Handle app toggle"""
        app.enabled = checkbox.get_active()
        status = "enabled" if app.enabled else "disabled"
        print(f"{app.name} {status}")

    def on_add_app(self, button):
        """Add new startup application"""
        dialog = Gtk.Dialog(title="Add Startup Application", parent=self)
        dialog.set_default_size(500, 300)

        box = dialog.get_content_area()
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)

        grid = Gtk.Grid()
        grid.set_row_spacing(10)
        grid.set_column_spacing(10)

        # Name
        grid.attach(Gtk.Label(label="Name:"), 0, 0, 1, 1)
        name_entry = Gtk.Entry()
        name_entry.set_placeholder_text("My Application")
        grid.attach(name_entry, 1, 0, 1, 1)

        # Command
        grid.attach(Gtk.Label(label="Command:"), 0, 1, 1, 1)
        command_entry = Gtk.Entry()
        command_entry.set_placeholder_text("/usr/bin/myapp")
        grid.attach(command_entry, 1, 1, 1, 1)

        # Comment
        grid.attach(Gtk.Label(label="Comment:"), 0, 2, 1, 1)
        comment_entry = Gtk.Entry()
        comment_entry.set_placeholder_text("Application description")
        grid.attach(comment_entry, 1, 2, 1, 1)

        box.pack_start(grid, False, False, 0)

        dialog.add_button("Cancel", Gtk.ResponseType.CANCEL)
        dialog.add_button("Add", Gtk.ResponseType.OK)

        dialog.show_all()
        response = dialog.run()

        if response == Gtk.ResponseType.OK:
            name = name_entry.get_text()
            command = command_entry.get_text()
            comment = comment_entry.get_text()

            if name and command:
                app = StartupApp(name, command, True, comment)
                self.startup_apps.append(app)
                self.load_startup_apps()

        dialog.destroy()

    def on_edit_app(self, button, app):
        """Edit startup application"""
        dialog = Gtk.Dialog(title=f"Edit - {app.name}", parent=self)
        dialog.set_default_size(500, 300)

        box = dialog.get_content_area()
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)

        grid = Gtk.Grid()
        grid.set_row_spacing(10)
        grid.set_column_spacing(10)

        # Name
        grid.attach(Gtk.Label(label="Name:"), 0, 0, 1, 1)
        name_entry = Gtk.Entry()
        name_entry.set_text(app.name)
        grid.attach(name_entry, 1, 0, 1, 1)

        # Command
        grid.attach(Gtk.Label(label="Command:"), 0, 1, 1, 1)
        command_entry = Gtk.Entry()
        command_entry.set_text(app.command)
        grid.attach(command_entry, 1, 1, 1, 1)

        # Comment
        grid.attach(Gtk.Label(label="Comment:"), 0, 2, 1, 1)
        comment_entry = Gtk.Entry()
        comment_entry.set_text(app.comment)
        grid.attach(comment_entry, 1, 2, 1, 1)

        box.pack_start(grid, False, False, 0)

        dialog.add_button("Cancel", Gtk.ResponseType.CANCEL)
        dialog.add_button("Save", Gtk.ResponseType.OK)

        dialog.show_all()
        response = dialog.run()

        if response == Gtk.ResponseType.OK:
            app.name = name_entry.get_text()
            app.command = command_entry.get_text()
            app.comment = comment_entry.get_text()
            self.load_startup_apps()

        dialog.destroy()

    def on_remove_app(self, button, app):
        """Remove startup application"""
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=0,
            type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.YES_NO,
            text=f"Remove {app.name}?"
        )
        dialog.format_secondary_text(
            "This will prevent the application from starting at login."
        )

        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.YES:
            self.startup_apps.remove(app)
            self.load_startup_apps()

def main():
    app = ZounuxStartupManager()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
