#!/usr/bin/env python3
"""
ZounuxOS Task Manager
Advanced system process and resource monitor
"""

import gi
gi.require_version('Gtk', '3.0')
from gi.repository import Gtk, GLib, Gdk, Pango
import psutil
import os
import signal
import time
from datetime import datetime

class ProcessInfo:
    """Store process information"""
    def __init__(self, proc):
        try:
            self.pid = proc.pid
            self.name = proc.name()
            self.username = proc.username()
            self.status = proc.status()

            # CPU and memory
            self.cpu_percent = proc.cpu_percent(interval=0.1)
            mem_info = proc.memory_info()
            self.memory = mem_info.rss / (1024 * 1024)  # MB
            self.memory_percent = proc.memory_percent()

            # Additional info
            try:
                self.cmdline = ' '.join(proc.cmdline())
            except:
                self.cmdline = ''

            try:
                self.nice = proc.nice()
            except:
                self.nice = 0

            try:
                self.num_threads = proc.num_threads()
            except:
                self.num_threads = 0

            self.valid = True
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            self.valid = False

class ZounuxTaskManager(Gtk.Window):
    def __init__(self):
        super().__init__(title="ZounuxOS Task Manager")
        self.set_default_size(1000, 700)
        self.set_position(Gtk.WindowPosition.CENTER)

        # State
        self.processes = []
        self.sort_column = 1  # CPU by default
        self.sort_order = Gtk.SortType.DESCENDING
        self.filter_text = ""
        self.update_interval = 2000  # ms

        # Apply styling
        self.apply_styling()

        # Create UI
        self.create_ui()

        # Start monitoring
        self.update_system_info()
        GLib.timeout_add(self.update_interval, self.update_system_info)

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
            padding: 10px;
        }

        .stat-box {
            background: #313244;
            border-radius: 8px;
            padding: 15px;
            margin: 5px;
        }

        .stat-label {
            font-size: 12px;
            color: #a6adc8;
        }

        .stat-value {
            font-size: 24px;
            font-weight: bold;
            color: #cdd6f4;
        }

        .progress-bar {
            background: #45475a;
            border-radius: 4px;
        }

        .progress-bar progress {
            background: linear-gradient(to right, #667eea, #a855f7);
            border-radius: 4px;
        }

        treeview {
            background: #1e1e2e;
            color: #cdd6f4;
        }

        treeview:selected {
            background: #667eea;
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

        .danger-button {
            background: #f38ba8;
            color: #1e1e2e;
        }

        .danger-button:hover {
            background: #f5c2e7;
        }

        entry {
            background: #313244;
            border: 1px solid #45475a;
            border-radius: 6px;
            padding: 8px;
            color: #cdd6f4;
        }
        """
        css_provider.load_from_data(css)
        Gtk.StyleContext.add_provider_for_screen(
            Gdk.Screen.get_default(),
            css_provider,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )

    def create_ui(self):
        """Create the main UI"""
        main_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=0)
        self.add(main_box)

        # Header
        header = self.create_header()
        main_box.pack_start(header, False, False, 0)

        # Notebook for tabs
        notebook = Gtk.Notebook()
        notebook.set_tab_pos(Gtk.PositionType.TOP)
        main_box.pack_start(notebook, True, True, 0)

        # Processes tab
        processes_page = self.create_processes_page()
        notebook.append_page(processes_page, Gtk.Label(label="Processes"))

        # Performance tab
        performance_page = self.create_performance_page()
        notebook.append_page(performance_page, Gtk.Label(label="Performance"))

        # System Info tab
        sysinfo_page = self.create_sysinfo_page()
        notebook.append_page(sysinfo_page, Gtk.Label(label="System Info"))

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
        title.set_markup('<span size="large" weight="bold">ZounuxOS Task Manager</span>')
        header_box.pack_start(title, False, False, 0)

        # Spacer
        header_box.pack_start(Gtk.Label(), True, True, 0)

        # Refresh interval
        interval_label = Gtk.Label(label="Update:")
        header_box.pack_start(interval_label, False, False, 0)

        interval_combo = Gtk.ComboBoxText()
        interval_combo.append_text("1s")
        interval_combo.append_text("2s")
        interval_combo.append_text("5s")
        interval_combo.append_text("10s")
        interval_combo.set_active(1)
        interval_combo.connect("changed", self.on_interval_changed)
        header_box.pack_start(interval_combo, False, False, 0)

        return header_box

    def create_processes_page(self):
        """Create processes list page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)

        # Toolbar
        toolbar = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)

        # Search
        search_entry = Gtk.SearchEntry()
        search_entry.set_placeholder_text("Search processes...")
        search_entry.connect("search-changed", self.on_search_changed)
        toolbar.pack_start(search_entry, True, True, 0)

        # Show all processes checkbox
        show_all = Gtk.CheckButton(label="Show all processes")
        show_all.set_active(True)
        toolbar.pack_start(show_all, False, False, 0)

        box.pack_start(toolbar, False, False, 0)

        # Process list
        scrolled = Gtk.ScrolledWindow()
        scrolled.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)

        # Create TreeView
        self.process_store = Gtk.ListStore(
            int,    # PID
            str,    # Name
            str,    # User
            float,  # CPU %
            float,  # Memory MB
            float,  # Memory %
            str,    # Status
            int,    # Threads
            str     # Command line (hidden)
        )

        self.process_view = Gtk.TreeView(model=self.process_store)
        self.process_view.set_enable_search(True)
        self.process_view.set_search_column(1)

        # Columns
        columns = [
            ("PID", 0, 60),
            ("Process Name", 1, 200),
            ("User", 2, 100),
            ("CPU %", 3, 80),
            ("Memory (MB)", 4, 100),
            ("Memory %", 5, 80),
            ("Status", 6, 80),
            ("Threads", 7, 80)
        ]

        for title, col_id, width in columns:
            if col_id in [3, 4, 5]:  # Numeric columns
                renderer = Gtk.CellRendererText()
                renderer.set_alignment(1.0, 0.5)
                column = Gtk.TreeViewColumn(title, renderer, text=col_id)
            else:
                renderer = Gtk.CellRendererText()
                column = Gtk.TreeViewColumn(title, renderer, text=col_id)

            column.set_resizable(True)
            column.set_sort_column_id(col_id)
            column.set_min_width(width)
            self.process_view.append_column(column)

        # Right-click menu
        self.process_view.connect("button-press-event", self.on_process_right_click)

        scrolled.add(self.process_view)
        box.pack_start(scrolled, True, True, 0)

        # Action buttons
        button_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)

        end_btn = Gtk.Button(label="End Process")
        end_btn.get_style_context().add_class('danger-button')
        end_btn.connect("clicked", self.on_end_process)
        button_box.pack_end(end_btn, False, False, 0)

        kill_btn = Gtk.Button(label="Force Kill")
        kill_btn.get_style_context().add_class('danger-button')
        kill_btn.connect("clicked", self.on_kill_process)
        button_box.pack_end(kill_btn, False, False, 0)

        details_btn = Gtk.Button(label="Details")
        details_btn.connect("clicked", self.on_show_details)
        button_box.pack_end(details_btn, False, False, 0)

        box.pack_start(button_box, False, False, 0)

        return box

    def create_performance_page(self):
        """Create performance monitoring page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(10)
        box.set_margin_end(10)
        box.set_margin_top(10)
        box.set_margin_bottom(10)

        # Stats grid
        grid = Gtk.Grid()
        grid.set_row_spacing(10)
        grid.set_column_spacing(10)
        grid.set_column_homogeneous(True)

        # CPU
        cpu_box = self.create_stat_box("CPU Usage", "0%")
        self.cpu_label = cpu_box.get_children()[1]
        self.cpu_progress = Gtk.ProgressBar()
        self.cpu_progress.get_style_context().add_class('progress-bar')
        cpu_box.pack_start(self.cpu_progress, False, False, 5)
        grid.attach(cpu_box, 0, 0, 1, 1)

        # Memory
        mem_box = self.create_stat_box("Memory Usage", "0%")
        self.mem_label = mem_box.get_children()[1]
        self.mem_progress = Gtk.ProgressBar()
        self.mem_progress.get_style_context().add_class('progress-bar')
        mem_box.pack_start(self.mem_progress, False, False, 5)
        grid.attach(mem_box, 1, 0, 1, 1)

        # Swap
        swap_box = self.create_stat_box("Swap Usage", "0%")
        self.swap_label = swap_box.get_children()[1]
        self.swap_progress = Gtk.ProgressBar()
        self.swap_progress.get_style_context().add_class('progress-bar')
        swap_box.pack_start(self.swap_progress, False, False, 5)
        grid.attach(swap_box, 0, 1, 1, 1)

        # Disk
        disk_box = self.create_stat_box("Disk Usage", "0%")
        self.disk_label = disk_box.get_children()[1]
        self.disk_progress = Gtk.ProgressBar()
        self.disk_progress.get_style_context().add_class('progress-bar')
        disk_box.pack_start(self.disk_progress, False, False, 5)
        grid.attach(disk_box, 1, 1, 1, 1)

        box.pack_start(grid, False, False, 0)

        # Detailed stats
        details_frame = Gtk.Frame(label="Detailed Statistics")
        details_box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        details_box.set_margin_start(10)
        details_box.set_margin_end(10)
        details_box.set_margin_top(10)
        details_box.set_margin_bottom(10)

        self.detail_labels = {}
        detail_stats = [
            "Processes:", "Threads:", "Load Average:",
            "Uptime:", "CPU Frequency:", "Network:"
        ]

        for stat in detail_stats:
            hbox = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=10)
            label = Gtk.Label(label=stat)
            label.set_halign(Gtk.Align.START)
            label.set_width_chars(20)
            value = Gtk.Label(label="--")
            value.set_halign(Gtk.Align.START)
            self.detail_labels[stat] = value
            hbox.pack_start(label, False, False, 0)
            hbox.pack_start(value, True, True, 0)
            details_box.pack_start(hbox, False, False, 0)

        details_frame.add(details_box)
        box.pack_start(details_frame, False, False, 0)

        # Process count by state
        state_frame = Gtk.Frame(label="Process States")
        state_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=20)
        state_box.set_margin_start(10)
        state_box.set_margin_end(10)
        state_box.set_margin_top(10)
        state_box.set_margin_bottom(10)

        self.state_labels = {}
        states = ["Running", "Sleeping", "Stopped", "Zombie"]
        for state in states:
            vbox = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
            name_label = Gtk.Label(label=state)
            count_label = Gtk.Label(label="0")
            count_label.set_markup('<span size="large" weight="bold">0</span>')
            vbox.pack_start(count_label, False, False, 0)
            vbox.pack_start(name_label, False, False, 0)
            self.state_labels[state] = count_label
            state_box.pack_start(vbox, True, True, 0)

        state_frame.add(state_box)
        box.pack_start(state_frame, False, False, 0)

        return box

    def create_stat_box(self, label, value):
        """Create a statistics display box"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=5)
        box.get_style_context().add_class('stat-box')

        label_widget = Gtk.Label(label=label)
        label_widget.get_style_context().add_class('stat-label')
        label_widget.set_halign(Gtk.Align.START)
        box.pack_start(label_widget, False, False, 0)

        value_widget = Gtk.Label(label=value)
        value_widget.get_style_context().add_class('stat-value')
        value_widget.set_halign(Gtk.Align.START)
        box.pack_start(value_widget, False, False, 0)

        return box

    def create_sysinfo_page(self):
        """Create system information page"""
        box = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        box.set_margin_start(20)
        box.set_margin_end(20)
        box.set_margin_top(20)
        box.set_margin_bottom(20)

        # System info
        info = {
            "Operating System": "ZounuxOS 1.0.0 Pioneer",
            "Kernel": os.uname().release,
            "Architecture": os.uname().machine,
            "Hostname": os.uname().nodename,
            "CPU": self.get_cpu_info(),
            "CPU Cores": f"{psutil.cpu_count(logical=False)} physical, {psutil.cpu_count()} logical",
            "Total Memory": f"{psutil.virtual_memory().total / (1024**3):.2f} GB",
            "Disk": self.get_disk_info(),
            "Boot Time": datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S"),
        }

        grid = Gtk.Grid()
        grid.set_row_spacing(10)
        grid.set_column_spacing(20)

        row = 0
        for key, value in info.items():
            label = Gtk.Label()
            label.set_markup(f'<b>{key}:</b>')
            label.set_halign(Gtk.Align.START)
            grid.attach(label, 0, row, 1, 1)

            value_label = Gtk.Label(label=value)
            value_label.set_halign(Gtk.Align.START)
            value_label.set_line_wrap(True)
            grid.attach(value_label, 1, row, 1, 1)

            row += 1

        box.pack_start(grid, False, False, 0)

        return box

    def get_cpu_info(self):
        """Get CPU information"""
        try:
            with open('/proc/cpuinfo', 'r') as f:
                for line in f:
                    if 'model name' in line:
                        return line.split(':')[1].strip()
        except:
            pass
        return "Unknown"

    def get_disk_info(self):
        """Get disk information"""
        try:
            disk = psutil.disk_usage('/')
            return f"{disk.total / (1024**3):.2f} GB total, {disk.free / (1024**3):.2f} GB free"
        except:
            return "Unknown"

    def update_system_info(self):
        """Update all system information"""
        # Update processes
        self.update_processes()

        # Update performance stats
        self.update_performance()

        return True

    def update_processes(self):
        """Update process list"""
        self.process_store.clear()

        for proc in psutil.process_iter(['pid', 'name', 'username']):
            try:
                info = ProcessInfo(proc)
                if info.valid:
                    if self.filter_text and self.filter_text.lower() not in info.name.lower():
                        continue

                    self.process_store.append([
                        info.pid,
                        info.name,
                        info.username,
                        round(info.cpu_percent, 1),
                        round(info.memory, 1),
                        round(info.memory_percent, 1),
                        info.status,
                        info.num_threads,
                        info.cmdline
                    ])
            except:
                continue

    def update_performance(self):
        """Update performance statistics"""
        # CPU
        cpu_percent = psutil.cpu_percent(interval=0.1)
        self.cpu_label.set_markup(f'<span size="large" weight="bold">{cpu_percent:.1f}%</span>')
        self.cpu_progress.set_fraction(cpu_percent / 100.0)

        # Memory
        mem = psutil.virtual_memory()
        mem_percent = mem.percent
        mem_used_gb = mem.used / (1024**3)
        mem_total_gb = mem.total / (1024**3)
        self.mem_label.set_markup(
            f'<span size="large" weight="bold">{mem_percent:.1f}%</span>\n'
            f'<span size="small">{mem_used_gb:.1f} / {mem_total_gb:.1f} GB</span>'
        )
        self.mem_progress.set_fraction(mem_percent / 100.0)

        # Swap
        swap = psutil.swap_memory()
        swap_percent = swap.percent
        self.swap_label.set_markup(f'<span size="large" weight="bold">{swap_percent:.1f}%</span>')
        self.swap_progress.set_fraction(swap_percent / 100.0)

        # Disk
        disk = psutil.disk_usage('/')
        disk_percent = disk.percent
        self.disk_label.set_markup(f'<span size="large" weight="bold">{disk_percent:.1f}%</span>')
        self.disk_progress.set_fraction(disk_percent / 100.0)

        # Detailed stats
        load_avg = os.getloadavg()
        uptime_seconds = time.time() - psutil.boot_time()
        uptime_str = self.format_uptime(uptime_seconds)

        try:
            cpu_freq = psutil.cpu_freq()
            freq_str = f"{cpu_freq.current:.0f} MHz"
        except:
            freq_str = "N/A"

        net_io = psutil.net_io_counters()
        net_str = f"↓ {net_io.bytes_recv / (1024**2):.0f} MB  ↑ {net_io.bytes_sent / (1024**2):.0f} MB"

        self.detail_labels["Processes:"].set_text(str(len(psutil.pids())))
        self.detail_labels["Threads:"].set_text(str(sum(p.num_threads() for p in psutil.process_iter(['num_threads']))))
        self.detail_labels["Load Average:"].set_text(f"{load_avg[0]:.2f}, {load_avg[1]:.2f}, {load_avg[2]:.2f}")
        self.detail_labels["Uptime:"].set_text(uptime_str)
        self.detail_labels["CPU Frequency:"].set_text(freq_str)
        self.detail_labels["Network:"].set_text(net_str)

        # Process states
        states = {"Running": 0, "Sleeping": 0, "Stopped": 0, "Zombie": 0}
        for proc in psutil.process_iter(['status']):
            try:
                status = proc.info['status']
                if status == 'running':
                    states["Running"] += 1
                elif status == 'sleeping':
                    states["Sleeping"] += 1
                elif status == 'stopped':
                    states["Stopped"] += 1
                elif status == 'zombie':
                    states["Zombie"] += 1
            except:
                continue

        for state, label in self.state_labels.items():
            label.set_markup(f'<span size="large" weight="bold">{states[state]}</span>')

    def format_uptime(self, seconds):
        """Format uptime in human-readable format"""
        days = int(seconds // 86400)
        hours = int((seconds % 86400) // 3600)
        minutes = int((seconds % 3600) // 60)

        if days > 0:
            return f"{days}d {hours}h {minutes}m"
        elif hours > 0:
            return f"{hours}h {minutes}m"
        else:
            return f"{minutes}m"

    def on_interval_changed(self, combo):
        """Handle update interval change"""
        intervals = {"1s": 1000, "2s": 2000, "5s": 5000, "10s": 10000}
        text = combo.get_active_text()
        self.update_interval = intervals.get(text, 2000)

    def on_search_changed(self, entry):
        """Handle search text change"""
        self.filter_text = entry.get_text()
        self.update_processes()

    def on_process_right_click(self, treeview, event):
        """Handle right-click on process"""
        if event.button == 3:  # Right click
            menu = Gtk.Menu()

            items = [
                ("End Process", self.on_end_process),
                ("Force Kill", self.on_kill_process),
                ("Process Details", self.on_show_details),
                None,  # Separator
                ("Set Priority", self.on_set_priority)
            ]

            for item in items:
                if item is None:
                    menu_item = Gtk.SeparatorMenuItem()
                else:
                    menu_item = Gtk.MenuItem(label=item[0])
                    menu_item.connect("activate", item[1])
                menu.append(menu_item)

            menu.show_all()
            menu.popup(None, None, None, None, event.button, event.time)

    def get_selected_pid(self):
        """Get selected process PID"""
        selection = self.process_view.get_selection()
        model, treeiter = selection.get_selected()
        if treeiter:
            return model[treeiter][0]
        return None

    def on_end_process(self, button):
        """End selected process"""
        pid = self.get_selected_pid()
        if pid:
            dialog = Gtk.MessageDialog(
                parent=self,
                flags=0,
                type=Gtk.MessageType.QUESTION,
                buttons=Gtk.ButtonsType.YES_NO,
                text=f"End process {pid}?"
            )
            dialog.format_secondary_text(
                "This will terminate the process gracefully."
            )

            response = dialog.run()
            dialog.destroy()

            if response == Gtk.ResponseType.YES:
                try:
                    os.kill(pid, signal.SIGTERM)
                    self.show_notification(f"Process {pid} terminated")
                except Exception as e:
                    self.show_error(f"Failed to end process: {e}")

    def on_kill_process(self, button):
        """Force kill selected process"""
        pid = self.get_selected_pid()
        if pid:
            dialog = Gtk.MessageDialog(
                parent=self,
                flags=0,
                type=Gtk.MessageType.WARNING,
                buttons=Gtk.ButtonsType.YES_NO,
                text=f"Force kill process {pid}?"
            )
            dialog.format_secondary_text(
                "This will forcefully terminate the process.\n"
                "Unsaved data may be lost!"
            )

            response = dialog.run()
            dialog.destroy()

            if response == Gtk.ResponseType.YES:
                try:
                    os.kill(pid, signal.SIGKILL)
                    self.show_notification(f"Process {pid} killed")
                except Exception as e:
                    self.show_error(f"Failed to kill process: {e}")

    def on_show_details(self, button):
        """Show detailed process information"""
        pid = self.get_selected_pid()
        if pid:
            try:
                proc = psutil.Process(pid)
                info = ProcessInfo(proc)

                dialog = Gtk.Dialog(title=f"Process Details - {info.name}", parent=self)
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
                    "PID": info.pid,
                    "Name": info.name,
                    "User": info.username,
                    "Status": info.status,
                    "CPU %": f"{info.cpu_percent:.1f}%",
                    "Memory": f"{info.memory:.1f} MB ({info.memory_percent:.1f}%)",
                    "Threads": info.num_threads,
                    "Nice": info.nice,
                    "Command": info.cmdline
                }

                row = 0
                for key, value in details.items():
                    label = Gtk.Label()
                    label.set_markup(f'<b>{key}:</b>')
                    label.set_halign(Gtk.Align.START)
                    grid.attach(label, 0, row, 1, 1)

                    value_label = Gtk.Label(label=str(value))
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

            except Exception as e:
                self.show_error(f"Failed to get process details: {e}")

    def on_set_priority(self, button):
        """Set process priority"""
        self.show_notification("Priority setting not yet implemented")

    def show_notification(self, message):
        """Show notification message"""
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=0,
            type=Gtk.MessageType.INFO,
            buttons=Gtk.ButtonsType.OK,
            text=message
        )
        dialog.run()
        dialog.destroy()

    def show_error(self, message):
        """Show error message"""
        dialog = Gtk.MessageDialog(
            parent=self,
            flags=0,
            type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            text=message
        )
        dialog.run()
        dialog.destroy()

def main():
    """Main entry point"""
    app = ZounuxTaskManager()
    app.connect("destroy", Gtk.main_quit)
    app.show_all()
    Gtk.main()

if __name__ == "__main__":
    main()
