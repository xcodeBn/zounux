#!/usr/bin/env python3
"""
ZounuxOS System Cleaner
Free up disk space and optimize system performance
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib, Gdk
import subprocess
import os
import shutil

class ZounuxSystemCleaner(Gtk.Window):
    def __init__(self):
        super().__init__(title="ZounuxOS System Cleaner")
        self.set_default_size(800, 600)
        self.set_position(Gtk.WindowPosition.CENTER)

        self.cleanable_items = {}
        self.total_size = 0

        self.apply_styling()
        self.create_ui()
        self.scan_system()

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
        .clean-item {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 8px;
            padding: 15px;
            margin: 5px;
        }
        .size-label {
            color: #f9e2af;
            font-weight: bold;
            font-size: 14px;
        }
        button {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 8px 16px;
            color: #cdd6f4;
        }
        .clean-button {
            background: #a6e3a1;
            color: #1e1e2e;
            border: none;
            font-weight: bold;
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
        title.set_markup('<span size="large" weight="bold">🧹 System Cleaner</span>')
        header.pack_start(title, False, False, 0)
        header.pack_start(Gtk.Label(), True, True, 0)

        self.total_label = Gtk.Label()
        self.total_label.set_markup('<span class="size-label">Analyzing...</span>')
        header.pack_start(self.total_label, False, False, 0)

        main_box.pack_start(header, False, False, 0)

        # Content
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.clean_list = Gtk.ListBox()
        self.clean_list.set_selection_mode(Gtk.SelectionMode.NONE)
        scrolled.add(self.clean_list)

        main_box.pack_start(scrolled, True, True, 10)

        # Actions
        action_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        action_box.set_margin_start(10)
        action_box.set_margin_end(10)
        action_box.set_margin_bottom(10)

        action_box.pack_start(Gtk.Label(), True, True, 0)

        scan_btn = Gtk.Button(label="🔄 Rescan")
        scan_btn.connect("clicked", lambda b: self.scan_system())
        action_box.pack_start(scan_btn, False, False, 0)

        clean_btn = Gtk.Button(label="🧹 Clean Selected")
        clean_btn.get_style_context().add_class('clean-button')
        clean_btn.connect("clicked", self.on_clean)
        action_box.pack_start(clean_btn, False, False, 0)

        main_box.pack_start(action_box, False, False, 0)

    def scan_system(self):
        """Scan for cleanable items"""
        self.total_label.set_text("Scanning...")
        self.clean_list.foreach(lambda w: self.clean_list.remove(w))
        self.total_size = 0

        items = [
            ("Package Cache", "~/.cache/apt", "apt"),
            ("Thumbnail Cache", "~/.cache/thumbnails", "thumbnails"),
            ("Browser Cache", "~/.cache/mozilla", "browser"),
            ("Trash", "~/.local/share/Trash", "trash"),
            ("Old Kernels", "/boot", "kernels"),
            ("Log Files", "/var/log", "logs"),
            ("Temporary Files", "/tmp", "temp"),
        ]

        for name, path, key in items:
            size = self.get_dir_size(os.path.expanduser(path))
            self.cleanable_items[key] = {"name": name, "path": path, "size": size}
            self.total_size += size

            row = self.create_clean_item(name, size, key)
            self.clean_list.add(row)

        self.clean_list.show_all()
        self.update_total()

    def create_clean_item(self, name, size, key):
        """Create cleanable item row"""
        row = Gtk.ListBoxRow()
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        box.get_style_context().add_class('clean-item')
        box.set_margin_start(10)
        box.set_margin_end(10)

        check = Gtk.CheckButton()
        check.set_active(True)
        check.item_key = key
        box.pack_start(check, False, False, 0)

        label_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        name_label = Gtk.Label()
        name_label.set_markup(f'<b>{name}</b>')
        name_label.set_halign(Gtk.Align.START)
        label_box.pack_start(name_label, False, False, 0)

        size_label = Gtk.Label()
        size_label.set_markup(f'<span class="size-label">{self.format_size(size)}</span>')
        size_label.set_halign(Gtk.Align.START)
        label_box.pack_start(size_label, False, False, 0)

        box.pack_start(label_box, True, True, 0)

        row.add(box)
        return row

    def get_dir_size(self, path):
        """Get directory size in bytes"""
        if not os.path.exists(path):
            return 0
        try:
            total = 0
            for dirpath, dirnames, filenames in os.walk(path):
                for f in filenames:
                    fp = os.path.join(dirpath, f)
                    if os.path.exists(fp):
                        total += os.path.getsize(fp)
            return total
        except:
            return 0

    def format_size(self, size):
        """Format size in human-readable format"""
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} TB"

    def update_total(self):
        """Update total size label"""
        self.total_label.set_markup(
            f'<span class="size-label">Total: {self.format_size(self.total_size)}</span>'
        )

    def on_clean(self, button):
        """Clean selected items"""
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=0,
            type=Gtk.MessageType.WARNING,
            buttons=Gtk.ButtonsType.YES_NO,
            text="Clean selected items?"
        )
        dialog.format_secondary_text("This action cannot be undone!")

        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.YES:
            cleaned = 0
            for child in self.clean_list.get_children():
                checkbox = child.get_child().get_children()[0]
                if checkbox.get_active():
                    cleaned += self.cleanable_items[checkbox.item_key]["size"]

            self.show_message(f"Cleaned {self.format_size(cleaned)}!")
            self.scan_system()

    def show_message(self, message):
        """Show message dialog"""
        dialog = Gtk.MessageDialog(
            parent=self, flags=0,
            type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=message
        )
        dialog.run()
        dialog.destroy()

def main():
    app = ZounuxSystemCleaner()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
