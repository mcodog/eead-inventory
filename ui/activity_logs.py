"""
Activity logs view for EAAD Inventory System
View all borrow and return activity logs
"""

import tkinter as tk
from tkinter import ttk
from .styles import *


class ActivityLogsView(tk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent, **FRAME_STYLE)
        self.db_manager = db_manager
        self.setup_ui()
        self.refresh_logs()

    def setup_ui(self):
        """Setup the activity logs UI"""
        # Header
        header = tk.Frame(self, **FRAME_STYLE)
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        title = tk.Label(header, text="Activity Logs", **LABEL_HEADING)
        title.pack(side='left')

        # Refresh button
        tk.Button(header, text="Refresh", command=self.refresh_logs, **BUTTON_STYLE).pack(side='right')

        # Search bar
        search_frame = tk.Frame(self, **FRAME_STYLE)
        search_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['sm'])

        tk.Label(search_frame, text="Search:", **LABEL_STYLE).pack(side='left', padx=(0, SPACING['xs']))
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.search_logs())
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, **ENTRY_STYLE, width=40)
        search_entry.pack(side='left', padx=SPACING['xs'])

        tk.Button(search_frame, text="Clear", command=lambda: self.search_var.set(""), **BUTTON_STYLE).pack(side='left', padx=SPACING['xs'])

        # Filter options
        filter_frame = tk.Frame(self, **FRAME_STYLE)
        filter_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['sm'])

        tk.Label(filter_frame, text="Filter:", **LABEL_STYLE).pack(side='left', padx=(0, SPACING['xs']))

        self.filter_var = tk.StringVar(value="all")
        tk.Radiobutton(
            filter_frame,
            text="All",
            variable=self.filter_var,
            value="all",
            command=self.refresh_logs,
            **{**LABEL_STYLE, 'relief': 'flat'}
        ).pack(side='left', padx=SPACING['xs'])

        tk.Radiobutton(
            filter_frame,
            text="Active (Not Returned)",
            variable=self.filter_var,
            value="active",
            command=self.refresh_logs,
            **{**LABEL_STYLE, 'relief': 'flat'}
        ).pack(side='left', padx=SPACING['xs'])

        tk.Radiobutton(
            filter_frame,
            text="Returned",
            variable=self.filter_var,
            value="returned",
            command=self.refresh_logs,
            **{**LABEL_STYLE, 'relief': 'flat'}
        ).pack(side='left', padx=SPACING['xs'])

        # Logs table
        table_frame = tk.Frame(self, **FRAME_STYLE)
        table_frame.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['sm'])

        # Scrollbars
        y_scrollbar = ttk.Scrollbar(table_frame)
        y_scrollbar.pack(side='right', fill='y')

        x_scrollbar = ttk.Scrollbar(table_frame, orient='horizontal')
        x_scrollbar.pack(side='bottom', fill='x')

        # Treeview
        columns = ('Log ID', 'Item', 'Organization', 'Borrower', 'Quantity', 'Borrowed At', 'Returned At', 'Notes')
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
        self.tree.heading('Returned At', text='Returned At')
        self.tree.heading('Notes', text='Notes')

        self.tree.column('Log ID', width=70, anchor='center')
        self.tree.column('Item', width=150)
        self.tree.column('Organization', width=120)
        self.tree.column('Borrower', width=120)
        self.tree.column('Quantity', width=70, anchor='center')
        self.tree.column('Borrowed At', width=140)
        self.tree.column('Returned At', width=140)
        self.tree.column('Notes', width=200)

        self.tree.pack(fill='both', expand=True)

        # Apply styling
        style = ttk.Style()
        style.configure('Treeview',
                       background=TREEVIEW_COLORS['background'],
                       fieldbackground=TREEVIEW_COLORS['fieldbackground'],
                       foreground=TREEVIEW_COLORS['foreground'])
        style.map('Treeview', background=[('selected', TREEVIEW_COLORS['selected_bg'])])

        # Statistics label
        self.stats_label = tk.Label(self, text="", **LABEL_STYLE)
        self.stats_label.pack(pady=SPACING['sm'])

    def refresh_logs(self):
        """Refresh activity logs"""
        # Clear existing
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Load logs based on filter
        filter_type = self.filter_var.get()

        if filter_type == "active":
            logs = self.db_manager.get_active_borrows()
        else:
            logs = self.db_manager.get_all_borrow_logs()

        # Apply returned filter if needed
        if filter_type == "returned":
            logs = [log for log in logs if log['returned_at'] is not None]

        # Display logs
        for log in logs:
            self.tree.insert('', 'end', values=(
                log['id'],
                log['item_name'],
                log['org_name'],
                log['borrower_name'],
                log['quantity'],
                log['borrowed_at'],
                log['returned_at'] or 'Not returned',
                log['notes'] or ''
            ))

        # Update statistics
        total = len(logs)
        active = len([log for log in logs if log['returned_at'] is None])
        returned = total - active
        self.stats_label.config(text=f"Total Logs: {total} | Active: {active} | Returned: {returned}")

    def search_logs(self):
        """Search logs by item, organization, or borrower"""
        search_term = self.search_var.get()

        # Clear existing
        for item in self.tree.get_children():
            self.tree.delete(item)

        # Search or get all
        if search_term.strip():
            logs = self.db_manager.search_borrow_logs(search_term)
        else:
            # Apply filter
            filter_type = self.filter_var.get()
            if filter_type == "active":
                logs = self.db_manager.get_active_borrows()
            else:
                logs = self.db_manager.get_all_borrow_logs()
                if filter_type == "returned":
                    logs = [log for log in logs if log['returned_at'] is not None]

        # Display results
        for log in logs:
            self.tree.insert('', 'end', values=(
                log['id'],
                log['item_name'],
                log['org_name'],
                log['borrower_name'],
                log['quantity'],
                log['borrowed_at'],
                log['returned_at'] or 'Not returned',
                log['notes'] or ''
            ))

        # Update statistics
        total = len(logs)
        active = len([log for log in logs if log['returned_at'] is None])
        returned = total - active
        self.stats_label.config(text=f"Total Logs: {total} | Active: {active} | Returned: {returned}")
