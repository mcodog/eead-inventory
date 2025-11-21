"""
EAAD Inventory Management System
Main application entry point

This application manages inventory for the Electrical and Allied Department (EAAD)
with support for tracking items, borrowing across organizations, and activity logs.
"""

import tkinter as tk
from tkinter import messagebox
from database.db_manager import DatabaseManager
from ui.login import LoginWindow
from ui.main_window import MainWindow


def initialize_default_organizations(db_manager):
    """Initialize default organizations if none exist"""
    orgs = db_manager.get_all_organizations()

    if not orgs:
        # Add default organizations
        default_orgs = [
            ("Electrical and Allied Department", "EAAD"),
            ("Mechanical and Allied Department", "MAAD"),
        ]

        for name, identifier in default_orgs:
            try:
                db_manager.add_organization(name, identifier)
                print(f"Added default organization: {name} ({identifier})")
            except Exception as e:
                print(f"Failed to add organization {name}: {str(e)}")


def initialize_default_users(db_manager):
    """Initialize default users if none exist"""
    users = db_manager.get_all_users()

    if not users:
        # Add default users
        default_users = [
            ("admin", "admin123", "Admin User", "admin"),
            ("user01", "pass01", "Juan Dela Cruz", "user"),
            ("user02", "pass02", "Maria Santos", "user"),
            ("user03", "pass03", "Pedro Reyes", "user"),
            ("user04", "pass04", "Ana Garcia", "user"),
            ("user05", "pass05", "Jose Mendoza", "user"),
            ("user06", "pass06", "Isabel Torres", "user"),
            ("user07", "pass07", "Miguel Rivera", "user"),
            ("user08", "pass08", "Carmen Flores", "user"),
            ("user09", "pass09", "Ricardo Cruz", "user"),
            ("user10", "pass10", "Sofia Ramos", "user"),
        ]

        for username, password, full_name, role in default_users:
            try:
                db_manager.add_user(username, password, full_name, role)
                print(f"Added default user: {username} ({full_name}) - {role}")
            except Exception as e:
                print(f"Failed to add user {username}: {str(e)}")


def main():
    """Main application entry point"""
    try:
        # Initialize database
        db_manager = DatabaseManager("eaad_inventory.db")
        print("Database initialized successfully")

        # Initialize default organizations and users
        initialize_default_organizations(db_manager)
        initialize_default_users(db_manager)

        # Show login screen
        login = LoginWindow(db_manager)
        login.mainloop()

        # Check if user authenticated
        if login.authenticated_user:
            # Create and run main window with authenticated user
            app = MainWindow(db_manager, login.authenticated_user)
            app.mainloop()
        else:
            print("Login cancelled")

        # Close database connection on exit
        db_manager.close()
        print("Application closed")

    except Exception as e:
        messagebox.showerror(
            "Application Error",
            f"Failed to start application:\n{str(e)}"
        )
        print(f"Error: {str(e)}")


if __name__ == "__main__":
    main()
