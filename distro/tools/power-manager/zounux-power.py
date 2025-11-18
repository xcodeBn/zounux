#!/usr/bin/env python3
"""
ZounuxOS Power Manager
Advanced power management for laptops and desktops
Optimized for ThinkPads
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib, Gdk
import subprocess
import psutil
import os

class ZounuxPowerManager(Gtk.Window):
    def __init__(self):
        super().__init__(title="ZounuxOS Power Manager")
        self.set_default_size(850, 650)
        self.set_position(Gtk.WindowPosition.CENTER)

        self.is_thinkpad = self.detect_thinkpad()
        self.apply_styling()
        self.create_ui()
        self.load_power_info()
        GLib.timeout_add(2000, self.update_battery_info)

    def detect_thinkpad(self):
        """Detect if running on ThinkPad"""
        try:
            result = subprocess.check_output(['dmidecode', '-s', 'system-product-name'],
                                           stderr=subprocess.DEVNULL, text=True)
            return 'ThinkPad' in result
        except:
            return False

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
        .power-card {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 8px;
            padding: 15px;
            margin: 8px;
        }
        .battery-good { color: #a6e3a1; }
        .battery-warning { color: #f9e2af; }
        .battery-critical { color: #f38ba8; }
        button {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 8px 16px;
            color: #cdd6f4;
        }
        .profile-button {
            min-width: 150px;
            min-height: 80px;
        }
        .profile-active {
            background: #667eea;
            border-color: #667eea;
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

        title_text = "⚡ Power Manager"
        if self.is_thinkpad:
            title_text += " (ThinkPad Optimized)"

        title = Gtk.Label()
        title.set_markup(f'<span size="large" weight="bold">{title_text}</span>')
        header.pack_start(title, False, False, 0)
        header.pack_start(Gtk.Label(), True, True, 0)

        main_box.pack_start(header, False, False, 0)

        # Notebook
        notebook = Gtk.Notebook()
        main_box.pack_start(notebook, True, True, 0)

        # Power Profiles tab
        profiles_page = self.create_profiles_page()
        notebook.append_page(profiles_page, Gtk.Label(label="Power Profiles"))

        # Battery tab
        battery_page = self.create_battery_page()
        notebook.append_page(battery_page, Gtk.Label(label="Battery"))

        # Settings tab
        settings_page = self.create_settings_page()
        notebook.append_page(settings_page, Gtk.Label(label="Settings"))

        if self.is_thinkpad:
            # ThinkPad tab
            thinkpad_page = self.create_thinkpad_page()
            notebook.append_page(thinkpad_page, Gtk.Label(label="ThinkPad"))

    def create_profiles_page(self):
        """Create power profiles page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=20)
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)

        # Info
        info_label = Gtk.Label()
        info_label.set_markup(
            '<span size="large">Select a power profile to optimize your system</span>'
        )
        box.pack_start(info_label, False, False, 0)

        # Profiles
        profiles_grid = Gtk.Grid()
        profiles_grid.set_row_spacing(15)
        profiles_grid.set_column_spacing(15)
        profiles_grid.set_column_homogeneous(True)

        profiles = [
            ("Performance", "🚀", "Maximum performance\nHigher power consumption"),
            ("Balanced", "⚖️", "Balanced performance\nModerate power usage"),
            ("Power Saver", "🔋", "Extended battery life\nReduced performance"),
        ]

        self.profile_buttons = []
        for i, (name, icon, desc) in enumerate(profiles):
            btn = Gtk.Button()
            btn.get_style_context().add_class('profile-button')

            btn_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)

            icon_label = Gtk.Label()
            icon_label.set_markup(f'<span size="xx-large">{icon}</span>')
            btn_box.pack_start(icon_label, False, False, 0)

            name_label = Gtk.Label()
            name_label.set_markup(f'<span weight="bold">{name}</span>')
            btn_box.pack_start(name_label, False, False, 0)

            desc_label = Gtk.Label(label=desc)
            desc_label.set_line_wrap(True)
            desc_label.set_justify(Gtk.Justification.CENTER)
            desc_label.set_opacity(0.8)
            btn_box.pack_start(desc_label, False, False, 0)

            btn.add(btn_box)
            btn.profile_name = name
            btn.connect("clicked", self.on_profile_clicked)
            self.profile_buttons.append(btn)

            profiles_grid.attach(btn, i, 0, 1, 1)

        box.pack_start(profiles_grid, False, False, 0)

        # Current profile
        self.current_profile_label = Gtk.Label()
        self.current_profile_label.set_markup('<span size="large">Current: Balanced</span>')
        box.pack_start(self.current_profile_label, False, False, 0)

        return box

    def create_battery_page(self):
        """Create battery information page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=15)
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)

        # Battery status card
        battery_card = Gtk.Frame()
        battery_card.get_style_context().add_class('power-card')

        battery_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        battery_box.set_margin_start(15)
        battery_box.set_margin_end(15)
        battery_box.set_margin_top(15)
        battery_box.set_margin_bottom(15)

        self.battery_level_label = Gtk.Label()
        self.battery_level_label.set_markup('<span size="xx-large">--</span>')
        battery_box.pack_start(self.battery_level_label, False, False, 0)

        self.battery_status_label = Gtk.Label(label="Checking...")
        battery_box.pack_start(self.battery_status_label, False, False, 0)

        self.battery_progress = Gtk.ProgressBar()
        self.battery_progress.set_show_text(True)
        battery_box.pack_start(self.battery_progress, False, False, 0)

        self.battery_time_label = Gtk.Label(label="")
        battery_box.pack_start(self.battery_time_label, False, False, 0)

        battery_card.add(battery_box)
        box.pack_start(battery_card, False, False, 0)

        # Battery health
        health_frame = Gtk.Frame(label="Battery Health")
        health_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        health_box.set_margin_start(10)
        health_box.set_margin_end(10)
        health_box.set_margin_top(10)
        health_box.set_margin_bottom(10)

        self.health_grid = Gtk.Grid()
        self.health_grid.set_row_spacing(8)
        self.health_grid.set_column_spacing(20)

        health_box.pack_start(self.health_grid, False, False, 0)
        health_frame.add(health_box)
        box.pack_start(health_frame, False, False, 0)

        # Battery care tips
        tips_frame = Gtk.Frame(label="Battery Care Tips")
        tips_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        tips_box.set_margin_start(10)
        tips_box.set_margin_end(10)
        tips_box.set_margin_top(10)
        tips_box.set_margin_bottom(10)

        tips = [
            "• Keep battery level between 20% and 80% for longevity",
            "• Avoid extreme temperatures",
            "• Use power saving mode when on battery",
            "• Calibrate battery every few months",
        ]

        for tip in tips:
            label = Gtk.Label(label=tip)
            label.set_halign(Gtk.Align.START)
            tips_box.pack_start(label, False, False, 0)

        tips_frame.add(tips_box)
        box.pack_start(tips_frame, False, False, 0)

        return box

    def create_settings_page(self):
        """Create power settings page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)

        # Display settings
        display_frame = Gtk.Frame(label="Display")
        display_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        display_box.set_margin_start(10)
        display_box.set_margin_end(10)
        display_box.set_margin_top(10)
        display_box.set_margin_bottom(10)

        # Screen brightness
        brightness_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        brightness_box.pack_start(Gtk.Label(label="Screen Brightness:"), False, False, 0)
        brightness_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 10, 100, 5)
        brightness_scale.set_value(80)
        brightness_scale.connect("value-changed", self.on_brightness_changed)
        brightness_box.pack_start(brightness_scale, True, True, 0)
        display_box.pack_start(brightness_box, False, False, 0)

        # Screen timeout
        timeout_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        timeout_box.pack_start(Gtk.Label(label="Turn off screen after:"), False, False, 0)
        timeout_combo = Gtk.ComboBoxText()
        for time in ["1 minute", "5 minutes", "10 minutes", "15 minutes", "Never"]:
            timeout_combo.append_text(time)
        timeout_combo.set_active(2)
        timeout_box.pack_start(timeout_combo, False, False, 0)
        display_box.pack_start(timeout_box, False, False, 0)

        display_frame.add(display_box)
        box.pack_start(display_frame, False, False, 0)

        # Sleep settings
        sleep_frame = Gtk.Frame(label="Sleep")
        sleep_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        sleep_box.set_margin_start(10)
        sleep_box.set_margin_end(10)
        sleep_box.set_margin_top(10)
        sleep_box.set_margin_bottom(10)

        # Suspend timeout
        suspend_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        suspend_box.pack_start(Gtk.Label(label="Suspend after:"), False, False, 0)
        suspend_combo = Gtk.ComboBoxText()
        for time in ["15 minutes", "30 minutes", "1 hour", "2 hours", "Never"]:
            suspend_combo.append_text(time)
        suspend_combo.set_active(1)
        suspend_box.pack_start(suspend_combo, False, False, 0)
        sleep_box.pack_start(suspend_box, False, False, 0)

        # Hibernate
        hibernate_check = Gtk.CheckButton(label="Enable hibernate")
        sleep_box.pack_start(hibernate_check, False, False, 0)

        sleep_frame.add(sleep_box)
        box.pack_start(sleep_frame, False, False, 0)

        # Advanced
        advanced_frame = Gtk.Frame(label="Advanced")
        advanced_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        advanced_box.set_margin_start(10)
        advanced_box.set_margin_end(10)
        advanced_box.set_margin_top(10)
        advanced_box.set_margin_bottom(10)

        wifi_check = Gtk.CheckButton(label="Disable WiFi when on battery")
        advanced_box.pack_start(wifi_check, False, False, 0)

        bluetooth_check = Gtk.CheckButton(label="Disable Bluetooth when on battery")
        advanced_box.pack_start(bluetooth_check, False, False, 0)

        cpu_check = Gtk.CheckButton(label="Reduce CPU frequency when on battery")
        cpu_check.set_active(True)
        advanced_box.pack_start(cpu_check, False, False, 0)

        advanced_frame.add(advanced_box)
        box.pack_start(advanced_frame, False, False, 0)

        return box

    def create_thinkpad_page(self):
        """Create ThinkPad-specific settings"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom=20)

        info_label = Gtk.Label()
        info_label.set_markup(
            '<span size="large" weight="bold">ThinkPad-Specific Features</span>'
        )
        box.pack_start(info_label, False, False, 0)

        # Battery conservation mode
        conservation_frame = Gtk.Frame(label="Battery Conservation")
        conservation_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        conservation_box.set_margin_start(10)
        conservation_box.set_margin_end(10)
        conservation_box.set_margin_top(10)
        conservation_box.set_margin_bottom(10)

        conservation_check = Gtk.CheckButton(
            label="Enable battery conservation mode (stops charging at 60%)"
        )
        conservation_box.pack_start(conservation_check, False, False, 0)

        conservation_info = Gtk.Label()
        conservation_info.set_markup(
            '<i>Recommended when mostly using AC power\n'
            'Extends battery lifespan significantly</i>'
        )
        conservation_info.set_halign(Gtk.Align.START)
        conservation_box.pack_start(conservation_info, False, False, 0)

        conservation_frame.add(conservation_box)
        box.pack_start(conservation_frame, False, False, 0)

        # TrackPoint
        trackpoint_frame = Gtk.Frame(label="TrackPoint")
        trackpoint_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        trackpoint_box.set_margin_start(10)
        trackpoint_box.set_margin_end(10)
        trackpoint_box.set_margin_top(10)
        trackpoint_box.set_margin_bottom(10)

        sensitivity_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        sensitivity_box.pack_start(Gtk.Label(label="Sensitivity:"), False, False, 0)
        sensitivity_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 255, 1)
        sensitivity_scale.set_value(128)
        sensitivity_box.pack_start(sensitivity_scale, True, True, 0)
        trackpoint_box.pack_start(sensitivity_box, False, False, 0)

        speed_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        speed_box.pack_start(Gtk.Label(label="Speed:"), False, False, 0)
        speed_scale = Gtk.Scale.new_with_range(Gtk.Orientation.HORIZONTAL, 0, 255, 1)
        speed_scale.set_value(128)
        speed_box.pack_start(speed_scale, True, True, 0)
        trackpoint_box.pack_start(speed_box, False, False, 0)

        trackpoint_frame.add(trackpoint_box)
        box.pack_start(trackpoint_frame, False, False, 0)

        # Keyboard backlight
        keyboard_frame = Gtk.Frame(label="Keyboard Backlight")
        keyboard_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        keyboard_box.set_margin_start(10)
        keyboard_box.set_margin_end(10)
        keyboard_box.set_margin_top(10)
        keyboard_box.set_margin_bottom(10)

        backlight_check = Gtk.CheckButton(label="Enable keyboard backlight")
        backlight_check.set_active(True)
        keyboard_box.pack_start(backlight_check, False, False, 0)

        brightness_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
        brightness_box.pack_start(Gtk.Label(label="Brightness:"), False, False, 0)
        backlight_combo = Gtk.ComboBoxText()
        for level in ["Low", "Medium", "High"]:
            backlight_combo.append_text(level)
        backlight_combo.set_active(1)
        brightness_box.pack_start(backlight_combo, False, False, 0)
        keyboard_box.pack_start(brightness_box, False, False, 0)

        keyboard_frame.add(keyboard_box)
        box.pack_start(keyboard_frame, False, False, 0)

        return box

    def load_power_info(self):
        """Load power information"""
        self.update_battery_info()

    def update_battery_info(self):
        """Update battery information"""
        battery = psutil.sensors_battery()

        if battery:
            percent = battery.percent
            self.battery_level_label.set_markup(
                f'<span size="xx-large" class="battery-good">{percent}%</span>'
            )

            status = "Charging" if battery.power_plugged else "Discharging"
            self.battery_status_label.set_text(status)

            self.battery_progress.set_fraction(percent / 100.0)
            self.battery_progress.set_text(f"{percent}%")

            if battery.secsleft > 0:
                hours = battery.secsleft // 3600
                minutes = (battery.secsleft % 3600) // 60
                self.battery_time_label.set_text(f"Time remaining: {hours}h {minutes}m")
            else:
                self.battery_time_label.set_text("")

            # Update health grid
            for child in self.health_grid.get_children():
                self.health_grid.remove(child)

            health_info = [
                ("Status:", status),
                ("Health:", "Good"),
                ("Capacity:", f"{percent}%"),
                ("Cycles:", "Unknown"),
            ]

            for i, (label, value) in enumerate(health_info):
                l = Gtk.Label()
                l.set_markup(f'<b>{label}</b>')
                l.set_halign(Gtk.Align.START)
                self.health_grid.attach(l, 0, i, 1, 1)

                v = Gtk.Label(label=value)
                v.set_halign(Gtk.Align.START)
                self.health_grid.attach(v, 1, i, 1, 1)

            self.health_grid.show_all()
        else:
            self.battery_level_label.set_markup('<span size="large">AC Power</span>')
            self.battery_status_label.set_text("No battery detected")

        return True

    def on_profile_clicked(self, button):
        """Handle power profile selection"""
        for btn in self.profile_buttons:
            btn.get_style_context().remove_class('profile-active')

        button.get_style_context().add_class('profile-active')
        self.current_profile_label.set_markup(
            f'<span size="large">Current: {button.profile_name}</span>'
        )

        self.show_message(f"Switched to {button.profile_name} profile")

    def on_brightness_changed(self, scale):
        """Handle brightness change"""
        value = scale.get_value()
        # In production: actually change brightness
        # subprocess.run(['xbacklight', '-set', str(value)])

    def show_message(self, message):
        """Show message"""
        # Use a label instead of dialog for quick feedback
        print(f"Power Manager: {message}")

def main():
    app = ZounuxPowerManager()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
