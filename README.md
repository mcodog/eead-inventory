# EAAD Inventory Management System

A comprehensive desktop application for managing equipment inventory for the Electrical and Allied Department (EAAD) with user authentication, cross-departmental borrowing tracking, and activity logs.

## 🔐 Login Credentials

### Administrator Account
- **Username**: `admin`
- **Password**: `admin123`
- **Access**: Full system access including user management and organization management

### Regular User Accounts
All regular users have access to dashboard, inventory, borrow/return, and activity logs.

| Username | Password | Full Name |
|----------|----------|-----------|
| user01   | pass01   | Juan Dela Cruz |
| user02   | pass02   | Maria Santos |
| user03   | pass03   | Pedro Reyes |
| user04   | pass04   | Ana Garcia |
| user05   | pass05   | Jose Mendoza |
| user06   | pass06   | Isabel Torres |
| user07   | pass07   | Miguel Rivera |
| user08   | pass08   | Carmen Flores |
| user09   | pass09   | Ricardo Cruz |
| user10   | pass10   | Sofia Ramos |

## ✨ Features

### 🔒 User Authentication & Authorization
- **Secure Login System**: SHA-256 password hashing
- **Role-Based Access Control**:
  - **Admin**: Full access to all features including user and organization management
  - **User**: Access to inventory, borrowing, and activity tracking
- **Session Management**: Track logged-in user throughout the application

### 📊 Enhanced Dashboard
- **Statistics Cards**: Total items, total quantity, active borrows, borrowed quantity
- **Currently Borrowed Items**: Real-time table showing who has what items
- **Recent Activity Feed**: Timeline of recent borrow/return activities with visual indicators
- **Scrollable Interface**: Clean layout with all information accessible

### 📦 Inventory Management
- **Dual View Modes**:
  - **List View**: Traditional table with sortable columns
  - **Card View**: Visual grid layout with item images
- **CRUD Operations**: Add, edit, delete, and view inventory items
- **Image Support**: Optional image upload with graceful fallback to placeholder
- **Search & Filter**: Quick item lookup by name or category
- **Item Details**: Comprehensive view with image, description, and borrow history

### 🔄 Borrow & Return System
- **Smart Borrowing**:
  - Select items from dropdown
  - Real-time available quantity display
  - Organization selection
  - Quantity validation (prevents over-borrowing)
- **Easy Returns**:
  - View borrowed item details
  - Optional condition notes
  - Automatic quantity restoration

### 🏢 Organization Management (Admin Only)
- Add and manage organizations
- Track cross-departmental borrowing
- Pre-configured: EAAD and MAAD departments

### 👥 User Management (Admin Only)
- Add, edit, and delete user accounts
- Assign roles (Admin/User)
- Change passwords
- Self-deletion prevention

### 📋 Activity Logs
- Complete audit trail of all transactions
- Filter by status (All, Active, Returned)
- Search by item, organization, or borrower
- Detailed timestamp tracking

## Tech Stack

- **Language**: Python 3.12+
- **UI Framework**: Tkinter with ttk styling
- **Database**: SQLite with foreign key constraints
- **Image Handling**: Pillow (PIL)
- **Security**: SHA-256 password hashing
- **Design**: Pastel color theme for comfortable viewing

## Installation

1. **Ensure Python 3.12+ is installed**

2. **Clone or download this repository**

3. **Activate the virtual environment**:
   ```bash
   venv\Scripts\activate
   ```

4. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

   Dependencies:
   - Pillow >= 10.0.0

## Running the Application

Simply run:
```bash
python main.py
```

The application will:
1. Create the SQLite database on first run
2. Initialize default users and organizations
3. Display the login screen
4. Launch the main window after successful authentication

## Project Structure

