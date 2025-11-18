#!/usr/bin/env python3
"""
ZounuxOS Hardware Information Tool
Comprehensive system hardware details
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib, Gdk
import subprocess
import psutil
import platform
import os

class ZounuxHardwareInfo(Gtk.Window):
    def __init__(self):
        super().__init__(title="ZounuxOS Hardware Information")
        self.set_default_size(900, 700)
        self.set_position(Gtk.WindowPosition.CENTER)

        self.apply_styling()
        self.create_ui()
        self.load_hardware_info()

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
        .info-card {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 8px;
            padding: 15px;
            margin: 8px;
        }
        .section-title {
            font-size: 16px;
            font-weight: bold;
            color: #cdd6f4;
            margin-bottom: 10px;
        }
        label { color: #cdd6f4; }
        button {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 8px 16px;
            color: #cdd6f4;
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
        title.set_markup('<span size="large" weight="bold">💻 Hardware Information</span>')
        header.pack_start(title, False, False, 0)
        header.pack_start(Gtk.Label(), True, True, 0)

        refresh_btn = Gtk.Button(label="🔄 Refresh")
        refresh_btn.connect("clicked", lambda b: self.load_hardware_info())
        header.pack_start(refresh_btn, False, False, 0)

        export_btn = Gtk.Button(label="📋 Export")
        export_btn.connect("clicked", self.on_export)
        header.pack_start(export_btn, False, False, 0)

        main_box.pack_start(header, False, False, 0)

        # Content
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.info_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.info_box.set_margin_start(20)
        self.info_box.set_margin_end(20)
        self.info_box.set_margin_top(10)
        self.info_box.set_margin_bottom(20)

        scrolled.add(self.info_box)
        main_box.pack_start(scrolled, True, True, 0)

    def load_hardware_info(self):
        """Load hardware information"""
        self.info_box.foreach(lambda w: self.info_box.remove(w))

        sections = [
            ("System", self.get_system_info()),
            ("CPU", self.get_cpu_info()),
            ("Memory", self.get_memory_info()),
            ("Storage", self.get_storage_info()),
            ("Graphics", self.get_graphics_info()),
            ("Network", self.get_network_info()),
            ("Audio", self.get_audio_info()),
            ("Battery", self.get_battery_info()),
        ]

        for title, info in sections:
            if info:
                card = self.create_info_card(title, info)
                self.info_box.pack_start(card, False, False, 0)

        self.info_box.show_all()

    def create_info_card(self, title, info_dict):
        """Create information card"""
        frame = Gtk.Frame()
        frame.get_style_context().add_class('info-card')

        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)

        title_label = Gtk.Label()
        title_label.set_markup(f'<span class="section-title">{title}</span>')
        title_label.set_halign(Gtk.Align.START)
        box.pack_start(title_label, False, False, 0)

        grid = Gtk.Grid()
        grid.set_row_spacing(8)
        grid.set_column_spacing(20)

        row = 0
        for key, value in info_dict.items():
            label = Gtk.Label()
            label.set_markup(f'<b>{key}:</b>')
            label.set_halign(Gtk.Align.START)
            grid.attach(label, 0, row, 1, 1)

            value_label = Gtk.Label(label=str(value))
            value_label.set_halign(Gtk.Align.START)
            value_label.set_line_wrap(True)
            value_label.set_max_width_chars(60)
            value_label.set_selectable(True)
            grid.attach(value_label, 1, row, 1, 1)

            row += 1

        box.pack_start(grid, False, False, 0)
        frame.add(box)
        return frame

    def get_system_info(self):
        """Get system information"""
        info = {}

        # Model
        try:
            with open('/sys/devices/virtual/dmi/id/product_name', 'r') as f:
                info['Model'] = f.read().strip()
        except:
            info['Model'] = 'Unknown'

        # Manufacturer
        try:
            with open('/sys/devices/virtual/dmi/id/sys_vendor', 'r') as f:
                info['Manufacturer'] = f.read().strip()
        except:
            info['Manufacturer'] = 'Unknown'

        # BIOS
        try:
            with open('/sys/devices/virtual/dmi/id/bios_version', 'r') as f:
                info['BIOS Version'] = f.read().strip()
        except:
            info['BIOS Version'] = 'Unknown'

        # Kernel
        info['Kernel'] = platform.release()

        # OS
        info['Operating System'] = 'ZounuxOS 1.0.0 Pioneer'

        # Architecture
        info['Architecture'] = platform.machine()

        # Hostname
        info['Hostname'] = platform.node()

        return info

    def get_cpu_info(self):
        """Get CPU information"""
        info = {}

        # Model
        try:
            with open('/proc/cpuinfo', 'r') as f:
                for line in f:
                    if 'model name' in line:
                        info['Processor'] = line.split(':')[1].strip()
                        break
        except:
            info['Processor'] = 'Unknown'

        # Cores
        info['Physical Cores'] = psutil.cpu_count(logical=False)
        info['Logical Cores'] = psutil.cpu_count(logical=True)

        # Frequency
        try:
            freq = psutil.cpu_freq()
            info['Current Frequency'] = f"{freq.current:.2f} MHz"
            info['Min Frequency'] = f"{freq.min:.2f} MHz"
            info['Max Frequency'] = f"{freq.max:.2f} MHz"
        except:
            pass

        # Cache
        try:
            lscpu = subprocess.check_output(['lscpu'], text=True)
            for line in lscpu.split('\n'):
                if 'L1d cache' in line:
                    info['L1 Cache'] = line.split(':')[1].strip()
                elif 'L2 cache' in line:
                    info['L2 Cache'] = line.split(':')[1].strip()
                elif 'L3 cache' in line:
                    info['L3 Cache'] = line.split(':')[1].strip()
        except:
            pass

        return info

    def get_memory_info(self):
        """Get memory information"""
        info = {}

        mem = psutil.virtual_memory()
        swap = psutil.swap_memory()

        info['Total RAM'] = f"{mem.total / (1024**3):.2f} GB"
        info['Available RAM'] = f"{mem.available / (1024**3):.2f} GB"
        info['Used RAM'] = f"{mem.used / (1024**3):.2f} GB ({mem.percent}%)"

        if swap.total > 0:
            info['Total Swap'] = f"{swap.total / (1024**3):.2f} GB"
            info['Used Swap'] = f"{swap.used / (1024**3):.2f} GB ({swap.percent}%)"

        return info

    def get_storage_info(self):
        """Get storage information"""
        info = {}

        partitions = psutil.disk_partitions()
        for i, partition in enumerate(partitions, 1):
            try:
                usage = psutil.disk_usage(partition.mountpoint)
                info[f"Device {i}"] = f"{partition.device} ({partition.fstype})"
                info[f"Mount {i}"] = partition.mountpoint
                info[f"Size {i}"] = f"{usage.total / (1024**3):.2f} GB"
                info[f"Used {i}"] = f"{usage.used / (1024**3):.2f} GB ({usage.percent}%)"
            except:
                continue

        return info

    def get_graphics_info(self):
        """Get graphics card information"""
        info = {}

        try:
            lspci = subprocess.check_output(['lspci'], text=True)
            gpu_lines = [line for line in lspci.split('\n') if 'VGA' in line or '3D' in line]

            for i, line in enumerate(gpu_lines, 1):
                parts = line.split(':')
                if len(parts) >= 3:
                    info[f'GPU {i}'] = parts[2].strip()
        except:
            info['GPU'] = 'Unable to detect'

        # Display server
        if os.environ.get('WAYLAND_DISPLAY'):
            info['Display Server'] = 'Wayland'
        elif os.environ.get('DISPLAY'):
            info['Display Server'] = 'X11'

        # Resolution
        try:
            xrandr = subprocess.check_output(['xrandr'], text=True)
            for line in xrandr.split('\n'):
                if '*' in line:
                    resolution = line.split()[0]
                    info['Resolution'] = resolution
                    break
        except:
            pass

        return info

    def get_network_info(self):
        """Get network information"""
        info = {}

        # Network interfaces
        addrs = psutil.net_if_addrs()
        stats = psutil.net_if_stats()

        for interface, addresses in addrs.items():
            if interface == 'lo':
                continue

            for addr in addresses:
                if addr.family == 2:  # AF_INET (IPv4)
                    info[f'{interface} IPv4'] = addr.address
                elif addr.family == 10:  # AF_INET6 (IPv6)
                    info[f'{interface} IPv6'] = addr.address[:20] + '...'
                elif addr.family == 17:  # AF_PACKET (MAC)
                    info[f'{interface} MAC'] = addr.address

            if interface in stats:
                stat = stats[interface]
                info[f'{interface} Speed'] = f"{stat.speed} Mbps" if stat.speed > 0 else "Unknown"
                info[f'{interface} Status'] = "Up" if stat.isup else "Down"

        return info

    def get_audio_info(self):
        """Get audio information"""
        info = {}

        try:
            aplay = subprocess.check_output(['aplay', '-l'], text=True, stderr=subprocess.DEVNULL)
            cards = []
            for line in aplay.split('\n'):
                if 'card' in line.lower():
                    parts = line.split(':')
                    if len(parts) >= 2:
                        cards.append(parts[1].strip())

            for i, card in enumerate(cards[:3], 1):  # Limit to 3 cards
                info[f'Audio Device {i}'] = card
        except:
            info['Audio'] = 'No audio devices detected'

        return info

    def get_battery_info(self):
        """Get battery information"""
        info = {}

        battery = psutil.sensors_battery()
        if battery:
            info['Status'] = "Charging" if battery.power_plugged else "Discharging"
            info['Level'] = f"{battery.percent}%"
            if battery.secsleft > 0:
                hours = battery.secsleft // 3600
                minutes = (battery.secsleft % 3600) // 60
                info['Time Remaining'] = f"{hours}h {minutes}m"
        else:
            return None  # No battery (desktop)

        return info

    def on_export(self, button):
        """Export hardware information"""
        dialog = Gtk.FileChooserDialog(
            title="Export Hardware Information",
            parent=self,
            action=Gtk.FileChooserAction.SAVE
        )
        dialog.add_buttons(
            Gtk.STOCK_CANCEL, Gtk.ResponseType.CANCEL,
            Gtk.STOCK_SAVE, Gtk.ResponseType.OK
        )
        dialog.set_current_name("hardware-info.txt")

        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            filename = dialog.get_filename()
            self.export_to_file(filename)
            self.show_message(f"Exported to {filename}")

        dialog.destroy()

    def export_to_file(self, filename):
        """Export information to file"""
        sections = [
            ("System", self.get_system_info()),
            ("CPU", self.get_cpu_info()),
            ("Memory", self.get_memory_info()),
            ("Storage", self.get_storage_info()),
            ("Graphics", self.get_graphics_info()),
            ("Network", self.get_network_info()),
            ("Audio", self.get_audio_info()),
            ("Battery", self.get_battery_info()),
        ]

        with open(filename, 'w') as f:
            f.write("ZounuxOS Hardware Information\n")
            f.write("=" * 50 + "\n\n")

            for title, info in sections:
                if info:
                    f.write(f"{title}\n")
                    f.write("-" * 30 + "\n")
                    for key, value in info.items():
                        f.write(f"{key}: {value}\n")
                    f.write("\n")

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
    app = ZounuxHardwareInfo()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
