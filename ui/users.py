"""
User management view for EAAD Inventory System (Admin only)
Add, edit, and delete users
"""

import tkinter as tk
from tkinter import ttk, messagebox
from .styles import *
from utils.validators import validate_not_empty


class UsersView(tk.Frame):
    def __init__(self, parent, db_manager, current_user):
        super().__init__(parent, bg=COLORS['bg_primary'])
        self.db_manager = db_manager
        self.current_user = current_user
        self.setup_ui()
        self.refresh_users()

    def setup_ui(self):
        """Setup the users UI"""
        # Header
        header = tk.Frame(self, bg=COLORS['bg_primary'])
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        title = tk.Label(header, text="User Management", bg=COLORS['bg_primary'],
                        fg=COLORS['text_primary'], font=FONTS['heading'])
        title.pack(side='left')

        # Action buttons
        btn_frame = tk.Frame(header, bg=COLORS['bg_primary'])
        btn_frame.pack(side='right')

        tk.Button(btn_frame, text="Add User", command=self.add_user_dialog, **BUTTON_SUCCESS).pack(side='left', padx=SPACING['xs'])
        tk.Button(btn_frame, text="Edit User", command=self.edit_user_dialog, **BUTTON_STYLE).pack(side='left', padx=SPACING['xs'])
        tk.Button(btn_frame, text="Delete User", command=self.delete_user, **BUTTON_DANGER).pack(side='left', padx=SPACING['xs'])

        # Users table
        table_frame = tk.Frame(self, bg=COLORS['bg_primary'])
        table_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['sm'])

        # Scrollbars
        y_scrollbar = ttk.Scrollbar(table_frame)
        y_scrollbar.pack(side='right', fill='y')

        x_scrollbar = ttk.Scrollbar(table_frame, orient='horizontal')
        x_scrollbar.pack(side='bottom', fill='x')

        # Treeview
        columns = ('ID', 'Username', 'Full Name', 'Role', 'Created At')
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show='headings',
            yscrollcommand=y_scrollbar.set,
            xscrollcommand=x_scrollbar.set
        )

        y_scrollbar.config(command=self.tree.yview)
        x_scrollbar.config(command=self.tree.xview)

        # Define columns
        self.tree.heading('ID', text='ID')
        self.tree.heading('Username', text='Username')
        self.tree.heading('Full Name', text='Full Name')
        self.tree.heading('Role', text='Role')
        self.tree.heading('Created At', text='Created At')

        self.tree.column('ID', width=60, anchor='center')
        self.tree.column('Username', width=150)
        self.tree.column('Full Name', width=250)
        self.tree.column('Role', width=100, anchor='center')
        self.tree.column('Created At', width=180)

        self.tree.pack(fill='both', expand=True)

        # Apply styling
        style = ttk.Style()
        style.configure('Treeview',
                       background=TREEVIEW_COLORS['background'],
                       fieldbackground=TREEVIEW_COLORS['fieldbackground'],
                       foreground=TREEVIEW_COLORS['foreground'])
        style.map('Treeview', background=[('selected', TREEVIEW_COLORS['selected_bg'])])

    def refresh_users(self):
        """Refresh users list"""
        # Clear existing
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Load users
        users = self.db_manager.get_all_users()
        for user in users:
            self.tree.insert('', 'end', values=(
                user['id'],
                user['username'],
                user['full_name'],
                user['role'].upper(),
                user['created_at']
            ))

    def add_user_dialog(self):
        """Open dialog to add new user"""
        dialog = UserDialog(self, self.db_manager, title="Add User")
        self.wait_window(dialog)
        self.refresh_users()

    def edit_user_dialog(self):
        """Open dialog to edit selected user"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a user to edit")
            return

        user_id = self.tree.item(selection[0])['values'][0]
        user = self.db_manager.get_user(user_id)

        if user:
            dialog = UserDialog(self, self.db_manager, title="Edit User", user=user)
            self.wait_window(dialog)
            self.refresh_users()

    def delete_user(self):
        """Delete selected user"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a user to delete")
            return

        user_id = self.tree.item(selection[0])['values'][0]
        username = self.tree.item(selection[0])['values'][1]

        # Prevent deleting yourself
        if user_id == self.current_user['id']:
            messagebox.showerror("Error", "You cannot delete your own account")
            return

        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete user '{username}'?"):
            try:
                self.db_manager.delete_user(user_id)
                messagebox.showinfo("Success", "User deleted successfully")
                self.refresh_users()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete user: {str(e)}")


