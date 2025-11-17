import tkinter as tk
from tkinter import ttk, messagebox, font, filedialog
import time
import os
import json
import subprocess
import psutil
from datetime import datetime, timedelta
from pathlib import Path
import logging
try:
    from Xlib import display
    from ewmh import EWMH
    XLIB_AVAILABLE = True
except ImportError:
    XLIB_AVAILABLE = False
    print("Warning: Xlib and ewmh not available. Some features may not work.")

class ApplicationTracker:
    def __init__(self, master):
        self.master = master
        self.setup_logging()
        self.setup_window()
        self.setup_display()
        self.setup_styles()
        self.create_widgets()
        self.setup_tracking_variables()
        
    def setup_logging(self):
        """Setup logging system for tracking data"""
        # Create logs directory
        self.log_dir = Path.home() / "AppTracker_Logs"
        self.log_dir.mkdir(exist_ok=True)
        
        # Setup logging configuration
        log_file = self.log_dir / f"app_tracking_{datetime.now().strftime('%Y%m%d')}.log"
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
        self.logger = logging.getLogger(__name__)
        
        # JSON data file for structured data
        self.data_file = self.log_dir / "tracking_data.json"
        self.load_tracking_data()
        
    def load_tracking_data(self):
        """Load existing tracking data"""
        try:
            if self.data_file.exists():
                with open(self.data_file, 'r') as f:
                    self.tracking_data = json.load(f)
            else:
                self.tracking_data = {
                    "sessions": [],
                    "total_stats": {},
                    "created": datetime.now().isoformat()
                }
        except Exception as e:
            self.logger.error(f"Error loading tracking data: {e}")
            self.tracking_data = {
                "sessions": [],
                "total_stats": {},
                "created": datetime.now().isoformat()
            }
    
    def save_tracking_data(self):
        """Save tracking data to JSON file"""
        try:
            with open(self.data_file, 'w') as f:
                json.dump(self.tracking_data, f, indent=2)
            self.logger.info(f"Tracking data saved to {self.data_file}")
        except Exception as e:
            self.logger.error(f"Error saving tracking data: {e}")
        
    def setup_window(self):
        """Configure the main window"""
        self.master.title("Advanced Application Activity Tracker")
        self.master.geometry("600x550")
        self.master.resizable(True, False)
        
        # Center the window
        self.master.update_idletasks()
        x = (self.master.winfo_screenwidth() // 2) - (600 // 2)
        y = (self.master.winfo_screenheight() // 2) - (550 // 2)
        self.master.geometry(f"600x550+{x}+{y}")
        
        # Set background
        self.master.configure(bg='#f0f0f0')
        
    def setup_display(self):
        """Initialize display objects"""
        if XLIB_AVAILABLE:
            try:
                self.disp = display.Display()
                self.ewmh = EWMH()
            except Exception as e:
                self.logger.error(f"Could not initialize display: {e}")
                self.disp = None
                self.ewmh = None
        else:
            self.disp = None
            self.ewmh = None
    
    def get_running_applications(self):
        """Get list of currently running applications"""
        running_apps = set()
        
        try:
            # Method 1: Using psutil to get process names
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    process_name = proc.info['name']
                    if process_name:
                        running_apps.add(process_name.lower())
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
            
            # Method 2: Using window manager (if available)
            if self.disp and self.ewmh:
                try:
                    windows = self.ewmh.getClientList()
                    for window in windows:
                        try:
                            window_name = self.ewmh.getWmName(window)
                            if window_name:
                                name = window_name.decode('utf-8', errors='ignore')
                                running_apps.add(name.lower())
                        except:
                            continue
                except Exception as e:
                    self.logger.warning(f"Error getting window list: {e}")
            
        except Exception as e:
            self.logger.error(f"Error getting running applications: {e}")
        
        return running_apps
    
    def check_application_exists(self, app_name):
        """Check if application exists on the system"""
        if not app_name:
            return False, "Application name cannot be empty"
        
        app_name_lower = app_name.lower()
        running_apps = self.get_running_applications()
        
        # Check if app is currently running
        for running_app in running_apps:
            if app_name_lower in running_app or running_app in app_name_lower:
                return True, f"✅ Found running: {running_app}"
        
        # Check if executable exists in PATH
        try:
            result = subprocess.run(['which', app_name], 
                                  capture_output=True, text=True, timeout=5)
            if result.returncode == 0:
                return True, f"✅ Found executable: {result.stdout.strip()}"
        except (subprocess.TimeoutExpired, FileNotFoundError):
            pass
        
        # Check common application directories
        common_paths = [
            '/usr/bin',
            '/usr/local/bin',
            '/opt',
            '/snap/bin',
            f'{Path.home()}/.local/bin'
        ]
        
        for path in common_paths:
            app_path = Path(path) / app_name
            if app_path.exists():
                return True, f"✅ Found at: {app_path}"
        
        return False, f"❌ Application '{app_name}' not found on system"
    
    def setup_styles(self):
        """Configure ttk styles for professional appearance"""
        self.style = ttk.Style()
        self.style.theme_use('clam')
        
        # Configure custom styles
        self.style.configure('Title.TLabel', 
                           font=('Helvetica', 16, 'bold'),
                           background='#f0f0f0',
                           foreground='#2c3e50')
        
        self.style.configure('Subtitle.TLabel',
                           font=('Helvetica', 10),
                           background='#f0f0f0',
                           foreground='#7f8c8d')
        
        self.style.configure('Status.TLabel',
                           font=('Helvetica', 11, 'bold'),
                           background='#f0f0f0',
                           padding=10)
        
        self.style.configure('Action.TButton',
                           font=('Helvetica', 10, 'bold'),
                           padding=10)
        
        self.style.configure('Stop.TButton',
                           font=('Helvetica', 10, 'bold'),
                           padding=10)
        
        self.style.configure('Info.TButton',
                           font=('Helvetica', 9),
                           padding=5)
    
    def create_widgets(self):
        """Create and layout all GUI widgets"""
        # Main container
        main_frame = ttk.Frame(self.master, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Header section
        header_frame = ttk.Frame(main_frame)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = ttk.Label(header_frame, 
                               text="Advanced Application Activity Tracker",
                               style='Title.TLabel')
        title_label.pack()
        
        subtitle_label = ttk.Label(header_frame,
                                 text="Monitor time spent in specific applications with logging",
                                 style='Subtitle.TLabel')
        subtitle_label.pack(pady=(5, 0))
        
        # Input section
        input_frame = ttk.LabelFrame(main_frame, text="Application Settings", padding="15")
        input_frame.pack(fill=tk.X, pady=(0, 15))
        
        # Application name input with validation
        app_label = ttk.Label(input_frame, text="Application Name:")
        app_label.pack(anchor=tk.W, pady=(0, 5))
        
        entry_frame = ttk.Frame(input_frame)
        entry_frame.pack(fill=tk.X, pady=(0, 10))
        
        self.app_entry = ttk.Entry(entry_frame, font=('Helvetica', 11))
        self.app_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        self.app_entry.bind('<Return>', lambda e: self.validate_and_start())
        self.app_entry.bind('<KeyRelease>', self.on_entry_change)
        
        self.validate_btn = ttk.Button(entry_frame,
                                      text="🔍 Check",
                                      command=self.validate_application,
                                      style='Info.TButton',
                                      width=12)
        self.validate_btn.pack(side=tk.RIGHT)
        
        # Validation status
        self.validation_label = ttk.Label(input_frame,
                                         text="Enter application name to validate",
                                         style='Subtitle.TLabel')
        self.validation_label.pack(anchor=tk.W, pady=(0, 5))
        
        # Running apps button
        self.show_apps_btn = ttk.Button(input_frame,
                                       text="📋 Show Running Apps",
                                       command=self.show_running_apps,
                                       style='Info.TButton')
        self.show_apps_btn.pack(anchor=tk.W, pady=(5, 0))
        
        # Control buttons
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill=tk.X, pady=(0, 15))
        
        self.start_btn = ttk.Button(button_frame,
                                   text="🚀 Start Tracking",
                                   command=self.validate_and_start,
                                   style='Action.TButton',
                                   width=20)
        self.start_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        self.stop_btn = ttk.Button(button_frame,
                                  text="⏹️ Stop Tracking",
                                  command=self.stop_tracking,
                                  style='Stop.TButton',
                                  state=tk.DISABLED,
                                  width=20)
        self.stop_btn.pack(side=tk.LEFT, padx=(0, 10))
        
        # Data management buttons
        self.view_logs_btn = ttk.Button(button_frame,
                                       text="📊 View Data",
                                       command=self.show_tracking_stats,
                                       style='Info.TButton',
                                       width=15)
        self.view_logs_btn.pack(side=tk.RIGHT)
        
        # Status section
        status_frame = ttk.LabelFrame(main_frame, text="Tracking Status", padding="15")
        status_frame.pack(fill=tk.BOTH, expand=True)
        
        self.status_label = ttk.Label(status_frame,
                                     text="Status: Ready to track",
                                     style='Status.TLabel',
                                     foreground='#27ae60')
        self.status_label.pack(anchor=tk.W)
        
        self.app_status_label = ttk.Label(status_frame,
                                         text="Target Application: None",
                                         font=('Helvetica', 10))
        self.app_status_label.pack(anchor=tk.W, pady=(5, 0))
        
        self.time_label = ttk.Label(status_frame,
                                   text="Active Time: 00:00:00",
                                   font=('Helvetica', 10, 'bold'))
        self.time_label.pack(anchor=tk.W, pady=(5, 0))
        
        self.session_label = ttk.Label(status_frame,
                                      text="Session Time: 00:00:00",
                                      font=('Helvetica', 10))
        self.session_label.pack(anchor=tk.W, pady=(2, 0))
        
        # Progress bar
        self.progress_bar = ttk.Progressbar(status_frame,
                                          mode='indeterminate',
                                          length=500)
        self.progress_bar.pack(fill=tk.X, pady=(10, 5))
        
        # Log path info
        log_path_label = ttk.Label(status_frame,
                                  text=f"📁 Data saved to: {self.log_dir}",
                                  style='Subtitle.TLabel')
        log_path_label.pack(anchor=tk.W, pady=(5, 0))
    
    def on_entry_change(self, event):
        """Reset validation when entry changes"""
        self.validation_label.configure(text="Enter application name to validate",
                                       foreground='#7f8c8d')
    
    def validate_application(self):
        """Validate if the entered application exists"""
        app_name = self.app_entry.get().strip()
        
        if not app_name:
            self.validation_label.configure(text="❌ Please enter an application name",
                                           foreground='#e74c3c')
            return False
        
        self.validation_label.configure(text="🔍 Checking...", foreground='#3498db')
        self.master.update()
        
        exists, message = self.check_application_exists(app_name)
        
        if exists:
            self.validation_label.configure(text=message, foreground='#27ae60')
            self.logger.info(f"Application validation successful: {app_name} - {message}")
        else:
            self.validation_label.configure(text=message, foreground='#e74c3c')
            self.logger.warning(f"Application validation failed: {app_name} - {message}")
        
        return exists
    
    def show_running_apps(self):
        """Show currently running applications"""
        running_apps = self.get_running_applications()
        
        # Create a new window to show running apps
        apps_window = tk.Toplevel(self.master)
        apps_window.title("Running Applications")
        apps_window.geometry("500x400")
        apps_window.configure(bg='#f0f0f0')
        
        # Center the window
        apps_window.update_idletasks()
        x = self.master.winfo_x() + 50
        y = self.master.winfo_y() + 50
        apps_window.geometry(f"500x400+{x}+{y}")
        
        main_frame = ttk.Frame(apps_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title = ttk.Label(main_frame, text="Currently Running Applications", 
                         font=('Helvetica', 14, 'bold'))
        title.pack(pady=(0, 10))
        
        # Listbox with scrollbar
        list_frame = ttk.Frame(main_frame)
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        scrollbar = ttk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        apps_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set,
                                 font=('Helvetica', 10))
        apps_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.config(command=apps_listbox.yview)
        
        # Populate listbox
        sorted_apps = sorted(running_apps)
        for app in sorted_apps:
            apps_listbox.insert(tk.END, app)
        
        # Select button
        def select_app():
            selection = apps_listbox.curselection()
            if selection:
                selected_app = apps_listbox.get(selection[0])
                self.app_entry.delete(0, tk.END)
                self.app_entry.insert(0, selected_app)
                apps_window.destroy()
                self.validate_application()
        
        select_btn = ttk.Button(main_frame, text="Select Application",
                               command=select_app, style='Action.TButton')
        select_btn.pack(pady=(0, 10))
        
        info_label = ttk.Label(main_frame,
                              text=f"Found {len(sorted_apps)} running applications",
                              style='Subtitle.TLabel')
        info_label.pack()
    
    def validate_and_start(self):
        """Validate application before starting tracking"""
        app_name = self.app_entry.get().strip()
        
        if not app_name:
            messagebox.showerror("Error", "Please enter an application name to track.")
            return
        
        # Validate application
        exists, message = self.check_application_exists(app_name)
        
        if not exists:
            result = messagebox.askyesno("Application Not Found",
                                       f"{message}\n\n"
                                       "The application might not be running or installed.\n"
                                       "Do you want to continue tracking anyway?")
            if not result:
                return
        
        self.start_tracking()
    
    def start_tracking(self):
        """Start tracking the specified application"""
        app_name = self.app_entry.get().strip()
        
        self.target_app = app_name
        self.is_tracking = True
        self.start_time = time.time()
        self.session_start_time = time.time()
        self.total_time = 0
        self.last_check_time = time.time()
        
        # Log session start
        session_data = {
            "app_name": self.target_app,
            "start_time": datetime.now().isoformat(),
            "status": "started"
        }
        self.logger.info(f"Tracking session started: {session_data}")
        
        # Update UI
        self.start_btn.configure(state=tk.DISABLED)
        self.stop_btn.configure(state=tk.NORMAL)
        self.app_entry.configure(state=tk.DISABLED)
        self.validate_btn.configure(state=tk.DISABLED)
        
        self.status_label.configure(text="Status: Tracking Active",
                                   foreground='#e67e22')
        self.app_status_label.configure(text=f"Target Application: {self.target_app}")
        
        # Start progress bar animation
        self.progress_bar.start(10)
        
        messagebox.showinfo("Tracking Started", 
                           f"Now tracking activity for: {self.target_app}\n"
                           f"Data will be logged to: {self.log_dir}")
    
    def stop_tracking(self):
        """Stop tracking and save session data"""
        if not self.is_tracking:
            return
        
        self.is_tracking = False
        end_time = time.time()
        session_duration = end_time - self.session_start_time
        
        # Prepare session data
        session_data = {
            "app_name": self.target_app,
            "start_time": datetime.fromtimestamp(self.session_start_time).isoformat(),
            "end_time": datetime.now().isoformat(),
            "active_time_seconds": int(self.total_time),
            "session_duration_seconds": int(session_duration),
            "active_percentage": (self.total_time / session_duration * 100) if session_duration > 0 else 0
        }
        
        # Save to tracking data
        self.tracking_data["sessions"].append(session_data)
        
        # Update total stats
        app_stats = self.tracking_data["total_stats"].get(self.target_app, {
            "total_active_seconds": 0,
            "total_sessions": 0,
            "last_tracked": None
        })
        
        app_stats["total_active_seconds"] += int(self.total_time)
        app_stats["total_sessions"] += 1
        app_stats["last_tracked"] = datetime.now().isoformat()
        
        self.tracking_data["total_stats"][self.target_app] = app_stats
        
        # Save data
        self.save_tracking_data()
        
        # Log session end
        self.logger.info(f"Tracking session completed: {session_data}")
        
        # Format time for display
        total_seconds = int(self.total_time)
        hours = total_seconds // 3600
        minutes = (total_seconds % 3600) // 60
        seconds = total_seconds % 60
        
        # Show results
        messagebox.showinfo("Tracking Complete",
                           f"Tracking session completed!\n\n"
                           f"Application: {self.target_app}\n"
                           f"Active Time: {hours:02d}:{minutes:02d}:{seconds:02d}\n"
                           f"Session Duration: {session_duration/60:.1f} minutes\n"
                           f"Activity: {session_data['active_percentage']:.1f}%\n\n"
                           f"Data saved to: {self.data_file}")
        
        # Reset UI
        self.reset_ui()
    
    def reset_ui(self):
        """Reset UI to initial state"""
        self.start_btn.configure(state=tk.NORMAL)
        self.stop_btn.configure(state=tk.DISABLED)
        self.app_entry.configure(state=tk.NORMAL)
        self.validate_btn.configure(state=tk.NORMAL)
        
        self.status_label.configure(text="Status: Ready to track",
                                   foreground='#27ae60')
        self.app_status_label.configure(text="Target Application: None")
        self.time_label.configure(text="Active Time: 00:00:00")
        self.session_label.configure(text="Session Time: 00:00:00")
        
        # Stop progress bar
        self.progress_bar.stop()
        
        # Reset variables
        self.target_app = ""
        self.start_time = None
        self.total_time = 0
    
    def show_tracking_stats(self):
        """Show tracking statistics and data location"""
        stats_window = tk.Toplevel(self.master)
        stats_window.title("Tracking Statistics & Data Location")
        stats_window.geometry("600x500")
        stats_window.configure(bg='#f0f0f0')
        
        # Center the window
        stats_window.update_idletasks()
        x = self.master.winfo_x() + 50
        y = self.master.winfo_y() + 50
        stats_window.geometry(f"600x500+{x}+{y}")
        
        main_frame = ttk.Frame(stats_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title = ttk.Label(main_frame, text="Tracking Statistics & Data", 
                         font=('Helvetica', 14, 'bold'))
        title.pack(pady=(0, 15))
        
        # Data location info
        location_frame = ttk.LabelFrame(main_frame, text="Data Storage Location", padding="10")
        location_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(location_frame, text=f"📁 Log Directory: {self.log_dir}").pack(anchor=tk.W)
        ttk.Label(location_frame, text=f"📄 Data File: {self.data_file}").pack(anchor=tk.W, pady=(2, 0))
        ttk.Label(location_frame, text=f"📊 Log File: app_tracking_{datetime.now().strftime('%Y%m%d')}.log").pack(anchor=tk.W, pady=(2, 0))
        
        # Open folder button
        open_btn = ttk.Button(location_frame, text="🗂️ Open Data Folder",
                             command=lambda: subprocess.run(['xdg-open', str(self.log_dir)]))
        open_btn.pack(anchor=tk.W, pady=(10, 0))
        
        # Statistics
        stats_frame = ttk.LabelFrame(main_frame, text="Application Statistics", padding="10")
        stats_frame.pack(fill=tk.BOTH, expand=True)
        
        # Create treeview for stats
        columns = ('App', 'Total Time', 'Sessions', 'Last Tracked')
        tree = ttk.Treeview(stats_frame, columns=columns, show='headings', height=10)
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=130)
        
        # Add data to tree
        for app_name, stats in self.tracking_data["total_stats"].items():
            total_seconds = stats["total_active_seconds"]
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            time_str = f"{hours:02d}:{minutes:02d}:{total_seconds % 60:02d}"
            
            last_tracked = "Never"
            if stats["last_tracked"]:
                try:
                    dt = datetime.fromisoformat(stats["last_tracked"])
                    last_tracked = dt.strftime("%Y-%m-%d %H:%M")
                except:
                    pass
            
            tree.insert('', tk.END, values=(
                app_name,
                time_str,
                stats["total_sessions"],
                last_tracked
            ))
        
        tree.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Summary
        total_sessions = len(self.tracking_data["sessions"])
        summary_label = ttk.Label(stats_frame, 
                                 text=f"Total Sessions Recorded: {total_sessions}")
        summary_label.pack()
    
    def setup_tracking_variables(self):
        """Initialize tracking variables"""
        self.is_tracking = False
        self.target_app = ""
        self.start_time = None
        self.session_start_time = None
        self.total_time = 0
        self.last_check_time = time.time()
        
        # Start the update loop
        self.update_display()
    
    def is_target_app_active(self):
        """Check if the target application is currently active"""
        if not self.target_app:
            return False
        
        target_lower = self.target_app.lower()
        
        # Method 1: Check window manager (if available)
        if self.disp and self.ewmh:
            try:
                active_window = self.ewmh.getActiveWindow()
                if active_window:
                    window_name = self.ewmh.getWmName(active_window)
                    if window_name:
                        window_title = window_name.decode('utf-8', errors='ignore').lower()
                        if target_lower in window_title:
                            return True
            except Exception as e:
                self.logger.debug(f"Error checking active window: {e}")
        
        # Method 2: Check running processes
        try:
            for proc in psutil.process_iter(['pid', 'name']):
                try:
                    process_name = proc.info['name'].lower()
                    if target_lower in process_name or process_name in target_lower:
                        return True
                except (psutil.NoSuchProcess, psutil.AccessDenied):
                    continue
        except Exception as e:
            self.logger.debug(f"Error checking processes: {e}")
        
        return False
    
    def update_display(self):
        """Update the display with current tracking information"""
        if self.is_tracking and self.start_time and self.session_start_time:
            current_time = time.time()
            
            # Check if target app is active
            if self.is_target_app_active():
                self.total_time += current_time - self.last_check_time
            
            self.last_check_time = current_time
            
            # Update active time display
            total_seconds = int(self.total_time)
            hours = total_seconds // 3600
            minutes = (total_seconds % 3600) // 60
            seconds = total_seconds % 60
            self.time_label.configure(text=f"Active Time: {hours:02d}:{minutes:02d}:{seconds:02d}")
            
            # Update session time display
            session_seconds = int(current_time - self.session_start_time)
            s_hours = session_seconds // 3600
            s_minutes = (session_seconds % 3600) // 60
            s_secs = session_seconds % 60
            self.session_label.configure(text=f"Session Time: {s_hours:02d}:{s_minutes:02d}:{s_secs:02d}")
        
        # Schedule next update
        self.master.after(1000, self.update_display)

def main():
    """Main function to run the application"""
    root = tk.Tk()
    
    # Handle window closing
    def on_closing():
        if messagebox.askokcancel("Quit", "Do you want to quit the Application Tracker?"):
            root.destroy()
    
    root.protocol("WM_DELETE_WINDOW", on_closing)
    
    # Create the application
    try:
        app = ApplicationTracker(root)
        print(f"Application Tracker initialized.")
        print(f"Data will be saved to: {app.log_dir}")
        
        # Start the GUI
        root.mainloop()
    except Exception as e:
        messagebox.showerror("Error", f"Failed to initialize application: {e}")
        print(f"Error: {e}")

if __name__ == "__main__":
    main()