```
EEADInventory/
├── main.py                    # Application entry point
├── requirements.txt           # Dependencies (Pillow)
├── eaad_inventory.db         # SQLite database (created on first run)
├── database/
│   ├── __init__.py
│   ├── models.py             # Database schema definitions
│   ├── db_manager.py         # Database operations (CRUD)
│   └── auth.py               # Password hashing utilities
├── ui/
│   ├── __init__.py
│   ├── login.py              # Login screen
│   ├── main_window.py        # Main application window with role-based tabs
│   ├── dashboard.py          # Enhanced dashboard with stats and activity
│   ├── inventory.py          # Inventory management with list/card views
│   ├── borrow_return.py      # Borrowing and returning interface
│   ├── organizations.py      # Organization management (admin only)
│   ├── users.py              # User management (admin only)
│   ├── activity_logs.py      # Activity logs viewer
│   └── styles.py             # Pastel color theme constants
└── utils/
    ├── __init__.py
    ├── validators.py         # Input validation helpers
    └── image_utils.py        # Image loading and placeholder generation
```

## Database Schema

### Tables

1. **users** - System users with authentication
   - id, username, password (hashed), full_name, role, created_at

2. **items** - Inventory items
   - id, name, category, quantity, description, image_path, created_at

3. **organizations** - Departments/organizations
   - id, name, identifier

4. **borrow_logs** - Borrowing and return records
   - id, item_id, org_id, borrower_name, quantity, borrowed_at, returned_at, notes

## Usage Guide

### First Time Setup

1. **Login as admin** using `admin` / `admin123`
2. **Add inventory items**:
   - Go to Inventory tab
   - Click "Add Item"
   - Fill in details (name, category, quantity, description)
   - Optionally upload an image
3. **Add organizations** (if needed):
   - Go to Organizations tab (admin only)
   - Click "Add Organization"

### Daily Operations

1. **Borrowing Items**:
   - Go to "Borrow & Return" tab
   - Click "New Borrow"
   - Select item (see available quantity)
   - Select organization
   - Enter borrower name
   - Enter quantity to borrow
   - Click "Borrow"

2. **Returning Items**:
   - Go to "Borrow & Return" tab
   - Select an active borrow record
   - Click "Return Item"
   - Add optional condition notes
   - Click "Confirm Return"

3. **Viewing Activity**:
   - Check Dashboard for recent activity feed
   - Go to Activity Logs for complete history
   - Use search and filters

### Inventory Views

- **List View**: Traditional table format, sortable columns
- **Card View**: Click "Card View" button to see visual grid with images
- Both views support search and show real-time data

### Admin Tasks

1. **User Management**:
   - Go to Users tab
   - Add new users with roles
   - Edit existing users (change name, password, role)
   - Delete users (cannot delete yourself)

2. **Organization Management**:
   - Go to Organizations tab
   - Add/edit/delete organizations
   - Each organization appears in borrow dialogs

## Key Features Explained

### Role-Based Access

- **Admin users** see 6 tabs: Dashboard, Inventory, Borrow & Return, Activity Logs, Organizations, Users
- **Regular users** see 4 tabs: Dashboard, Inventory, Borrow & Return, Activity Logs

### Smart Image Handling

- Items without images show a clean placeholder with "No Image" text
- Images are automatically resized to fit
- Graceful error handling for corrupted/missing files

### Data Validation

- Prevents negative quantities
- Prevents over-borrowing (can't borrow more than available)
- Validates required fields
- Ensures unique usernames

### Security

- Passwords stored as SHA-256 hashes
- Session-based authentication
- Cannot delete your own admin account while logged in

## Troubleshooting

### Cannot login
- Check caps lock
- Verify credentials from table above
- Ensure database initialized (run main.py)

### Images not showing
- Check that image file exists at specified path
- Supported formats: PNG, JPG, JPEG, GIF, BMP
- Will show placeholder if image missing

### Database errors
- Delete `eaad_inventory.db` and restart app to reset
- Backup database file before deletion if you have important data

## Future Enhancements

Potential improvements:
- Export data to Excel/CSV
- Generate reports (PDF)
- Email notifications for overdue items
- Barcode scanning integration
- Multi-language support
- Backup/restore functionality
- Advanced analytics and charts

---

**Developed for**: Electrical and Allied Department (EAAD)
**Platform**: Windows Desktop Application
**Version**: 2.0
**Last Updated**: 2025
