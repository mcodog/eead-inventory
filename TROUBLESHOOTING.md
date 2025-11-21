# Troubleshooting Guide

## Issue: Empty dropdown in Borrow dialog

### Possible Causes & Solutions

1. **No items in inventory**
   - **Solution**: Go to the Inventory tab and add some items first
   - Click "Add Item" and create at least one inventory item
   - The borrow dialog will only show items that exist in the database

2. **No organizations exist**
   - **Solution**: Organizations should be created automatically (EAAD, MAAD)
   - If not, go to Organizations tab and add at least one organization
   - The application creates default organizations on first run

3. **Database not initialized**
   - **Solution**: The database should be created automatically when you run `python main.py`
   - Check if `eaad_inventory.db` exists in the project root
   - If not, delete it and restart the application

## Issue: TypeError with font argument

**Fixed**: This was caused by passing the `font` parameter twice in `LABEL_STYLE`.
The fix removes the duplicate by explicitly setting bg, fg, and font instead of using `**LABEL_STYLE`.

## Testing Steps

1. **Start the application**:
   ```bash
   python main.py
   ```

2. **Add an organization** (if needed):
   - Go to "Organizations" tab
   - Click "Add Organization"
   - Enter name and identifier

3. **Add an inventory item**:
   - Go to "Inventory" tab
   - Click "Add Item"
   - Fill in: Name, Category (optional), Quantity
   - Click "Save"

4. **Test borrowing**:
   - Go to "Borrow & Return" tab
   - Click "New Borrow"
   - The item dropdown should now show your items
   - The organization dropdown should show available organizations

5. **Complete a borrow transaction**:
   - Select an item (available quantity will update)
   - Select an organization
   - Enter borrower name
   - Enter quantity (must be ≤ available)
   - Click "Borrow"

## Common Errors

### "Please select an item"
- Make sure you've selected an item from the dropdown before clicking Borrow

### "Insufficient quantity"
- The quantity you're trying to borrow exceeds what's available
- Check the "Available Quantity" display in the dialog

### "Borrow record not found" when returning
- The borrow log may have been deleted
- Refresh the active borrows list

## Debug Mode

To see database operations, check the console output when running the application. It will show:
- "Database initialized successfully"
- "Added default organization: ..." for each default org
- Any error messages

## Verifying Database

You can inspect the SQLite database directly:

```bash
sqlite3 eaad_inventory.db
```

Then run:
```sql
SELECT * FROM items;
SELECT * FROM organizations;
SELECT * FROM borrow_logs;
```

Type `.quit` to exit.
