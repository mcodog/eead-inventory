"""
Organization management view for EAAD Inventory System
Add, edit, and delete organizations
"""

import tkinter as tk
from tkinter import ttk, messagebox
from .styles import *
from utils.validators import validate_not_empty


class OrganizationsView(tk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent, **FRAME_STYLE)
        self.db_manager = db_manager
        self.setup_ui()
        self.refresh_organizations()

    def setup_ui(self):
        """Setup the organizations UI"""
        # Header
        header = tk.Frame(self, **FRAME_STYLE)
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        title = tk.Label(header, text="Organizations Management", **LABEL_HEADING)
        title.pack(side='left')

        # Action buttons
        btn_frame = tk.Frame(header, **FRAME_STYLE)
        btn_frame.pack(side='right')

        tk.Button(btn_frame, text="Add Organization", command=self.add_org_dialog, **BUTTON_SUCCESS).pack(side='left', padx=SPACING['xs'])
        tk.Button(btn_frame, text="Edit Organization", command=self.edit_org_dialog, **BUTTON_STYLE).pack(side='left', padx=SPACING['xs'])
        tk.Button(btn_frame, text="Delete Organization", command=self.delete_org, **BUTTON_DANGER).pack(side='left', padx=SPACING['xs'])

        # Organizations table
        table_frame = tk.Frame(self, **FRAME_STYLE)
        table_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['sm'])

        # Scrollbars
        y_scrollbar = ttk.Scrollbar(table_frame)
        y_scrollbar.pack(side='right', fill='y')

        x_scrollbar = ttk.Scrollbar(table_frame, orient='horizontal')
        x_scrollbar.pack(side='bottom', fill='x')

        # Treeview
        columns = ('ID', 'Name', 'Identifier')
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
        self.tree.heading('Name', text='Name')
        self.tree.heading('Identifier', text='Identifier')

        self.tree.column('ID', width=80, anchor='center')
        self.tree.column('Name', width=300)
        self.tree.column('Identifier', width=300)

        self.tree.pack(fill='both', expand=True)

        # Apply styling
        style = ttk.Style()
        style.configure('Treeview',
                       background=TREEVIEW_COLORS['background'],
                       fieldbackground=TREEVIEW_COLORS['fieldbackground'],
                       foreground=TREEVIEW_COLORS['foreground'])
        style.map('Treeview', background=[('selected', TREEVIEW_COLORS['selected_bg'])])

    def refresh_organizations(self):
        """Refresh organizations list"""
        # Clear existing
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Load organizations
        orgs = self.db_manager.get_all_organizations()
        for org in orgs:
            self.tree.insert('', 'end', values=(
                org['id'],
                org['name'],
                org['identifier']
            ))

    def add_org_dialog(self):
        """Open dialog to add new organization"""
        dialog = OrganizationDialog(self, self.db_manager, title="Add Organization")
        self.wait_window(dialog)
        self.refresh_organizations()

    def edit_org_dialog(self):
        """Open dialog to edit selected organization"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an organization to edit")
            return

        org_id = self.tree.item(selection[0])['values'][0]
        org = self.db_manager.get_organization(org_id)

        if org:
            dialog = OrganizationDialog(self, self.db_manager, title="Edit Organization", org=org)
            self.wait_window(dialog)
            self.refresh_organizations()

    def delete_org(self):
        """Delete selected organization"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an organization to delete")
            return

        org_id = self.tree.item(selection[0])['values'][0]
        org_name = self.tree.item(selection[0])['values'][1]

        if messagebox.askyesno("Confirm Delete",
                              f"Are you sure you want to delete '{org_name}'?\n\n"
                              "This will also delete all borrow records for this organization."):
            try:
                self.db_manager.delete_organization(org_id)
                messagebox.showinfo("Success", "Organization deleted successfully")
                self.refresh_organizations()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to delete organization: {str(e)}")


class OrganizationDialog(tk.Toplevel):
    """Dialog for adding/editing organizations"""

    def __init__(self, parent, db_manager, title="Organization", org=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.org = org

        self.title(title)
        self.geometry("450x250")
        self.configure(bg=COLORS['bg_primary'])
        self.resizable(False, False)

        # Make modal
        self.transient(parent)
        self.grab_set()

        self.setup_ui()

        # Populate if editing
        if self.org:
            self.populate_fields()

    def setup_ui(self):
        """Setup dialog UI"""
        container = tk.Frame(self, **FRAME_STYLE)
        container.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['lg'])

        # Name
        tk.Label(container, text="Organization Name *", **LABEL_STYLE).grid(
            row=0, column=0, sticky='w', pady=SPACING['xs']
        )
        self.name_var = tk.StringVar()
        tk.Entry(container, textvariable=self.name_var, **ENTRY_STYLE, width=40).grid(
            row=0, column=1, pady=SPACING['xs']
        )

        # Identifier
        tk.Label(container, text="Identifier *", **LABEL_STYLE).grid(
            row=1, column=0, sticky='w', pady=SPACING['xs']
        )
        self.identifier_var = tk.StringVar()
        tk.Entry(container, textvariable=self.identifier_var, **ENTRY_STYLE, width=40).grid(
            row=1, column=1, pady=SPACING['xs']
        )

        tk.Label(
            container,
            text="(e.g., EAAD, MAAD, etc.)",
            **{**LABEL_STYLE, 'fg': COLORS['text_light'], 'font': FONTS['small']}
        ).grid(row=2, column=1, sticky='w', pady=(0, SPACING['md']))

        # Buttons
        btn_frame = tk.Frame(container, **FRAME_STYLE)
        btn_frame.grid(row=3, column=0, columnspan=2, pady=SPACING['lg'])

        tk.Button(btn_frame, text="Save", command=self.save, **BUTTON_SUCCESS).pack(
            side='left', padx=SPACING['xs']
        )
        tk.Button(btn_frame, text="Cancel", command=self.destroy, **BUTTON_STYLE).pack(
            side='left', padx=SPACING['xs']
        )

    def populate_fields(self):
        """Populate fields when editing"""
        self.name_var.set(self.org['name'])
        self.identifier_var.set(self.org['identifier'])

    def save(self):
        """Save the organization"""
        # Validate name
        is_valid, msg = validate_not_empty(self.name_var.get(), "Organization name")
        if not is_valid:
            messagebox.showerror("Validation Error", msg)
            return

        # Validate identifier
        is_valid, msg = validate_not_empty(self.identifier_var.get(), "Identifier")
        if not is_valid:
            messagebox.showerror("Validation Error", msg)
            return

        name = self.name_var.get().strip()
        identifier = self.identifier_var.get().strip()

        try:
            if self.org:
                # Update existing organization
                self.db_manager.update_organization(self.org['id'], name, identifier)
                messagebox.showinfo("Success", "Organization updated successfully")
            else:
                # Add new organization
                self.db_manager.add_organization(name, identifier)
                messagebox.showinfo("Success", "Organization added successfully")

            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save organization: {str(e)}\n\n"
                               "Note: Name and Identifier must be unique.")
