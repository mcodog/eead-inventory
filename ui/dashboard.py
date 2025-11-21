"""
Dashboard view for EAAD Inventory System
Displays summary statistics, currently borrowed items, and recent activity
"""

import tkinter as tk
from tkinter import ttk
from .styles import *


class DashboardView(tk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent, bg=COLORS['bg_primary'])
        self.db_manager = db_manager
        self.setup_ui()

    def setup_ui(self):
        """Setup the dashboard UI"""
        # Main scrollable container
        canvas = tk.Canvas(self, bg=COLORS['bg_primary'])
        scrollbar = ttk.Scrollbar(self, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=COLORS['bg_primary'])

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Title
        title = tk.Label(scrollable_frame, text="Dashboard", bg=COLORS['bg_primary'],
                        fg=COLORS['text_primary'], font=FONTS['heading'])
        title.pack(pady=(SPACING['lg'], SPACING['md']))

        # Stats container (4 cards in a row)
        stats_container = tk.Frame(scrollable_frame, bg=COLORS['bg_primary'])
        stats_container.pack(pady=SPACING['md'], padx=SPACING['lg'], fill='x')

        # Create stat cards
        self.stat_cards = {}
        stats = [
            ('Total Items', 'total_items', COLORS['pastel_blue']),
            ('Total Quantity', 'total_quantity', COLORS['pastel_green']),
            ('Active Borrows', 'active_borrows', COLORS['pastel_yellow']),
            ('Borrowed Quantity', 'borrowed_quantity', COLORS['pastel_pink']),
        ]

        # Arrange in 1 row, 4 columns
        for idx, (label, key, color) in enumerate(stats):
            card = self.create_stat_card(stats_container, label, key, color)
            card.grid(row=0, column=idx, padx=SPACING['sm'], pady=SPACING['sm'], sticky='nsew')
            self.stat_cards[key] = card

        # Configure grid weights
        for i in range(4):
            stats_container.grid_columnconfigure(i, weight=1)

        # Currently Borrowed Items Section
        borrowed_section = tk.Frame(scrollable_frame, bg=COLORS['bg_primary'])
        borrowed_section.pack(fill='both', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(
            borrowed_section,
            text="Currently Borrowed Items",
            bg=COLORS['bg_primary'],
            fg=COLORS['text_primary'],
            font=FONTS['subheading']
        ).pack(anchor='w', pady=(0, SPACING['xs']))

        # Borrowed items table
        borrowed_table_frame = tk.Frame(borrowed_section, bg=COLORS['bg_card'], relief='solid', borderwidth=1)
        borrowed_table_frame.pack(fill='both', expand=True)

        columns = ('Item', 'Borrower', 'Organization', 'Quantity', 'Borrowed Date')
        self.borrowed_tree = ttk.Treeview(
            borrowed_table_frame,
            columns=columns,
            show='headings',
            height=8
        )

        for col in columns:
            self.borrowed_tree.heading(col, text=col)

        self.borrowed_tree.column('Item', width=200)
        self.borrowed_tree.column('Borrower', width=150)
        self.borrowed_tree.column('Organization', width=150)
        self.borrowed_tree.column('Quantity', width=80, anchor='center')
        self.borrowed_tree.column('Borrowed Date', width=150)

        # Scrollbar for borrowed items
        borrowed_scroll = ttk.Scrollbar(borrowed_table_frame, orient="vertical", command=self.borrowed_tree.yview)
        self.borrowed_tree.configure(yscrollcommand=borrowed_scroll.set)
        self.borrowed_tree.pack(side='left', fill='both', expand=True)
        borrowed_scroll.pack(side='right', fill='y')

        # Recent Activity Section
        activity_section = tk.Frame(scrollable_frame, bg=COLORS['bg_primary'])
        activity_section.pack(fill='both', padx=SPACING['lg'], pady=SPACING['md'])

        tk.Label(
            activity_section,
            text="Recent Activity",
            bg=COLORS['bg_primary'],
            fg=COLORS['text_primary'],
            font=FONTS['subheading']
        ).pack(anchor='w', pady=(0, SPACING['xs']))

        # Activity feed frame
        self.activity_frame = tk.Frame(activity_section, bg=COLORS['bg_card'], relief='solid', borderwidth=1)
        self.activity_frame.pack(fill='both', expand=True)

        # Refresh button
        refresh_btn = tk.Button(
            scrollable_frame,
            text="Refresh Dashboard",
            command=self.refresh_stats,
            **BUTTON_STYLE
        )
        refresh_btn.pack(pady=SPACING['lg'])

        # Pack canvas and scrollbar
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Initial load
        self.refresh_stats()

    def create_stat_card(self, parent, label_text, key, bg_color):
        """Create a statistics card"""
        card = tk.Frame(parent, bg=bg_color, relief='raised', borderwidth=2, height=120)
        card.pack_propagate(False)

        # Label
        label = tk.Label(
            card,
            text=label_text,
            bg=bg_color,
            fg=COLORS['text_primary'],
            font=FONTS['normal']
        )
        label.pack(pady=(SPACING['md'], SPACING['xs']))

        # Value
        value_label = tk.Label(
            card,
            text="0",
            bg=bg_color,
            fg=COLORS['text_primary'],
            font=('Segoe UI', 28, 'bold')
        )
        value_label.pack(pady=(0, SPACING['md']))

        # Store reference to value label for updates
        card.value_label = value_label

        return card

    def refresh_stats(self):
        """Refresh dashboard statistics and data"""
        # Update stat cards
        stats = self.db_manager.get_dashboard_stats()
        for key, card in self.stat_cards.items():
            if key in stats:
                card.value_label.config(text=str(stats[key]))

        # Update currently borrowed items
        self.refresh_borrowed_items()

        # Update recent activity
        self.refresh_recent_activity()

    def refresh_borrowed_items(self):
        """Refresh currently borrowed items table"""
        # Clear existing
        for item in self.borrowed_tree.get_children():
            self.borrowed_tree.delete(item)

        # Load active borrows (limit to 10 most recent)
        borrows = self.db_manager.get_active_borrows()
        for borrow in borrows[:10]:
            self.borrowed_tree.insert('', 'end', values=(
                borrow['item_name'],
                borrow['borrower_name'],
                borrow['org_name'],
                borrow['quantity'],
                borrow['borrowed_at']
            ))

    def refresh_recent_activity(self):
        """Refresh recent activity feed"""
        # Clear existing
        for widget in self.activity_frame.winfo_children():
            widget.destroy()

        # Get recent logs (last 15)
        logs = self.db_manager.get_all_borrow_logs()[:15]

        if not logs:
            tk.Label(
                self.activity_frame,
                text="No recent activity",
                bg=COLORS['bg_card'],
                fg=COLORS['text_light'],
                font=FONTS['normal']
            ).pack(pady=SPACING['lg'])
            return

        # Create activity items
        for log in logs:
            self.create_activity_item(self.activity_frame, log)

    def create_activity_item(self, parent, log):
        """Create a single activity item"""
        item_frame = tk.Frame(parent, bg=COLORS['bg_card'])
        item_frame.pack(fill='x', padx=SPACING['md'], pady=SPACING['xs'])

        # Icon and color based on action
        if log['returned_at']:
            icon = "✓"
            action_color = COLORS['accent_success']
            action_text = "Returned"
        else:
            icon = "→"
            action_color = COLORS['accent_blue']
            action_text = "Borrowed"

        # Icon
        tk.Label(
            item_frame,
            text=icon,
            bg=COLORS['bg_card'],
            fg=action_color,
            font=('Segoe UI', 16, 'bold'),
            width=2
        ).pack(side='left')

        # Content
        content_frame = tk.Frame(item_frame, bg=COLORS['bg_card'])
        content_frame.pack(side='left', fill='x', expand=True, padx=SPACING['xs'])

        # Main text
        main_text = f"{action_text}: {log['item_name']} ({log['quantity']} qty)"
        tk.Label(
            content_frame,
            text=main_text,
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            font=FONTS['normal'],
            anchor='w'
        ).pack(fill='x')

        # Sub text
        sub_text = f"{log['org_name']} - {log['borrower_name']} - {log['borrowed_at']}"
        tk.Label(
            content_frame,
            text=sub_text,
            bg=COLORS['bg_card'],
            fg=COLORS['text_light'],
            font=FONTS['small'],
            anchor='w'
        ).pack(fill='x')

        # Separator
        ttk.Separator(parent, orient='horizontal').pack(fill='x', padx=SPACING['md'])
