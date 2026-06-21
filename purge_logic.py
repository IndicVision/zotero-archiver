import os
import sqlite3
import shutil

# ==============================================================================
# USER CONFIGURATION
# Modify these parameters before running the script.
# ==============================================================================

# 1. The exact name of the collection(s) you want to KEEP active on this device.
#    Note: This is strictly case-sensitive and must match your Zotero sidebar.
KEEP_LIST = ["Plasticity and fracture", "Advanced material testing"]

# 2. Path to your local Zotero storage folder (Default path for macOS shown below).
#    Replace 'YOUR_USERNAME' with your actual computer username.
ZOTERO_STORAGE = "/Users/shankar/Zotero/storage"

# 3. Path to your local Zotero SQLite database file.
ZOTERO_DB = "/Users/shankar/Zotero/zotero.sqlite"

# 4. Target directory where non-active folders will be securely archived.
ARCHIVE_DIR = "/Users/shankar/Documents/Zotero_Archive"

# ==============================================================================

def get_keys(db, collections):
    """
    Queries the Zotero SQLite database using a hierarchical UNION statement
    to retrieve the unique 8-character folder keys for both the collection items
    and all associated physical child PDF attachments.
    """
    conn = sqlite3.connect(db)
    cur = conn.cursor()
    placeholders = ','.join(['?'] * len(collections))
    
    sql = f"""
        SELECT items.key FROM items
        JOIN collectionItems ON items.itemID = collectionItems.itemID
        JOIN collections ON collectionItems.collectionID = collections.collectionID
        WHERE collections.collectionName IN ({placeholders})
        
        UNION
        
        SELECT childItems.key FROM items AS p
        JOIN itemAttachments ON p.itemID = itemAttachments.parentItemID
        JOIN items AS childItems ON itemAttachments.itemID = childItems.itemID
        JOIN collectionItems ON p.itemID = collectionItems.itemID
        JOIN collections ON collectionItems.collectionID = collections.collectionID
        WHERE collections.collectionName IN ({placeholders})
    """
    # Multiply the collection arguments list by 2 to satisfy both halves of the UNION query
    cur.execute(sql, collections * 2)
    keys = set(row[0] for row in cur.fetchall())
    conn.close()
    return keys

def sync_to_archive():
    """Executes the state-based pruning and archival protocol."""
    if not os.path.exists(ARCHIVE_DIR):
        os.makedirs(ARCHIVE_DIR)
        
    print(f"Scanning database for protected keys in: {KEEP_LIST}...")
    protected = get_keys(ZOTERO_DB, KEEP_LIST)
    
    archived = 0
    kept_count = 0

    # Iterate through the live Zotero storage directory
    for folder in os.listdir(ZOTERO_STORAGE):
        # Target only the standard 8-character alphanumeric Zotero attachment directories
        if len(folder) == 8:
            if folder in protected:
                kept_count += 1
                continue
                
            src = os.path.join(ZOTERO_STORAGE, folder)
            dst = os.path.join(ARCHIVE_DIR, folder)
            
            # Safe-guard: Copy to archive only if it doesn't already exist there
            if not os.path.exists(dst):
                shutil.copytree(src, dst)
            
            # Wipe from the active live directory
            shutil.rmtree(src)
            archived += 1
            
    print(f"\n--- PURGE COMPLETE ---")
    print(f"Kept in Live Storage (Active Projects): {kept_count}")
    print(f"Moved to Long-term Offline Archive:     {archived}")
    print(f"Protected Collections:                  {KEEP_LIST}\n")

if __name__ == "__main__":
    sync_to_archive()