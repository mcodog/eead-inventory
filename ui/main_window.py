"""
Main application window for EAAD Inventory System
Contains tabbed navigation for all modules
"""

import tkinter as tk
from tkinter import ttk, messagebox
from .styles import *
from .dashboard import DashboardView
from .inventory import InventoryView
from .borrow_return import BorrowReturnView
from .activity_logs import ActivityLogsView


class MainWindow(tk.Tk):
    def __init__(self, db_manager, current_user):
        super().__init__()
        self.db_manager = db_manager
        self.current_user = current_user

        # Window configuration
        self.title("EAAD Inventory Management System")
        self.geometry("1200x700")
        self.configure(bg=COLORS['bg_primary'])

        # Center window on screen
        self.center_window()

        # Setup UI
        self.setup_ui()

    def center_window(self):
        """Center the window on screen"""
        self.update_idletasks()
        width = self.winfo_width()
        height = self.winfo_height()
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

    def setup_ui(self):
        """Setup the main window UI"""
        # Header
        header = tk.Frame(self, bg=COLORS['pastel_blue'], height=90)
        header.pack(fill='x')
        header.pack_propagate(False)

        # Left side - Title
        left_frame = tk.Frame(header, bg=COLORS['pastel_blue'])
        left_frame.pack(side='left', fill='both', expand=True, padx=SPACING['lg'])

        tk.Label(
            left_frame,
            text="EAAD Inventory Management System",
            bg=COLORS['pastel_blue'],
            fg=COLORS['text_primary'],
            font=('Segoe UI', 20, 'bold')
        ).pack(anchor='w', pady=(SPACING['md'], 0))

        tk.Label(
            left_frame,
            text="Electrical and Allied Department",
            bg=COLORS['pastel_blue'],
            fg=COLORS['text_secondary'],
            font=FONTS['normal']
        ).pack(anchor='w')

        # Right side - User info and logout
        right_frame = tk.Frame(header, bg=COLORS['pastel_blue'])
        right_frame.pack(side='right', padx=SPACING['lg'])

        tk.Label(
            right_frame,
            text=f"Logged in as:",
            bg=COLORS['pastel_blue'],
            fg=COLORS['text_secondary'],
            font=FONTS['small']
        ).pack(anchor='e')

        tk.Label(
            right_frame,
            text=f"{self.current_user['full_name']} ({self.current_user['role'].upper()})",
            bg=COLORS['pastel_blue'],
            fg=COLORS['text_primary'],
            font=FONTS['subheading']
        ).pack(anchor='e', pady=(0, SPACING['xs']))

        tk.Button(
            right_frame,
            text="Logout",
            command=self.logout,
            bg=COLORS['accent_danger'],
            fg=COLORS['text_primary'],
            font=FONTS['normal'],
            relief='flat',
            padx=SPACING['md'],
            pady=SPACING['xs'],
            cursor='hand2'
        ).pack(anchor='e')

        # Main container
        main_container = tk.Frame(self, **FRAME_STYLE)
        main_container.pack(fill='both', expand=True)

        # Create notebook (tabbed interface)
        style = ttk.Style()
        style.theme_use('default')

        # Configure tab styling
        style.configure('TNotebook', background=COLORS['bg_primary'], borderwidth=0)
        style.configure('TNotebook.Tab',
                       background=COLORS['bg_card'],
                       foreground=COLORS['text_primary'],
                       padding=[20, 10],
                       font=FONTS['subheading'])
        style.map('TNotebook.Tab',
                 background=[('selected', COLORS['pastel_blue'])],
                 foreground=[('selected', COLORS['text_primary'])])

        self.notebook = ttk.Notebook(main_container)
        self.notebook.pack(fill='both', expand=True, padx=SPACING['md'], pady=SPACING['md'])

        # Create tabs
        self.dashboard_view = DashboardView(self.notebook, self.db_manager)
        self.inventory_view = InventoryView(self.notebook, self.db_manager)
        self.borrow_return_view = BorrowReturnView(self.notebook, self.db_manager)
        self.activity_logs_view = ActivityLogsView(self.notebook, self.db_manager)

        # Add tabs to notebook (all users)
        self.notebook.add(self.dashboard_view, text="Dashboard")
        self.notebook.add(self.inventory_view, text="Inventory")
        self.notebook.add(self.borrow_return_view, text="Borrow & Return")
        self.notebook.add(self.activity_logs_view, text="Activity Logs")

        # Admin-only tabs
        if self.current_user['role'] == 'admin':
            from .organizations import OrganizationsView
            from .users import UsersView

            self.organizations_view = OrganizationsView(self.notebook, self.db_manager)
            self.users_view = UsersView(self.notebook, self.db_manager, self.current_user)

            self.notebook.add(self.organizations_view, text="Organizations")
            self.notebook.add(self.users_view, text="Users")

        # Bind tab change event to refresh views
        self.notebook.bind('<<NotebookTabChanged>>', self.on_tab_changed)

        # Footer
        footer = tk.Frame(self, **FRAME_STYLE, height=30)
        footer.pack(fill='x', side='bottom')
        footer.pack_propagate(False)

        footer_label = tk.Label(
            footer,
            text="© 2025 EAAD - University Organization",
            **{**LABEL_STYLE, 'fg': COLORS['text_light'], 'font': FONTS['small']}
        )
        footer_label.pack(side='right', padx=SPACING['md'])

    def logout(self):
        """Handle logout"""
        if messagebox.askyesno("Logout", "Are you sure you want to logout?"):
            self.destroy()

    def on_tab_changed(self, event):
        """Handle tab change event to refresh views"""
        selected_tab = event.widget.select()
        tab_text = event.widget.tab(selected_tab, "text")

        # Refresh the appropriate view
        if tab_text == "Dashboard":
            self.dashboard_view.refresh_stats()
        elif tab_text == "Inventory":
            self.inventory_view.refresh_items()
        elif tab_text == "Borrow & Return":
            self.borrow_return_view.refresh_active_borrows()
        elif tab_text == "Activity Logs":
            self.activity_logs_view.refresh_logs()
        elif tab_text == "Organizations" and self.current_user['role'] == 'admin':
            self.organizations_view.refresh_organizations()
        elif tab_text == "Users" and self.current_user['role'] == 'admin':
            self.users_view.refresh_users()
