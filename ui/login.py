"""
Login screen for EAAD Inventory System
Handles user authentication
"""

import tkinter as tk
from tkinter import messagebox
from .styles import *


class LoginWindow(tk.Tk):
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.authenticated_user = None

        # Window configuration
        self.title("EAAD Inventory - Login")
        self.geometry("500x600")
        self.configure(bg=COLORS['bg_primary'])
        self.resizable(False, False)

        # Center window
        self.center_window()

        # Setup UI
        self.setup_ui()

    def center_window(self):
        """Center the window on screen"""
        self.update_idletasks()
        width = 500
        height = 600
        x = (self.winfo_screenwidth() // 2) - (width // 2)
        y = (self.winfo_screenheight() // 2) - (height // 2)
        self.geometry(f'{width}x{height}+{x}+{y}')

    def setup_ui(self):
        """Setup the login UI"""
        # Header
        header_frame = tk.Frame(self, bg=COLORS['pastel_blue'], height=120)
        header_frame.pack(fill='x')
        header_frame.pack_propagate(False)

        tk.Label(
            header_frame,
            text="EAAD Inventory System",
            bg=COLORS['pastel_blue'],
            fg=COLORS['text_primary'],
            font=('Segoe UI', 24, 'bold')
        ).pack(pady=(30, 5))

        tk.Label(
            header_frame,
            text="Electrical and Allied Department",
            bg=COLORS['pastel_blue'],
            fg=COLORS['text_secondary'],
            font=FONTS['normal']
        ).pack()

        # Main container
        container = tk.Frame(self, bg=COLORS['bg_primary'])
        container.pack(fill='both', expand=True, padx=SPACING['xl'], pady=SPACING['xl'])

        # Login title
        tk.Label(
            container,
            text="Please login to continue",
            bg=COLORS['bg_primary'],
            fg=COLORS['text_primary'],
            font=FONTS['heading']
        ).pack(pady=(SPACING['lg'], SPACING['xl']))

        # Login card
        login_card = tk.Frame(container, bg=COLORS['bg_card'], relief='raised', borderwidth=2)
        login_card.pack(fill='both', expand=True, pady=SPACING['md'])

        # Username
        tk.Label(
            login_card,
            text="Username",
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            font=FONTS['subheading']
        ).pack(anchor='w', padx=SPACING['lg'], pady=(SPACING['lg'], SPACING['xs']))

        self.username_var = tk.StringVar()
        username_entry = tk.Entry(
            login_card,
            textvariable=self.username_var,
            bg=COLORS['bg_secondary'],
            fg=COLORS['text_primary'],
            relief='solid',
            borderwidth=1,
            font=FONTS['normal'],
            width=35
        )
        username_entry.pack(padx=SPACING['lg'], pady=SPACING['xs'])
        username_entry.bind('<Return>', lambda e: self.password_entry.focus())

        # Password
        tk.Label(
            login_card,
            text="Password",
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            font=FONTS['subheading']
        ).pack(anchor='w', padx=SPACING['lg'], pady=(SPACING['md'], SPACING['xs']))

        self.password_var = tk.StringVar()
        self.password_entry = tk.Entry(
            login_card,
            textvariable=self.password_var,
            bg=COLORS['bg_secondary'],
            fg=COLORS['text_primary'],
            relief='solid',
            borderwidth=1,
            font=FONTS['normal'],
            show='*',
            width=35
        )
        self.password_entry.pack(padx=SPACING['lg'], pady=SPACING['xs'])
        self.password_entry.bind('<Return>', lambda e: self.login())

        # Login button
        tk.Button(
            login_card,
            text="Login",
            command=self.login,
            **BUTTON_SUCCESS,
            width=20
        ).pack(pady=SPACING['lg'])

        # Hint text
        hint_text = tk.Label(
            container,
            text="Default credentials:\nAdmin: admin / admin123\nUser: user01 / pass01",
            bg=COLORS['bg_primary'],
            fg=COLORS['text_light'],
            font=FONTS['small'],
            justify='center'
        )
        hint_text.pack(pady=SPACING['md'])

        # Focus on username
        username_entry.focus()

    def login(self):
        """Handle login attempt"""
        username = self.username_var.get().strip()
        password = self.password_var.get()

        if not username or not password:
            messagebox.showerror("Error", "Please enter both username and password")
            return

        # Authenticate
        user = self.db_manager.authenticate_user(username, password)

        if user:
            self.authenticated_user = user
            self.destroy()
        else:
            messagebox.showerror("Login Failed", "Invalid username or password")
            self.password_var.set("")
            self.password_entry.focus()