class UserDialog(tk.Toplevel):
    """Dialog for adding/editing users"""

    def __init__(self, parent, db_manager, title="User", user=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.user = user

        self.title(title)
        self.geometry("450x400")
        self.configure(bg=COLORS['bg_primary'])
        self.resizable(False, False)

        # Make modal
        self.transient(parent)
        self.grab_set()

        self.setup_ui()

        # Populate if editing
        if self.user:
            self.populate_fields()

    def setup_ui(self):
        """Setup dialog UI"""
        container = tk.Frame(self, bg=COLORS['bg_primary'])
        container.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['lg'])

        # Username
        tk.Label(container, text="Username *", bg=COLORS['bg_primary'],
                fg=COLORS['text_primary'], font=FONTS['normal']).grid(
            row=0, column=0, sticky='w', pady=SPACING['xs']
        )
        self.username_var = tk.StringVar()
        tk.Entry(container, textvariable=self.username_var,
                bg=COLORS['bg_secondary'], fg=COLORS['text_primary'],
                relief='solid', borderwidth=1, font=FONTS['normal'], width=40).grid(
            row=0, column=1, pady=SPACING['xs']
        )

        # Full Name
        tk.Label(container, text="Full Name *", bg=COLORS['bg_primary'],
                fg=COLORS['text_primary'], font=FONTS['normal']).grid(
            row=1, column=0, sticky='w', pady=SPACING['xs']
        )
        self.full_name_var = tk.StringVar()
        tk.Entry(container, textvariable=self.full_name_var,
                bg=COLORS['bg_secondary'], fg=COLORS['text_primary'],
                relief='solid', borderwidth=1, font=FONTS['normal'], width=40).grid(
            row=1, column=1, pady=SPACING['xs']
        )

        # Role
        tk.Label(container, text="Role *", bg=COLORS['bg_primary'],
                fg=COLORS['text_primary'], font=FONTS['normal']).grid(
            row=2, column=0, sticky='w', pady=SPACING['xs']
        )
        self.role_var = tk.StringVar(value='user')
        role_frame = tk.Frame(container, bg=COLORS['bg_primary'])
        role_frame.grid(row=2, column=1, sticky='w', pady=SPACING['xs'])

        tk.Radiobutton(role_frame, text="User", variable=self.role_var, value='user',
                      bg=COLORS['bg_primary'], fg=COLORS['text_primary'],
                      font=FONTS['normal'], relief='flat').pack(side='left', padx=SPACING['xs'])
        tk.Radiobutton(role_frame, text="Admin", variable=self.role_var, value='admin',
                      bg=COLORS['bg_primary'], fg=COLORS['text_primary'],
                      font=FONTS['normal'], relief='flat').pack(side='left', padx=SPACING['xs'])

        # Password
        tk.Label(container, text="Password *", bg=COLORS['bg_primary'],
                fg=COLORS['text_primary'], font=FONTS['normal']).grid(
            row=3, column=0, sticky='w', pady=SPACING['xs']
        )
        self.password_var = tk.StringVar()
        tk.Entry(container, textvariable=self.password_var, show='*',
                bg=COLORS['bg_secondary'], fg=COLORS['text_primary'],
                relief='solid', borderwidth=1, font=FONTS['normal'], width=40).grid(
            row=3, column=1, pady=SPACING['xs']
        )

        if self.user:
            tk.Label(container, text="(Leave blank to keep current)", bg=COLORS['bg_primary'],
                    fg=COLORS['text_light'], font=FONTS['small']).grid(
                row=4, column=1, sticky='w'
            )

        # Buttons
        btn_frame = tk.Frame(container, bg=COLORS['bg_primary'])
        btn_frame.grid(row=5, column=0, columnspan=2, pady=SPACING['lg'])

        tk.Button(btn_frame, text="Save", command=self.save, **BUTTON_SUCCESS).pack(
            side='left', padx=SPACING['xs']
        )
        tk.Button(btn_frame, text="Cancel", command=self.destroy, **BUTTON_STYLE).pack(
            side='left', padx=SPACING['xs']
        )

    def populate_fields(self):
        """Populate fields when editing"""
        self.username_var.set(self.user['username'])
        self.full_name_var.set(self.user['full_name'])
        self.role_var.set(self.user['role'])

    def save(self):
        """Save the user"""
        # Validate username
        is_valid, msg = validate_not_empty(self.username_var.get(), "Username")
        if not is_valid:
            messagebox.showerror("Validation Error", msg)
            return

        # Validate full name
        is_valid, msg = validate_not_empty(self.full_name_var.get(), "Full name")
        if not is_valid:
            messagebox.showerror("Validation Error", msg)
            return

        # Validate password for new users
        if not self.user:
            is_valid, msg = validate_not_empty(self.password_var.get(), "Password")
            if not is_valid:
                messagebox.showerror("Validation Error", msg)
                return

        username = self.username_var.get().strip()
        full_name = self.full_name_var.get().strip()
        role = self.role_var.get()
        password = self.password_var.get()

        try:
            if self.user:
                # Update existing user
                self.db_manager.update_user(
                    self.user['id'], username, full_name, role,
                    password if password else None
                )
                messagebox.showinfo("Success", "User updated successfully")
            else:
                # Add new user
                self.db_manager.add_user(username, password, full_name, role)
                messagebox.showinfo("Success", "User added successfully")

            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save user: {str(e)}\n\nUsername must be unique.")
