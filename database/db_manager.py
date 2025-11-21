"""
Database manager for EAAD Inventory System
Handles all database operations using SQLite
"""

import sqlite3
from datetime import datetime
from typing import List, Dict, Optional, Tuple
from .models import CREATE_TABLES_SQL
from .auth import hash_password, verify_password


class DatabaseManager:
    def __init__(self, db_path: str = "eaad_inventory.db"):
        self.db_path = db_path
        self.conn = None
        self.initialize_database()

    def initialize_database(self):
        """Create database tables if they don't exist"""
        conn = self.get_connection()
        conn.executescript(CREATE_TABLES_SQL)
        conn.commit()

    def get_connection(self) -> sqlite3.Connection:
        """Get database connection with foreign key support"""
        if self.conn is None:
            self.conn = sqlite3.connect(self.db_path)
            self.conn.execute("PRAGMA foreign_keys = ON")
            self.conn.row_factory = sqlite3.Row
        return self.conn

    def close(self):
        """Close database connection"""
        if self.conn:
            self.conn.close()
            self.conn = None

    # ==================== ITEMS OPERATIONS ====================

    def add_item(self, name: str, category: str, quantity: int,
                 description: str = "", image_path: str = "") -> int:
        """Add a new inventory item"""
        conn = self.get_connection()
        cursor = conn.execute(
            """INSERT INTO items (name, category, quantity, description, image_path)
               VALUES (?, ?, ?, ?, ?)""",
            (name, category, quantity, description, image_path)
        )
        conn.commit()
        return cursor.lastrowid

    def get_item(self, item_id: int) -> Optional[Dict]:
        """Get a single item by ID"""
        conn = self.get_connection()
        cursor = conn.execute("SELECT * FROM items WHERE id = ?", (item_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_all_items(self) -> List[Dict]:
        """Get all inventory items"""
        conn = self.get_connection()
        cursor = conn.execute("SELECT * FROM items ORDER BY name")
        return [dict(row) for row in cursor.fetchall()]

    def update_item(self, item_id: int, name: str, category: str,
                    quantity: int, description: str = "", image_path: str = ""):
        """Update an existing item"""
        conn = self.get_connection()
        conn.execute(
            """UPDATE items
               SET name = ?, category = ?, quantity = ?, description = ?, image_path = ?
               WHERE id = ?""",
            (name, category, quantity, description, image_path, item_id)
        )
        conn.commit()

    def delete_item(self, item_id: int):
        """Delete an item (will cascade delete borrow logs)"""
        conn = self.get_connection()
        conn.execute("DELETE FROM items WHERE id = ?", (item_id,))
        conn.commit()

    def update_item_quantity(self, item_id: int, new_quantity: int):
        """Update item quantity"""
        conn = self.get_connection()
        conn.execute("UPDATE items SET quantity = ? WHERE id = ?", (new_quantity, item_id))
        conn.commit()

    def search_items(self, search_term: str) -> List[Dict]:
        """Search items by name or category"""
        conn = self.get_connection()
        search_pattern = f"%{search_term}%"
        cursor = conn.execute(
            """SELECT * FROM items
               WHERE name LIKE ? OR category LIKE ?
               ORDER BY name""",
            (search_pattern, search_pattern)
        )
        return [dict(row) for row in cursor.fetchall()]

    # ==================== ORGANIZATIONS OPERATIONS ====================

    def add_organization(self, name: str, identifier: str) -> int:
        """Add a new organization"""
        conn = self.get_connection()
        cursor = conn.execute(
            "INSERT INTO organizations (name, identifier) VALUES (?, ?)",
            (name, identifier)
        )
        conn.commit()
        return cursor.lastrowid

    def get_organization(self, org_id: int) -> Optional[Dict]:
        """Get a single organization by ID"""
        conn = self.get_connection()
        cursor = conn.execute("SELECT * FROM organizations WHERE id = ?", (org_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_all_organizations(self) -> List[Dict]:
        """Get all organizations"""
        conn = self.get_connection()
        cursor = conn.execute("SELECT * FROM organizations ORDER BY name")
        return [dict(row) for row in cursor.fetchall()]

    def update_organization(self, org_id: int, name: str, identifier: str):
        """Update an organization"""
        conn = self.get_connection()
        conn.execute(
            "UPDATE organizations SET name = ?, identifier = ? WHERE id = ?",
            (name, identifier, org_id)
        )
        conn.commit()

    def delete_organization(self, org_id: int):
        """Delete an organization"""
        conn = self.get_connection()
        conn.execute("DELETE FROM organizations WHERE id = ?", (org_id,))
        conn.commit()

    # ==================== BORROW LOGS OPERATIONS ====================

    def create_borrow_record(self, item_id: int, org_id: int,
                            borrower_name: str, quantity: int) -> Tuple[bool, str, Optional[int]]:
        """
        Create a borrow record and update item quantity
        Returns: (success, message, log_id)
        """
        conn = self.get_connection()

        # Check if item has sufficient quantity
        item = self.get_item(item_id)
        if not item:
            return False, "Item not found", None

        if item['quantity'] < quantity:
            return False, f"Insufficient quantity. Available: {item['quantity']}", None

        # Create borrow record
        cursor = conn.execute(
            """INSERT INTO borrow_logs (item_id, org_id, borrower_name, quantity)
               VALUES (?, ?, ?, ?)""",
            (item_id, org_id, borrower_name, quantity)
        )
        log_id = cursor.lastrowid

        # Update item quantity
        new_quantity = item['quantity'] - quantity
        self.update_item_quantity(item_id, new_quantity)

        return True, "Borrow record created successfully", log_id

    def return_item(self, log_id: int, notes: str = "") -> Tuple[bool, str]:
        """
        Mark an item as returned and update item quantity
        Returns: (success, message)
        """
        conn = self.get_connection()

        # Get borrow log
        cursor = conn.execute("SELECT * FROM borrow_logs WHERE id = ?", (log_id,))
        log = cursor.fetchone()

        if not log:
            return False, "Borrow record not found"

        if log['returned_at']:
            return False, "Item already returned"

        # Update return timestamp and notes
        conn.execute(
            "UPDATE borrow_logs SET returned_at = CURRENT_TIMESTAMP, notes = ? WHERE id = ?",
            (notes, log_id)
        )

        # Update item quantity
        item = self.get_item(log['item_id'])
        if item:
            new_quantity = item['quantity'] + log['quantity']
            self.update_item_quantity(log['item_id'], new_quantity)

        conn.commit()
        return True, "Item returned successfully"

    def get_active_borrows(self) -> List[Dict]:
        """Get all active (not returned) borrow records"""
        conn = self.get_connection()
        cursor = conn.execute(
            """SELECT bl.*, i.name as item_name, o.name as org_name
               FROM borrow_logs bl
               JOIN items i ON bl.item_id = i.id
               JOIN organizations o ON bl.org_id = o.id
               WHERE bl.returned_at IS NULL
               ORDER BY bl.borrowed_at DESC"""
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_all_borrow_logs(self) -> List[Dict]:
        """Get all borrow logs (active and returned)"""
        conn = self.get_connection()
        cursor = conn.execute(
            """SELECT bl.*, i.name as item_name, o.name as org_name
               FROM borrow_logs bl
               JOIN items i ON bl.item_id = i.id
               JOIN organizations o ON bl.org_id = o.id
               ORDER BY bl.borrowed_at DESC"""
        )
        return [dict(row) for row in cursor.fetchall()]

    def get_item_borrow_history(self, item_id: int) -> List[Dict]:
        """Get borrow history for a specific item"""
        conn = self.get_connection()
        cursor = conn.execute(
            """SELECT bl.*, o.name as org_name
               FROM borrow_logs bl
               JOIN organizations o ON bl.org_id = o.id
               WHERE bl.item_id = ?
               ORDER BY bl.borrowed_at DESC""",
            (item_id,)
        )
        return [dict(row) for row in cursor.fetchall()]

    def search_borrow_logs(self, search_term: str) -> List[Dict]:
        """Search borrow logs by item name, organization, or borrower name"""
        conn = self.get_connection()
        search_pattern = f"%{search_term}%"
        cursor = conn.execute(
            """SELECT bl.*, i.name as item_name, o.name as org_name
               FROM borrow_logs bl
               JOIN items i ON bl.item_id = i.id
               JOIN organizations o ON bl.org_id = o.id
               WHERE i.name LIKE ? OR o.name LIKE ? OR bl.borrower_name LIKE ?
               ORDER BY bl.borrowed_at DESC""",
            (search_pattern, search_pattern, search_pattern)
        )
        return [dict(row) for row in cursor.fetchall()]

    # ==================== STATISTICS ====================

    def get_dashboard_stats(self) -> Dict:
        """Get statistics for dashboard"""
        conn = self.get_connection()

        # Total items count
        total_items = conn.execute("SELECT COUNT(*) FROM items").fetchone()[0]

        # Total quantity of all items
        total_quantity = conn.execute("SELECT SUM(quantity) FROM items").fetchone()[0] or 0

        # Active borrows count
        active_borrows = conn.execute(
            "SELECT COUNT(*) FROM borrow_logs WHERE returned_at IS NULL"
        ).fetchone()[0]

        # Total borrowed quantity (active)
        borrowed_quantity = conn.execute(
            "SELECT SUM(quantity) FROM borrow_logs WHERE returned_at IS NULL"
        ).fetchone()[0] or 0

        return {
            'total_items': total_items,
            'total_quantity': total_quantity,
            'active_borrows': active_borrows,
            'borrowed_quantity': borrowed_quantity,
            'available_quantity': total_quantity
        }

    # ==================== USERS OPERATIONS ====================

    def add_user(self, username: str, password: str, full_name: str, role: str = 'user') -> int:
        """Add a new user with hashed password"""
        conn = self.get_connection()
        hashed_pw = hash_password(password)
        cursor = conn.execute(
            "INSERT INTO users (username, password, full_name, role) VALUES (?, ?, ?, ?)",
            (username, hashed_pw, full_name, role)
        )
        conn.commit()
        return cursor.lastrowid

    def authenticate_user(self, username: str, password: str) -> Optional[Dict]:
        """
        Authenticate a user by username and password
        Returns user dict if successful, None otherwise
        """
        conn = self.get_connection()
        cursor = conn.execute("SELECT * FROM users WHERE username = ?", (username,))
        user = cursor.fetchone()

        if user and verify_password(password, user['password']):
            return dict(user)
        return None

    def get_user(self, user_id: int) -> Optional[Dict]:
        """Get a user by ID"""
        conn = self.get_connection()
        cursor = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_user_by_username(self, username: str) -> Optional[Dict]:
        """Get a user by username"""
        conn = self.get_connection()
        cursor = conn.execute("SELECT * FROM users WHERE username = ?", (username,))
        row = cursor.fetchone()
        return dict(row) if row else None

    def get_all_users(self) -> List[Dict]:
        """Get all users"""
        conn = self.get_connection()
        cursor = conn.execute("SELECT * FROM users ORDER BY full_name")
        return [dict(row) for row in cursor.fetchall()]

    def update_user(self, user_id: int, username: str, full_name: str, role: str, password: str = None):
        """Update a user (optionally update password)"""
        conn = self.get_connection()
        if password:
            hashed_pw = hash_password(password)
            conn.execute(
                "UPDATE users SET username = ?, full_name = ?, role = ?, password = ? WHERE id = ?",
                (username, full_name, role, hashed_pw, user_id)
            )
        else:
            conn.execute(
                "UPDATE users SET username = ?, full_name = ?, role = ? WHERE id = ?",
                (username, full_name, role, user_id)
            )
        conn.commit()

    def delete_user(self, user_id: int):
        """Delete a user"""
        conn = self.get_connection()
        conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
        conn.commit()

    def change_password(self, user_id: int, new_password: str):
        """Change a user's password"""
        conn = self.get_connection()
        hashed_pw = hash_password(new_password)
        conn.execute("UPDATE users SET password = ? WHERE id = ?", (hashed_pw, user_id))
        conn.commit()
