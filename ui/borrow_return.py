"""
Borrow and Return management view for EAAD Inventory System
Handle borrowing and returning of items
"""

import tkinter as tk
from tkinter import ttk, messagebox
from .styles import *
from utils.validators import validate_positive_integer, validate_not_empty


class BorrowReturnView(tk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent, **FRAME_STYLE)
        self.db_manager = db_manager
        self.setup_ui()
        self.refresh_active_borrows()

    def setup_ui(self):
        """Setup the borrow/return UI"""
        # Header
        header = tk.Frame(self, **FRAME_STYLE)
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        title = tk.Label(header, text="Borrow & Return Management", **LABEL_HEADING)
        title.pack(side='left')

        # Action buttons
        btn_frame = tk.Frame(header, **FRAME_STYLE)
        btn_frame.pack(side='right')

        tk.Button(btn_frame, text="New Borrow", command=self.new_borrow_dialog, **BUTTON_SUCCESS).pack(side='left', padx=SPACING['xs'])
        tk.Button(btn_frame, text="Return Item", command=self.return_item_dialog, **BUTTON_WARNING).pack(side='left', padx=SPACING['xs'])
        tk.Button(btn_frame, text="Refresh", command=self.refresh_active_borrows, **BUTTON_STYLE).pack(side='left', padx=SPACING['xs'])

        # Active borrows section
        tk.Label(self, text="Active Borrows", **LABEL_SUBHEADING).pack(anchor='w', padx=SPACING['lg'], pady=(SPACING['md'], SPACING['xs']))

        # Table
        table_frame = tk.Frame(self, **FRAME_STYLE)
        table_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['sm'])

        # Scrollbars
        y_scrollbar = ttk.Scrollbar(table_frame)
        y_scrollbar.pack(side='right', fill='y')

        x_scrollbar = ttk.Scrollbar(table_frame, orient='horizontal')
        x_scrollbar.pack(side='bottom', fill='x')

        # Treeview
        columns = ('Log ID', 'Item', 'Organization', 'Borrower', 'Quantity', 'Borrowed At')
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
        self.tree.heading('Log ID', text='Log ID')
        self.tree.heading('Item', text='Item')
        self.tree.heading('Organization', text='Organization')
        self.tree.heading('Borrower', text='Borrower')
        self.tree.heading('Quantity', text='Quantity')
        self.tree.heading('Borrowed At', text='Borrowed At')

        self.tree.column('Log ID', width=70, anchor='center')
        self.tree.column('Item', width=200)
        self.tree.column('Organization', width=150)
        self.tree.column('Borrower', width=150)
        self.tree.column('Quantity', width=80, anchor='center')
        self.tree.column('Borrowed At', width=150)

        self.tree.pack(fill='both', expand=True)

        # Apply styling
        style = ttk.Style()
        style.configure('Treeview',
                       background=TREEVIEW_COLORS['background'],
                       fieldbackground=TREEVIEW_COLORS['fieldbackground'],
                       foreground=TREEVIEW_COLORS['foreground'])
        style.map('Treeview', background=[('selected', TREEVIEW_COLORS['selected_bg'])])

    def refresh_active_borrows(self):
        """Refresh active borrows list"""
        # Clear existing
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Load active borrows
        borrows = self.db_manager.get_active_borrows()
        for borrow in borrows:
            self.tree.insert('', 'end', values=(
                borrow['id'],
                borrow['item_name'],
                borrow['org_name'],
                borrow['borrower_name'],
                borrow['quantity'],
                borrow['borrowed_at']
            ))

    def new_borrow_dialog(self):
        """Open dialog to create new borrow record"""
        dialog = BorrowDialog(self, self.db_manager)
        self.wait_window(dialog)
        self.refresh_active_borrows()

    def return_item_dialog(self):
        """Open dialog to return an item"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a borrow record to return")
            return

        log_id = self.tree.item(selection[0])['values'][0]
        dialog = ReturnDialog(self, self.db_manager, log_id)
        self.wait_window(dialog)
        self.refresh_active_borrows()


class BorrowDialog(tk.Toplevel):
    """Dialog for creating a new borrow record"""

    def __init__(self, parent, db_manager):
        super().__init__(parent)
        self.db_manager = db_manager

        self.title("New Borrow")
        self.geometry("450x400")
        self.configure(bg=COLORS['bg_primary'])
        self.resizable(False, False)

        # Make modal
        self.transient(parent)
        self.grab_set()

        self.setup_ui()
        self.load_data()

    def setup_ui(self):
        """Setup dialog UI"""
        container = tk.Frame(self, **FRAME_STYLE)
        container.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['lg'])

        # Item selection
        tk.Label(container, text="Item *", **LABEL_STYLE).grid(row=0, column=0, sticky='w', pady=SPACING['xs'])
        self.item_var = tk.StringVar()
        self.item_combo = ttk.Combobox(container, textvariable=self.item_var, state='readonly', width=37)
        self.item_combo.grid(row=0, column=1, pady=SPACING['xs'])
        self.item_combo.bind('<<ComboboxSelected>>', self.on_item_selected)

        # Available quantity display
        tk.Label(container, text="Available Quantity:", **LABEL_STYLE).grid(row=1, column=0, sticky='w', pady=SPACING['xs'])
        self.available_label = tk.Label(container, text="0", bg=COLORS['bg_primary'], fg=COLORS['text_primary'], font=FONTS['subheading'])
        self.available_label.grid(row=1, column=1, sticky='w', pady=SPACING['xs'])

        # Organization selection
        tk.Label(container, text="Organization *", **LABEL_STYLE).grid(row=2, column=0, sticky='w', pady=SPACING['xs'])
        self.org_var = tk.StringVar()
        self.org_combo = ttk.Combobox(container, textvariable=self.org_var, state='readonly', width=37)
        self.org_combo.grid(row=2, column=1, pady=SPACING['xs'])

        # Borrower name
        tk.Label(container, text="Borrower Name *", **LABEL_STYLE).grid(row=3, column=0, sticky='w', pady=SPACING['xs'])
        self.borrower_var = tk.StringVar()
        tk.Entry(container, textvariable=self.borrower_var, **ENTRY_STYLE, width=40).grid(row=3, column=1, pady=SPACING['xs'])

        # Quantity
        tk.Label(container, text="Quantity *", **LABEL_STYLE).grid(row=4, column=0, sticky='w', pady=SPACING['xs'])
        self.quantity_var = tk.StringVar()
        tk.Entry(container, textvariable=self.quantity_var, **ENTRY_STYLE, width=40).grid(row=4, column=1, pady=SPACING['xs'])

        # Buttons
        btn_frame = tk.Frame(container, **FRAME_STYLE)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=SPACING['lg'])

        tk.Button(btn_frame, text="Borrow", command=self.save, **BUTTON_SUCCESS).pack(side='left', padx=SPACING['xs'])
        tk.Button(btn_frame, text="Cancel", command=self.destroy, **BUTTON_STYLE).pack(side='left', padx=SPACING['xs'])

    def load_data(self):
        """Load items and organizations"""
        # Load items
        items = self.db_manager.get_all_items()
        self.items_dict = {f"{item['name']} (ID: {item['id']})": item for item in items}
        self.item_combo['values'] = list(self.items_dict.keys())

        # Load organizations
        orgs = self.db_manager.get_all_organizations()
        self.orgs_dict = {org['name']: org for org in orgs}
        self.org_combo['values'] = list(self.orgs_dict.keys())

    def on_item_selected(self, event):
        """Update available quantity when item is selected"""
        item_key = self.item_var.get()
        if item_key in self.items_dict:
            quantity = self.items_dict[item_key]['quantity']
            self.available_label.config(text=str(quantity))

    def save(self):
        """Create borrow record"""
        # Validate item
        item_key = self.item_var.get()
        if not item_key:
            messagebox.showerror("Validation Error", "Please select an item")
            return

        # Validate organization
        org_name = self.org_var.get()
        if not org_name:
            messagebox.showerror("Validation Error", "Please select an organization")
            return

        # Validate borrower name
        is_valid, msg = validate_not_empty(self.borrower_var.get(), "Borrower name")
        if not is_valid:
            messagebox.showerror("Validation Error", msg)
            return

        # Validate quantity
        is_valid, msg, quantity = validate_positive_integer(self.quantity_var.get(), "Quantity")
        if not is_valid or quantity == 0:
            messagebox.showerror("Validation Error", msg or "Quantity must be greater than 0")
            return

        # Get item and org IDs
        item = self.items_dict[item_key]
        org = self.orgs_dict[org_name]

        # Create borrow record
        success, message, log_id = self.db_manager.create_borrow_record(
            item['id'],
            org['id'],
            self.borrower_var.get().strip(),
            quantity
        )

        if success:
            messagebox.showinfo("Success", message)
            self.destroy()
        else:
            messagebox.showerror("Error", message)


class ReturnDialog(tk.Toplevel):
    """Dialog for returning an item"""

    def __init__(self, parent, db_manager, log_id):
        super().__init__(parent)
        self.db_manager = db_manager
        self.log_id = log_id

        self.title("Return Item")
        self.geometry("450x450")
        self.configure(bg=COLORS['bg_primary'])
        self.resizable(False, False)

        # Make modal
        self.transient(parent)
        self.grab_set()

        self.setup_ui()

    def setup_ui(self):
        """Setup dialog UI"""
        container = tk.Frame(self, bg=COLORS['bg_primary'])
        container.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['lg'])

        # Title
        tk.Label(
            container,
            text="Return Item",
            bg=COLORS['bg_primary'],
            fg=COLORS['text_primary'],
            font=FONTS['heading']
        ).pack(pady=SPACING['md'])

        # Get borrow details to display
        conn = self.db_manager.get_connection()
        cursor = conn.execute(
            """SELECT bl.*, i.name as item_name, o.name as org_name
               FROM borrow_logs bl
               JOIN items i ON bl.item_id = i.id
               JOIN organizations o ON bl.org_id = o.id
               WHERE bl.id = ?""",
            (self.log_id,)
        )
        borrow_info = cursor.fetchone()

        if borrow_info:
            # Display borrow information
            info_frame = tk.Frame(
                container,
                bg=COLORS['bg_card'],
                relief='solid',
                borderwidth=1
            )
            info_frame.pack(fill='x', pady=SPACING['sm'])

            tk.Label(
                info_frame,
                text=f"Item: {borrow_info['item_name']}",
                bg=COLORS['bg_card'],
                fg=COLORS['text_primary'],
                font=FONTS['subheading']
            ).pack(anchor='w', padx=SPACING['md'], pady=SPACING['xs'])

            tk.Label(
                info_frame,
                text=f"Organization: {borrow_info['org_name']}",
                bg=COLORS['bg_card'],
                fg=COLORS['text_secondary'],
                font=FONTS['normal']
            ).pack(anchor='w', padx=SPACING['md'], pady=SPACING['xs'])

            tk.Label(
                info_frame,
                text=f"Borrower: {borrow_info['borrower_name']}",
                bg=COLORS['bg_card'],
                fg=COLORS['text_secondary'],
                font=FONTS['normal']
            ).pack(anchor='w', padx=SPACING['md'], pady=SPACING['xs'])

            tk.Label(
                info_frame,
                text=f"Quantity: {borrow_info['quantity']}",
                bg=COLORS['bg_card'],
                fg=COLORS['text_secondary'],
                font=FONTS['normal']
            ).pack(anchor='w', padx=SPACING['md'], pady=SPACING['xs'])

        # Notes label
        tk.Label(
            container,
            text="Condition Notes (optional):",
            bg=COLORS['bg_primary'],
            fg=COLORS['text_primary'],
            font=FONTS['normal']
        ).pack(anchor='w', pady=(SPACING['md'], SPACING['xs']))

        # Notes text area
        self.notes_text = tk.Text(
            container,
            width=40,
            height=5,
            bg=COLORS['bg_secondary'],
            fg=COLORS['text_primary'],
            relief='solid',
            borderwidth=1,
            font=FONTS['normal']
        )
        self.notes_text.pack(pady=SPACING['xs'])

        # Buttons
        btn_frame = tk.Frame(container, bg=COLORS['bg_primary'])
        btn_frame.pack(pady=SPACING['lg'])

        tk.Button(
            btn_frame,
            text="Confirm Return",
            command=self.return_item,
            **BUTTON_SUCCESS,
            width=15
        ).pack(side='left', padx=SPACING['xs'])

        tk.Button(
            btn_frame,
            text="Cancel",
            command=self.destroy,
            **BUTTON_STYLE,
            width=10
        ).pack(side='left', padx=SPACING['xs'])

    def return_item(self):
        """Process the return"""
        notes = self.notes_text.get('1.0', 'end-1c').strip()

        success, message = self.db_manager.return_item(self.log_id, notes)

        if success:
            messagebox.showinfo("Success", message)
            self.destroy()
        else:
            messagebox.showerror("Error", message)
