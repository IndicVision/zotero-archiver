import os
import sqlite3
import shutil
from dotenv import load_dotenv

# Load configuration from .env
load_dotenv()

# ==============================================================================
# CONFIGURATION LOADER
# Pulls values from .env to keep the script generic and sharable.
# ==============================================================================

# 1. Parse the comma-separated list into a Python list
KEEP_COLLECTIONS_STR = os.getenv("ZOTERO_KEEP_COLLECTIONS", "")
KEEP_LIST = [item.strip() for item in KEEP_COLLECTIONS_STR.split(",") if item.strip()]

# 2. Paths
ZOTERO_STORAGE = os.getenv("ZOTERO_STORAGE_PATH")
ZOTERO_DB = os.getenv("ZOTERO_DB_PATH")
ARCHIVE_DIR = os.getenv("ZOTERO_ARCHIVE_PATH")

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
    # Ensure environment variables were loaded
    if not all([ZOTERO_STORAGE, ZOTERO_DB, ARCHIVE_DIR]):
        print("Error: Missing Zotero paths in .env file.")
        return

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