#!/usr/bin/env python3
"""
ZounuxOS Network Manager
Advanced network configuration and monitoring tool
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib, Gdk
import subprocess
import re
import os

class ZounuxNetworkManager(Gtk.Window):
    def __init__(self):
        super().__init__(title="ZounuxOS Network Manager")
        self.set_default_size(900, 650)
        self.set_position(Gtk.WindowPosition.CENTER)

        # State
        self.interfaces = {}
        self.wifi_networks = []

        # Apply styling
        self.apply_styling()

        # Create UI
        self.create_ui()

        # Start monitoring
        self.update_network_info()
        GLib.timeout_add(3000, self.update_network_info)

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

        .connection-box {
            background: #313244;
            border-radius: 10px;
            padding: 15px;
            margin: 5px;
        }

        .network-card {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 8px;
            padding: 12px;
            margin: 5px;
        }

        .network-card:hover {
            background: #45475a;
            border-color: #667eea;
        }

        .connected {
            border-left: 4px solid #a6e3a1;
        }

        .signal-strong {
            color: #a6e3a1;
        }

        .signal-medium {
            color: #f9e2af;
        }

        .signal-weak {
            color: #f38ba8;
        }

        .status-connected {
            background: #a6e3a1;
            color: #1e1e2e;
            border-radius: 12px;
            padding: 4px 12px;
            font-weight: bold;
        }

        .status-disconnected {
            background: #f38ba8;
            color: #1e1e2e;
            border-radius: 12px;
            padding: 4px 12px;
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

        .primary-button {
            background: #667eea;
            border: none;
            color: white;
        }

        .primary-button:hover {
            background: #7c8ef5;
        }

        entry {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 8px;
            color: #cdd6f4;
        }

        label {
            color: #cdd6f4;
        }

        treeview {
            background: #1e1e2e;
            color: #cdd6f4;
        }

        treeview:selected {
            background: #667eea;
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

        # Notebook
        notebook = Gtk.Notebook()
        main_box.pack_start(notebook, True, True, 0)

        # WiFi tab
        wifi_page = self.create_wifi_page()
        notebook.append_page(wifi_page, Gtk.Label(label="WiFi"))

        # Ethernet tab
        ethernet_page = self.create_ethernet_page()
        notebook.append_page(ethernet_page, Gtk.Label(label="Ethernet"))

        # VPN tab
        vpn_page = self.create_vpn_page()
        notebook.append_page(vpn_page, Gtk.Label(label="VPN"))

        # Settings tab
        settings_page = self.create_settings_page()
        notebook.append_page(settings_page, Gtk.Label(label="Settings"))

        # Statistics tab
        stats_page = self.create_stats_page()
        notebook.append_page(stats_page, Gtk.Label(label="Statistics"))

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
        title.set_markup('<span size="large" weight="bold">Network Manager</span>')
        header_box.pack_start(title, False, False, 0)

        # Spacer
        header_box.pack_start(Gtk.Label(), True, True, 0)

        # Connection status
        self.status_label = Gtk.Label(label="Checking...")
        header_box.pack_start(self.status_label, False, False, 0)

        return header_box

    def create_wifi_page(self):
        """Create WiFi management page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)

        # Toolbar
        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)

        self.wifi_switch = Gtk.Switch()
        self.wifi_switch.set_active(True)
        self.wifi_switch.connect("notify::active", self.on_wifi_toggled)
        toolbar.pack_start(Gtk.Label(label="WiFi:"), False, False, 0)
        toolbar.pack_start(self.wifi_switch, False, False, 0)

        # Spacer
        toolbar.pack_start(Gtk.Label(), True, True, 0)

        scan_btn = Gtk.Button(label="🔄 Scan")
        scan_btn.connect("clicked", self.on_scan_wifi)
        toolbar.pack_start(scan_btn, False, False, 0)

        box.pack_start(toolbar, False, False, 0)

        # Current connection
        current_frame = Gtk.Frame(label="Current Connection")
        self.current_wifi_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        self.current_wifi_box.set_margin_start(10)
        self.current_wifi_box.set_margin_end(10)
        self.current_wifi_box.set_margin_top(10)
        self.current_wifi_box.set_margin_bottom(10)

        self.current_wifi_label = Gtk.Label(label="Not connected")
        self.current_wifi_box.pack_start(self.current_wifi_label, False, False, 0)

        current_frame.add(self.current_wifi_box)
        box.pack_start(current_frame, False, False, 0)

        # Available networks
        networks_frame = Gtk.Frame(label="Available Networks")
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)

        self.wifi_list_box = Gtk.ListBox()
        self.wifi_list_box.set_selection_mode(Gtk.SelectionMode.NONE)
        scrolled.add(self.wifi_list_box)

        networks_frame.add(scrolled)
        box.pack_start(networks_frame, True, True, 0)

        return box

    def create_ethernet_page(self):
        """Create Ethernet management page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)

        # Ethernet interfaces
        self.ethernet_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.pack_start(self.ethernet_box, True, True, 0)

        return box

    def create_vpn_page(self):
        """Create VPN configuration page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)

        label = Gtk.Label()
        label.set_markup('<span size="large">VPN Configuration</span>')
        box.pack_start(label, False, False, 0)

        # VPN list
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)

        self.vpn_store = Gtk.ListStore(str, str, str)  # Name, Type, Status
        self.vpn_view = Gtk.TreeView(model=self.vpn_store)

        columns = [("Name", 0), ("Type", 1), ("Status", 2)]
        for title, col_id in columns:
            renderer = Gtk.CellRendererText()
            column = Gtk.TreeViewColumn(title, renderer, text=col_id)
            column.set_resizable(True)
            self.vpn_view.append_column(column)

        scrolled.add(self.vpn_view)
        box.pack_start(scrolled, True, True, 0)

        # Buttons
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)

        add_btn = Gtk.Button(label="Add VPN")
        add_btn.connect("clicked", self.on_add_vpn)
        button_box.pack_start(add_btn, False, False, 0)

        remove_btn = Gtk.Button(label="Remove")
        remove_btn.connect("clicked", self.on_remove_vpn)
        button_box.pack_start(remove_btn, False, False, 0)

        connect_btn = Gtk.Button(label="Connect")
        connect_btn.get_style_context().add_class('primary-button')
        connect_btn.connect("clicked", self.on_connect_vpn)
        button_box.pack_end(connect_btn, False, False, 0)

        box.pack_start(button_box, False, False, 0)

        return box

    def create_settings_page(self):
        """Create network settings page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)

        # Hostname
        hostname_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        hostname_box.pack_start(Gtk.Label(label="Hostname:"), False, False, 0)
        self.hostname_entry = Gtk.Entry()
        self.hostname_entry.set_text(self.get_hostname())
        hostname_box.pack_start(self.hostname_entry, True, True, 0)
        set_hostname_btn = Gtk.Button(label="Set")
        set_hostname_btn.connect("clicked", self.on_set_hostname)
        hostname_box.pack_start(set_hostname_btn, False, False, 0)
        box.pack_start(hostname_box, False, False, 0)

        # DNS settings
        dns_frame = Gtk.Frame(label="DNS Servers")
        dns_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        dns_box.set_margin_start(10)
        dns_box.set_margin_end(10)
        dns_box.set_margin_top(10)
        dns_box.set_margin_bottom(10)

        self.dns_entries = []
        for i in range(3):
            hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            hbox.pack_start(Gtk.Label(label=f"DNS {i+1}:"), False, False, 0)
            entry = Gtk.Entry()
            entry.set_placeholder_text("8.8.8.8")
            self.dns_entries.append(entry)
            hbox.pack_start(entry, True, True, 0)
            dns_box.pack_start(hbox, False, False, 0)

        apply_dns_btn = Gtk.Button(label="Apply DNS Settings")
        apply_dns_btn.get_style_context().add_class('primary-button')
        apply_dns_btn.connect("clicked", self.on_apply_dns)
        dns_box.pack_start(apply_dns_btn, False, False, 0)

        dns_frame.add(dns_box)
        box.pack_start(dns_frame, False, False, 0)

        # Proxy settings
        proxy_frame = Gtk.Frame(label="Proxy Configuration")
        proxy_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        proxy_box.set_margin_start(10)
        proxy_box.set_margin_end(10)
        proxy_box.set_margin_top(10)
        proxy_box.set_margin_bottom(10)

        self.proxy_enabled = Gtk.CheckButton(label="Enable Proxy")
        proxy_box.pack_start(self.proxy_enabled, False, False, 0)

        # HTTP Proxy
        http_proxy_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        http_proxy_box.pack_start(Gtk.Label(label="HTTP Proxy:"), False, False, 0)
        self.http_proxy_entry = Gtk.Entry()
        self.http_proxy_entry.set_placeholder_text("http://proxy.example.com:8080")
        http_proxy_box.pack_start(self.http_proxy_entry, True, True, 0)
        proxy_box.pack_start(http_proxy_box, False, False, 0)

        # HTTPS Proxy
        https_proxy_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        https_proxy_box.pack_start(Gtk.Label(label="HTTPS Proxy:"), False, False, 0)
        self.https_proxy_entry = Gtk.Entry()
        self.https_proxy_entry.set_placeholder_text("http://proxy.example.com:8080")
        https_proxy_box.pack_start(self.https_proxy_entry, True, True, 0)
        proxy_box.pack_start(https_proxy_box, False, False, 0)

        apply_proxy_btn = Gtk.Button(label="Apply Proxy Settings")
        apply_proxy_btn.get_style_context().add_class('primary-button')
        apply_proxy_btn.connect("clicked", self.on_apply_proxy)
        proxy_box.pack_start(apply_proxy_btn, False, False, 0)

        proxy_frame.add(proxy_box)
        box.pack_start(proxy_frame, False, False, 0)

        return box

    def create_stats_page(self):
        """Create network statistics page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)

        # Statistics grid
        grid = Gtk.Grid()
        grid.set_row_spacing(15)
        grid.set_column_spacing(20)
        grid.set_column_homogeneous(True)

        self.stat_labels = {}
        stats = [
            ("Bytes Sent", "bytes_sent"),
            ("Bytes Received", "bytes_recv"),
            ("Packets Sent", "packets_sent"),
            ("Packets Received", "packets_recv"),
            ("Errors In", "errin"),
            ("Errors Out", "errout"),
            ("Dropped In", "dropin"),
            ("Dropped Out", "dropout")
        ]

        row = 0
        col = 0
        for label, key in stats:
            stat_box = self.create_stat_card(label, "0")
            self.stat_labels[key] = stat_box.get_children()[1]
            grid.attach(stat_box, col, row, 1, 1)
            col += 1
            if col >= 2:
                col = 0
                row += 1

        box.pack_start(grid, False, False, 0)

        # Interface specific stats
        interface_frame = Gtk.Frame(label="Interface Statistics")
        self.interface_stats_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.interface_stats_box.set_margin_start(10)
        self.interface_stats_box.set_margin_end(10)
        self.interface_stats_box.set_margin_top(10)
        self.interface_stats_box.set_margin_bottom(10)

        interface_frame.add(self.interface_stats_box)
        box.pack_start(interface_frame, True, True, 0)

        return box

    def create_stat_card(self, label, value):
        """Create statistics card"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        box.get_style_context().add_class('network-card')

        label_widget = Gtk.Label(label=label)
        label_widget.set_halign(Gtk.Align.START)
        box.pack_start(label_widget, False, False, 0)

        value_widget = Gtk.Label()
        value_widget.set_markup(f'<span size="large" weight="bold">{value}</span>')
        value_widget.set_halign(Gtk.Align.START)
        box.pack_start(value_widget, False, False, 0)

        return box

    def update_network_info(self):
        """Update all network information"""
        # Update connection status
        self.update_connection_status()

        # Update WiFi networks
        self.update_wifi_networks()

        # Update ethernet interfaces
        self.update_ethernet_interfaces()

        # Update statistics
        self.update_statistics()

        return True

    def update_connection_status(self):
        """Update connection status"""
        try:
            # Check internet connectivity
            result = subprocess.run(['ping', '-c', '1', '-W', '1', '8.8.8.8'],
                                  capture_output=True, timeout=2)
            if result.returncode == 0:
                self.status_label.set_markup(
                    '<span class="status-connected">● Connected</span>'
                )
            else:
                self.status_label.set_markup(
                    '<span class="status-disconnected">● Disconnected</span>'
                )
        except:
            self.status_label.set_markup(
                '<span class="status-disconnected">● Unknown</span>'
            )

    def update_wifi_networks(self):
        """Update WiFi networks list"""
        # Clear current list
        for child in self.wifi_list_box.get_children():
            self.wifi_list_box.remove(child)

        # Scan for networks (mock data for now)
        networks = self.scan_wifi_networks()

        for network in networks:
            row = self.create_network_row(network)
            self.wifi_list_box.add(row)

        self.wifi_list_box.show_all()

    def scan_wifi_networks(self):
        """Scan for WiFi networks"""
        # This is a mock implementation
        # In production, use NetworkManager DBus API or nmcli
        return [
            {"ssid": "HomeNetwork", "signal": 85, "security": "WPA2", "connected": True},
            {"ssid": "OfficeWiFi", "signal": 72, "security": "WPA2", "connected": False},
            {"ssid": "CoffeeShop", "signal": 45, "security": "Open", "connected": False},
            {"ssid": "Neighbor5G", "signal": 30, "security": "WPA3", "connected": False},
        ]

    def create_network_row(self, network):
        """Create network list row"""
        row = Gtk.ListBoxRow()
        box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(8)
        box.set_margin_bottom(8)

        if network.get('connected'):
            box.get_style_context().add_class('connected')

        # Signal icon
        signal = network['signal']
        if signal > 70:
            signal_icon = "📶"
            signal_class = "signal-strong"
        elif signal > 40:
            signal_icon = "📶"
            signal_class = "signal-medium"
        else:
            signal_icon = "📶"
            signal_class = "signal-weak"

        signal_label = Gtk.Label(label=signal_icon)
        signal_label.get_style_context().add_class(signal_class)
        box.pack_start(signal_label, False, False, 0)

        # SSID
        ssid_label = Gtk.Label(label=network['ssid'])
        ssid_label.set_halign(Gtk.Align.START)
        if network.get('connected'):
            ssid_label.set_markup(f'<b>{network["ssid"]}</b>')
        box.pack_start(ssid_label, True, True, 0)

        # Security
        security_label = Gtk.Label(label=f"🔒 {network['security']}")
        box.pack_start(security_label, False, False, 0)

        # Signal strength
        signal_label = Gtk.Label(label=f"{signal}%")
        box.pack_start(signal_label, False, False, 0)

        # Connect button
        if not network.get('connected'):
            connect_btn = Gtk.Button(label="Connect")
            connect_btn.get_style_context().add_class('primary-button')
            connect_btn.connect("clicked", self.on_connect_wifi, network)
            box.pack_start(connect_btn, False, False, 0)
        else:
            disconnect_btn = Gtk.Button(label="Disconnect")
            disconnect_btn.connect("clicked", self.on_disconnect_wifi, network)
            box.pack_start(disconnect_btn, False, False, 0)

        row.add(box)
        return row

    def update_ethernet_interfaces(self):
        """Update ethernet interfaces"""
        # Clear current list
        for child in self.ethernet_box.get_children():
            self.ethernet_box.remove(child)

        # Get ethernet interfaces (mock data)
        interfaces = self.get_ethernet_interfaces()

        for iface in interfaces:
            card = self.create_interface_card(iface)
            self.ethernet_box.pack_start(card, False, False, 0)

        self.ethernet_box.show_all()

    def get_ethernet_interfaces(self):
        """Get ethernet interfaces"""
        # Mock data
        return [
            {
                "name": "eth0",
                "status": "Connected",
                "speed": "1000 Mbps",
                "ip": "192.168.1.100",
                "mac": "00:11:22:33:44:55"
            }
        ]

    def create_interface_card(self, iface):
        """Create interface card"""
        frame = Gtk.Frame(label=iface['name'])
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)

        info = [
            f"Status: {iface['status']}",
            f"Speed: {iface['speed']}",
            f"IP Address: {iface['ip']}",
            f"MAC Address: {iface['mac']}"
        ]

        for text in info:
            label = Gtk.Label(label=text)
            label.set_halign(Gtk.Align.START)
            box.pack_start(label, False, False, 0)

        # Configure button
        config_btn = Gtk.Button(label="Configure")
        config_btn.connect("clicked", self.on_configure_ethernet, iface)
        box.pack_start(config_btn, False, False, 0)

        frame.add(box)
        return frame

    def update_statistics(self):
        """Update network statistics"""
        try:
            result = subprocess.run(['cat', '/proc/net/dev'],
                                  capture_output=True, text=True)
            # Parse and update statistics (simplified)
            # In production, use psutil or parse /proc/net/dev properly

            # Mock data for demonstration
            stats = {
                "bytes_sent": "1.2 GB",
                "bytes_recv": "5.4 GB",
                "packets_sent": "1.5M",
                "packets_recv": "3.2M",
                "errin": "0",
                "errout": "0",
                "dropin": "0",
                "dropout": "0"
            }

            for key, value in stats.items():
                if key in self.stat_labels:
                    self.stat_labels[key].set_markup(
                        f'<span size="large" weight="bold">{value}</span>'
                    )
        except:
            pass

    def get_hostname(self):
        """Get system hostname"""
        try:
            with open('/etc/hostname', 'r') as f:
                return f.read().strip()
        except:
            return "unknown"

    # Event handlers
    def on_wifi_toggled(self, switch, state):
        """Handle WiFi toggle"""
        if switch.get_active():
            self.show_message("Enabling WiFi...")
        else:
            self.show_message("Disabling WiFi...")

    def on_scan_wifi(self, button):
        """Handle WiFi scan"""
        self.show_message("Scanning for networks...")
        self.update_wifi_networks()

    def on_connect_wifi(self, button, network):
        """Handle WiFi connection"""
        dialog = Gtk.Dialog(title=f"Connect to {network['ssid']}", parent=self)
        dialog.set_default_size(400, 200)

        box = dialog.get_content_area()
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)

        if network['security'] != "Open":
            box.pack_start(Gtk.Label(label="Password:"), False, False, 5)
            password_entry = Gtk.Entry()
            password_entry.set_visibility(False)
            password_entry.set_placeholder_text("Enter WiFi password")
            box.pack_start(password_entry, False, False, 5)

        dialog.add_button("Cancel", Gtk.ResponseType.CANCEL)
        dialog.add_button("Connect", Gtk.ResponseType.OK)

        dialog.show_all()
        response = dialog.run()
        dialog.destroy()

        if response == Gtk.ResponseType.OK:
            self.show_message(f"Connecting to {network['ssid']}...")

    def on_disconnect_wifi(self, button, network):
        """Handle WiFi disconnection"""
        self.show_message(f"Disconnecting from {network['ssid']}...")

    def on_configure_ethernet(self, button, iface):
        """Handle ethernet configuration"""
        self.show_message(f"Configuring {iface['name']}...")

    def on_add_vpn(self, button):
        """Handle VPN addition"""
        self.show_message("VPN configuration not yet implemented")

    def on_remove_vpn(self, button):
        """Handle VPN removal"""
        self.show_message("Select a VPN to remove")

    def on_connect_vpn(self, button):
        """Handle VPN connection"""
        self.show_message("Select a VPN to connect")

    def on_set_hostname(self, button):
        """Handle hostname change"""
        hostname = self.hostname_entry.get_text()
        self.show_message(f"Setting hostname to: {hostname}")

    def on_apply_dns(self, button):
        """Handle DNS settings"""
        self.show_message("Applying DNS settings...")

    def on_apply_proxy(self, button):
        """Handle proxy settings"""
        self.show_message("Applying proxy settings...")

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

def main():
    """Main entry point"""
    app = ZounuxNetworkManager()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
