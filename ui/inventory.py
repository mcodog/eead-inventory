"""
Inventory management view for EAAD Inventory System
Add, edit, delete, and view inventory items
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from .styles import *
from utils.validators import validate_positive_integer, validate_not_empty
from utils.image_utils import get_photo_image
from PIL import Image, ImageTk
import os


class InventoryView(tk.Frame):
    def __init__(self, parent, db_manager):
        super().__init__(parent, **FRAME_STYLE)
        self.db_manager = db_manager
        self.view_mode = "list"  # "list" or "card"
        self.setup_ui()
        self.refresh_items()

    def setup_ui(self):
        """Setup the inventory UI"""
        # Header with title and buttons
        header = tk.Frame(self, **FRAME_STYLE)
        header.pack(fill='x', padx=SPACING['lg'], pady=SPACING['md'])

        title = tk.Label(header, text="Inventory Management", **LABEL_HEADING)
        title.pack(side='left')

        # Action buttons
        btn_frame = tk.Frame(header, **FRAME_STYLE)
        btn_frame.pack(side='right')

        tk.Button(btn_frame, text="Add Item", command=self.add_item_dialog, **BUTTON_SUCCESS).pack(side='left', padx=SPACING['xs'])
        tk.Button(btn_frame, text="Edit Item", command=self.edit_item_dialog, **BUTTON_STYLE).pack(side='left', padx=SPACING['xs'])
        tk.Button(btn_frame, text="Delete Item", command=self.delete_item, **BUTTON_DANGER).pack(side='left', padx=SPACING['xs'])
        tk.Button(btn_frame, text="View Details", command=self.view_item_details, **BUTTON_STYLE).pack(side='left', padx=SPACING['xs'])

        # View toggle
        self.toggle_btn = tk.Button(btn_frame, text="Card View", command=self.toggle_view, **BUTTON_STYLE)
        self.toggle_btn.pack(side='left', padx=SPACING['xs'])

        # Search bar
        search_frame = tk.Frame(self, **FRAME_STYLE)
        search_frame.pack(fill='x', padx=SPACING['lg'], pady=SPACING['sm'])

        tk.Label(search_frame, text="Search:", **LABEL_STYLE).pack(side='left', padx=(0, SPACING['xs']))
        self.search_var = tk.StringVar()
        self.search_var.trace('w', lambda *args: self.search_items())
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, **ENTRY_STYLE, width=40)
        search_entry.pack(side='left', padx=SPACING['xs'])

        tk.Button(search_frame, text="Clear", command=lambda: self.search_var.set(""), **BUTTON_STYLE).pack(side='left', padx=SPACING['xs'])

        # Content container (holds either list or card view)
        self.content_container = tk.Frame(self, **FRAME_STYLE)
        self.content_container.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['sm'])

        # Items table (list view)
        self.list_frame = tk.Frame(self.content_container, **FRAME_STYLE)
        self.list_frame.pack(fill='both', expand=True)

        # Scrollbars
        y_scrollbar = ttk.Scrollbar(self.list_frame)
        y_scrollbar.pack(side='right', fill='y')

        x_scrollbar = ttk.Scrollbar(self.list_frame, orient='horizontal')
        x_scrollbar.pack(side='bottom', fill='x')

        # Treeview
        columns = ('ID', 'Name', 'Category', 'Quantity', 'Description')
        self.tree = ttk.Treeview(
            self.list_frame,
            columns=columns,
            show='headings',
            yscrollcommand=y_scrollbar.set,
            xscrollcommand=x_scrollbar.set
        )

        # Configure scrollbars
        y_scrollbar.config(command=self.tree.yview)
        x_scrollbar.config(command=self.tree.xview)

        # Define columns
        self.tree.heading('ID', text='ID')
        self.tree.heading('Name', text='Name')
        self.tree.heading('Category', text='Category')
        self.tree.heading('Quantity', text='Quantity')
        self.tree.heading('Description', text='Description')

        self.tree.column('ID', width=50, anchor='center')
        self.tree.column('Name', width=200)
        self.tree.column('Category', width=150)
        self.tree.column('Quantity', width=80, anchor='center')
        self.tree.column('Description', width=300)

        self.tree.pack(fill='both', expand=True)

        # Apply treeview styling
        style = ttk.Style()
        style.configure('Treeview',
                       background=TREEVIEW_COLORS['background'],
                       fieldbackground=TREEVIEW_COLORS['fieldbackground'],
                       foreground=TREEVIEW_COLORS['foreground'])
        style.map('Treeview', background=[('selected', TREEVIEW_COLORS['selected_bg'])])

        # Card view frame (initially hidden)
        self.card_frame = None

    def toggle_view(self):
        """Toggle between list and card view"""
        if self.view_mode == "list":
            self.view_mode = "card"
            self.toggle_btn.config(text="List View")
            self.list_frame.pack_forget()
            self.show_card_view()
        else:
            self.view_mode = "list"
            self.toggle_btn.config(text="Card View")
            if self.card_frame:
                self.card_frame.pack_forget()
            self.list_frame.pack(fill='both', expand=True)

    def show_card_view(self):
        """Display items in card view"""
        if self.card_frame:
            self.card_frame.destroy()

        # Create scrollable card frame
        self.card_frame = tk.Frame(self.content_container, **FRAME_STYLE)
        self.card_frame.pack(fill='both', expand=True)

        canvas = tk.Canvas(self.card_frame, bg=COLORS['bg_primary'])
        scrollbar = ttk.Scrollbar(self.card_frame, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, **FRAME_STYLE)

        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)

        # Get items
        search_term = self.search_var.get()
        if search_term.strip():
            items = self.db_manager.search_items(search_term)
        else:
            items = self.db_manager.get_all_items()

        # Create cards in grid
        cards_per_row = 4
        for idx, item in enumerate(items):
            row = idx // cards_per_row
            col = idx % cards_per_row
            card = self.create_item_card(scrollable_frame, item)
            card.grid(row=row, column=col, padx=SPACING['md'], pady=SPACING['md'], sticky='nsew')

        # Configure grid weights
        for i in range(cards_per_row):
            scrollable_frame.grid_columnconfigure(i, weight=1)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

    def create_item_card(self, parent, item):
        """Create a single item card"""
        card = tk.Frame(parent, bg=COLORS['bg_card'], relief='raised', borderwidth=2, width=250, height=320)
        card.pack_propagate(False)

        # Image
        try:
            photo = get_photo_image(item['image_path'], size=(200, 200))
            img_label = tk.Label(card, image=photo, bg=COLORS['bg_card'])
            img_label.image = photo  # Keep reference
            img_label.pack(pady=SPACING['sm'])
        except Exception as e:
            print(f"Error loading image for item {item['id']}: {e}")

        # Name
        tk.Label(
            card,
            text=item['name'],
            bg=COLORS['bg_card'],
            fg=COLORS['text_primary'],
            font=FONTS['subheading'],
            wraplength=220
        ).pack(pady=SPACING['xs'])

        # Category and quantity
        info_text = f"{item['category'] or 'No category'} | Qty: {item['quantity']}"
        tk.Label(
            card,
            text=info_text,
            bg=COLORS['bg_card'],
            fg=COLORS['text_secondary'],
            font=FONTS['small']
        ).pack()

        # Store item ID for actions
        card.item_id = item['id']

        # Bind click to view details
        card.bind('<Button-1>', lambda e: self.view_item_by_id(item['id']))
        for child in card.winfo_children():
            child.bind('<Button-1>', lambda e: self.view_item_by_id(item['id']))

        return card

    def view_item_by_id(self, item_id):
        """View item details by ID"""
        item = self.db_manager.get_item(item_id)
        if item:
            ItemDetailsDialog(self, self.db_manager, item)

    def refresh_items(self):
        """Refresh the items list or card view"""
        if self.view_mode == "card":
            self.show_card_view()
        else:
            # Clear existing items in tree
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Load items from database
            items = self.db_manager.get_all_items()
            for item in items:
                self.tree.insert('', 'end', values=(
                    item['id'],
                    item['name'],
                    item['category'] or '',
                    item['quantity'],
                    item['description'] or ''
                ))

    def search_items(self):
        """Search items by name or category"""
        if self.view_mode == "card":
            self.show_card_view()  # Card view handles its own search
        else:
            search_term = self.search_var.get()

            # Clear existing items
            for item in self.tree.get_children():
                self.tree.delete(item)

            # Search or get all
            if search_term.strip():
                items = self.db_manager.search_items(search_term)
            else:
                items = self.db_manager.get_all_items()

            # Display results
            for item in items:
                self.tree.insert('', 'end', values=(
                    item['id'],
                    item['name'],
                    item['category'] or '',
                    item['quantity'],
                    item['description'] or ''
                ))

    def add_item_dialog(self):
        """Open dialog to add a new item"""
        dialog = ItemDialog(self, self.db_manager, title="Add Item")
        self.wait_window(dialog)
        self.refresh_items()

    def edit_item_dialog(self):
        """Open dialog to edit selected item"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item to edit")
            return

        item_id = self.tree.item(selection[0])['values'][0]
        item = self.db_manager.get_item(item_id)

        if item:
            dialog = ItemDialog(self, self.db_manager, title="Edit Item", item=item)
            self.wait_window(dialog)
            self.refresh_items()

    def delete_item(self):
        """Delete selected item"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item to delete")
            return

        item_id = self.tree.item(selection[0])['values'][0]
        item_name = self.tree.item(selection[0])['values'][1]

        if messagebox.askyesno("Confirm Delete", f"Are you sure you want to delete '{item_name}'?\n\nThis will also delete all borrow records for this item."):
            self.db_manager.delete_item(item_id)
            messagebox.showinfo("Success", "Item deleted successfully")
            self.refresh_items()

    def view_item_details(self):
        """View detailed information about selected item"""
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select an item to view")
            return

        item_id = self.tree.item(selection[0])['values'][0]
        item = self.db_manager.get_item(item_id)

        if item:
            ItemDetailsDialog(self, self.db_manager, item)


class ItemDialog(tk.Toplevel):
    """Dialog for adding/editing items"""

    def __init__(self, parent, db_manager, title="Item", item=None):
        super().__init__(parent)
        self.db_manager = db_manager
        self.item = item
        self.image_path = item['image_path'] if item else ""

        self.title(title)
        self.geometry("500x550")
        self.configure(bg=COLORS['bg_primary'])
        self.resizable(False, False)

        # Make dialog modal
        self.transient(parent)
        self.grab_set()

        self.setup_ui()

        # Populate if editing
        if self.item:
            self.populate_fields()

    def setup_ui(self):
        """Setup dialog UI"""
        # Main container
        container = tk.Frame(self, **FRAME_STYLE)
        container.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['lg'])

        # Name
        tk.Label(container, text="Item Name *", **LABEL_STYLE).grid(row=0, column=0, sticky='w', pady=SPACING['xs'])
        self.name_var = tk.StringVar()
        tk.Entry(container, textvariable=self.name_var, **ENTRY_STYLE, width=40).grid(row=0, column=1, pady=SPACING['xs'])

        # Category
        tk.Label(container, text="Category", **LABEL_STYLE).grid(row=1, column=0, sticky='w', pady=SPACING['xs'])
        self.category_var = tk.StringVar()
        tk.Entry(container, textvariable=self.category_var, **ENTRY_STYLE, width=40).grid(row=1, column=1, pady=SPACING['xs'])

        # Quantity
        tk.Label(container, text="Quantity *", **LABEL_STYLE).grid(row=2, column=0, sticky='w', pady=SPACING['xs'])
        self.quantity_var = tk.StringVar()
        tk.Entry(container, textvariable=self.quantity_var, **ENTRY_STYLE, width=40).grid(row=2, column=1, pady=SPACING['xs'])

        # Description
        tk.Label(container, text="Description", **LABEL_STYLE).grid(row=3, column=0, sticky='nw', pady=SPACING['xs'])
        self.description_text = tk.Text(container, width=30, height=5, **ENTRY_STYLE)
        self.description_text.grid(row=3, column=1, pady=SPACING['xs'])

        # Image
        tk.Label(container, text="Image", **LABEL_STYLE).grid(row=4, column=0, sticky='w', pady=SPACING['xs'])
        image_frame = tk.Frame(container, **FRAME_STYLE)
        image_frame.grid(row=4, column=1, pady=SPACING['xs'])

        self.image_path_label = tk.Label(image_frame, text="No image selected", **LABEL_STYLE)
        self.image_path_label.pack(side='left')

        tk.Button(image_frame, text="Browse", command=self.browse_image, **BUTTON_STYLE).pack(side='left', padx=SPACING['xs'])
        tk.Button(image_frame, text="Clear", command=self.clear_image, **BUTTON_STYLE).pack(side='left', padx=SPACING['xs'])

        # Buttons
        btn_frame = tk.Frame(container, **FRAME_STYLE)
        btn_frame.grid(row=5, column=0, columnspan=2, pady=SPACING['lg'])

        tk.Button(btn_frame, text="Save", command=self.save, **BUTTON_SUCCESS).pack(side='left', padx=SPACING['xs'])
        tk.Button(btn_frame, text="Cancel", command=self.destroy, **BUTTON_STYLE).pack(side='left', padx=SPACING['xs'])

    def populate_fields(self):
        """Populate fields when editing"""
        self.name_var.set(self.item['name'])
        self.category_var.set(self.item['category'] or '')
        self.quantity_var.set(str(self.item['quantity']))
        self.description_text.insert('1.0', self.item['description'] or '')

        if self.item['image_path']:
            self.image_path = self.item['image_path']
            self.image_path_label.config(text=os.path.basename(self.image_path))

    def browse_image(self):
        """Browse for image file"""
        file_path = filedialog.askopenfilename(
            title="Select Image",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.gif *.bmp"), ("All files", "*.*")]
        )
        if file_path:
            self.image_path = file_path
            self.image_path_label.config(text=os.path.basename(file_path))

    def clear_image(self):
        """Clear selected image"""
        self.image_path = ""
        self.image_path_label.config(text="No image selected")

    def save(self):
        """Save the item"""
        # Validate name
        is_valid, msg = validate_not_empty(self.name_var.get(), "Item name")
        if not is_valid:
            messagebox.showerror("Validation Error", msg)
            return

        # Validate quantity
        is_valid, msg, quantity = validate_positive_integer(self.quantity_var.get(), "Quantity")
        if not is_valid:
            messagebox.showerror("Validation Error", msg)
            return

        # Get values
        name = self.name_var.get().strip()
        category = self.category_var.get().strip()
        description = self.description_text.get('1.0', 'end-1c').strip()

        try:
            if self.item:
                # Update existing item
                self.db_manager.update_item(
                    self.item['id'], name, category, quantity, description, self.image_path
                )
                messagebox.showinfo("Success", "Item updated successfully")
            else:
                # Add new item
                self.db_manager.add_item(name, category, quantity, description, self.image_path)
                messagebox.showinfo("Success", "Item added successfully")

            self.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to save item: {str(e)}")


class ItemDetailsDialog(tk.Toplevel):
    """Dialog for viewing item details"""

    def __init__(self, parent, db_manager, item):
        super().__init__(parent)
        self.db_manager = db_manager
        self.item = item

        self.title(f"Item Details - {item['name']}")
        self.geometry("600x700")
        self.configure(bg=COLORS['bg_primary'])

        # Make dialog modal
        self.transient(parent)
        self.grab_set()

        self.setup_ui()

    def setup_ui(self):
        """Setup dialog UI"""
        container = tk.Frame(self, **FRAME_STYLE)
        container.pack(fill='both', expand=True, padx=SPACING['lg'], pady=SPACING['lg'])

        # Title
        tk.Label(container, text=self.item['name'], **LABEL_HEADING).pack(pady=SPACING['md'])

        # Details frame
        details = tk.Frame(container, **CARD_STYLE)
        details.pack(fill='both', padx=SPACING['md'], pady=SPACING['sm'])

        row = 0
        for label, key in [
            ("ID:", 'id'),
            ("Category:", 'category'),
            ("Quantity:", 'quantity'),
            ("Description:", 'description'),
            ("Created:", 'created_at')
        ]:
            tk.Label(details, text=label, **{**LABEL_STYLE, 'bg': COLORS['bg_card'], 'font': FONTS['subheading']}).grid(
                row=row, column=0, sticky='nw', padx=SPACING['md'], pady=SPACING['xs']
            )
            value = str(self.item[key] or 'N/A')
            tk.Label(details, text=value, **{**LABEL_STYLE, 'bg': COLORS['bg_card']}, wraplength=400, justify='left').grid(
                row=row, column=1, sticky='w', padx=SPACING['md'], pady=SPACING['xs']
            )
            row += 1

        # Image
        if self.item['image_path'] and os.path.exists(self.item['image_path']):
            try:
                image = Image.open(self.item['image_path'])
                image.thumbnail((300, 300))
                photo = ImageTk.PhotoImage(image)

                img_label = tk.Label(container, image=photo, bg=COLORS['bg_primary'])
                img_label.image = photo  # Keep reference
                img_label.pack(pady=SPACING['md'])
            except Exception as e:
                tk.Label(container, text=f"Error loading image: {str(e)}", **LABEL_STYLE).pack(pady=SPACING['md'])

        # Borrow history
        tk.Label(container, text="Borrow History", **LABEL_SUBHEADING).pack(pady=(SPACING['lg'], SPACING['xs']))

        history_frame = tk.Frame(container, **FRAME_STYLE)
        history_frame.pack(fill='both', expand=True, pady=SPACING['sm'])

        # Scrollbar
        scrollbar = ttk.Scrollbar(history_frame)
        scrollbar.pack(side='right', fill='y')

        # Treeview for history
        columns = ('Organization', 'Borrower', 'Quantity', 'Borrowed', 'Returned')
        tree = ttk.Treeview(history_frame, columns=columns, show='headings', yscrollcommand=scrollbar.set, height=8)
        scrollbar.config(command=tree.yview)

        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)

        tree.pack(fill='both', expand=True)

        # Load history
        history = self.db_manager.get_item_borrow_history(self.item['id'])
        for record in history:
            tree.insert('', 'end', values=(
                record['org_name'],
                record['borrower_name'],
                record['quantity'],
                record['borrowed_at'],
                record['returned_at'] or 'Not returned'
            ))

        # Close button
        tk.Button(container, text="Close", command=self.destroy, **BUTTON_STYLE).pack(pady=SPACING['md'])
