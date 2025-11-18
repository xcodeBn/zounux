#!/usr/bin/env python3
"""
ZounuxOS Disk Manager
Manage disks, partitions, and storage devices
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib, Gdk
import subprocess
import psutil

class ZounuxDiskManager(Gtk.Window):
    def __init__(self):
        super().__init__(title="ZounuxOS Disk Manager")
        self.set_default_size(1000, 650)
        self.set_position(Gtk.WindowPosition.CENTER)

        self.apply_styling()
        self.create_ui()
        self.update_disk_info()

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
        .disk-card {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 8px;
            padding: 15px;
            margin: 8px;
        }
        .usage-bar {
            background: #45475a;
            border-radius: 4px;
        }
        .usage-bar progress {
            background: linear-gradient(to right, #a6e3a1, #f9e2af, #f38ba8);
            border-radius: 4px;
        }
        button {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 8px 16px;
            color: #cdd6f4;
        }
        .danger-button {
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
        title.set_markup('<span size="large" weight="bold">💾 Disk Manager</span>')
        header.pack_start(title, False, False, 0)
        header.pack_start(Gtk.Label(), True, True, 0)

        refresh_btn = Gtk.Button(label="🔄 Refresh")
        refresh_btn.connect("clicked", lambda b: self.update_disk_info())
        header.pack_start(refresh_btn, False, False, 0)

        main_box.pack_start(header, False, False, 0)

        # Content
        paned = Gtk.Paned(orientation=Gtk.Orientation.HORIZONTAL)
        main_box.pack_start(paned, True, True, 0)

        # Disk list
        scrolled_list = Gtk.ScrolledWindow()
        scrolled_list.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        scrolled_list.set_size_request(250, -1)

        self.disk_list = Gtk.ListBox()
        self.disk_list.connect("row-selected", self.on_disk_selected)
        scrolled_list.add(self.disk_list)

        paned.add1(scrolled_list)

        # Disk details
        scrolled_details = Gtk.ScrolledWindow()
        scrolled_details.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.details_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.details_box.set_margin_start(20)
        self.details_box.set_margin_end(20)
        self.details_box.set_margin_top(20)
        scrolled_details.add(self.details_box)

        paned.add2(scrolled_details)
        paned.set_position(250)

    def update_disk_info(self):
        """Update disk information"""
        self.disk_list.foreach(lambda w: self.disk_list.remove(w))

        # Get partitions
        partitions = psutil.disk_partitions()

        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                row = self.create_disk_row(partition, usage)
                self.disk_list.add(row)
            except:
                continue

        self.disk_list.show_all()

    def create_disk_row(self, partition, usage):
        """Create disk row"""
        row = Gtk.ListBoxRow()
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(8)
        box.set_margin_bottom(8)

        name_label = Gtk.Label()
        name_label.set_markup(f'<b>{partition.mountpoint}</b>')
        name_label.set_halign(Gtk.Align.START)
        box.pack_start(name_label, False, False, 0)

        device_label = Gtk.Label(label=partition.device)
        device_label.set_halign(Gtk.Align.START)
        device_label.set_opacity(0.7)
        box.pack_start(device_label, False, False, 0)

        size_label = Gtk.Label(label=self.format_size(usage.total))
        size_label.set_halign(Gtk.Align.START)
        size_label.set_opacity(0.7)
        box.pack_start(size_label, False, False, 0)

        row.partition = partition
        row.usage = usage
        row.add(box)
        return row

    def on_disk_selected(self, listbox, row):
        """Handle disk selection"""
        if not row:
            return

        self.details_box.foreach(lambda w: self.details_box.remove(w))

        partition = row.partition
        usage = row.usage

        # Title
        title = Gtk.Label()
        title.set_markup(f'<span size="x-large" weight="bold">{partition.mountpoint}</span>')
        title.set_halign(Gtk.Align.START)
        self.details_box.pack_start(title, False, False, 0)

        # Usage
        usage_frame = Gtk.Frame(label="Usage")
        usage_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        usage_box.set_margin_start(10)
        usage_box.set_margin_end(10)
        usage_box.set_margin_top(10)
        usage_box.set_margin_bottom(10)

        progress = Gtk.ProgressBar()
        progress.get_style_context().add_class('usage-bar')
        progress.set_fraction(usage.percent / 100.0)
        progress.set_show_text(True)
        progress.set_text(f"{usage.percent}%")
        usage_box.pack_start(progress, False, False, 0)

        info_grid = Gtk.Grid()
        info_grid.set_row_spacing(5)
        info_grid.set_column_spacing(20)

        info = [
            ("Total:", self.format_size(usage.total)),
            ("Used:", self.format_size(usage.used)),
            ("Free:", self.format_size(usage.free)),
            ("Device:", partition.device),
            ("Filesystem:", partition.fstype),
            ("Mount Options:", partition.opts),
        ]

        for i, (label, value) in enumerate(info):
            l = Gtk.Label()
            l.set_markup(f'<b>{label}</b>')
            l.set_halign(Gtk.Align.START)
            info_grid.attach(l, 0, i, 1, 1)

            v = Gtk.Label(label=value)
            v.set_halign(Gtk.Align.START)
            v.set_line_wrap(True)
            info_grid.attach(v, 1, i, 1, 1)

        usage_box.pack_start(info_grid, False, False, 0)
        usage_frame.add(usage_box)
        self.details_box.pack_start(usage_frame, False, False, 0)

        # Actions
        actions_frame = Gtk.Frame(label="Actions")
        actions_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        actions_box.set_margin_start(10)
        actions_box.set_margin_end(10)
        actions_box.set_margin_top(10)
        actions_box.set_margin_bottom(10)

        buttons = [
            ("🔍 Analyze Disk Usage", self.on_analyze),
            ("🗑️ Clean Disk", self.on_clean_disk),
            ("⚙️ Properties", self.on_properties),
        ]

        for label, callback in buttons:
            btn = Gtk.Button(label=label)
            btn.connect("clicked", callback, partition)
            actions_box.pack_start(btn, False, False, 0)

        # Unmount button (only for non-root)
        if partition.mountpoint != '/':
            unmount_btn = Gtk.Button(label="⏏️ Unmount")
            unmount_btn.get_style_context().add_class('danger-button')
            unmount_btn.connect("clicked", self.on_unmount, partition)
            actions_box.pack_start(unmount_btn, False, False, 0)

        actions_frame.add(actions_box)
        self.details_box.pack_start(actions_frame, False, False, 0)

        self.details_box.show_all()

    def format_size(self, size):
        """Format size"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.1f} {unit}"
            size /= 1024.0
        return f"{size:.1f} PB"

    def on_analyze(self, button, partition):
        """Analyze disk usage"""
        self.show_message(f"Analyzing {partition.mountpoint}...")

    def on_clean_disk(self, button, partition):
        """Clean disk"""
        self.show_message(f"Cleaning {partition.mountpoint}...")

    def on_properties(self, button, partition):
        """Show properties"""
        self.show_message(f"Properties for {partition.mountpoint}")

    def on_unmount(self, button, partition):
        """Unmount partition"""
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=0,
            type=Gtk.MessageType.WARNING,
            buttons=Gtk.ButtonsType.YES_NO,
            text=f"Unmount {partition.mountpoint}?"
        )
        dialog.format_secondary_text("Make sure no files are in use!")

        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.YES:
            self.show_message(f"Unmounting {partition.mountpoint}...")

    def show_message(self, message):
        """Show message"""
        dialog = Gtk.MessageDialog(
            parent=self, flags=0,
            type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=message
        )
        dialog.run()
        dialog.destroy()

def main():
    app = ZounuxDiskManager()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
