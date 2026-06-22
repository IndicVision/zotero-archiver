# Zotero Purge Logic

A surgical utility to keep your local Zotero storage lean while archiving old project files. This script allows you to maintain a "Long-term Offline Archive" while only keeping your currently active collections on your local disk.

## 🚀 The Strategy
Zotero's cloud storage is limited (300MB for free accounts). This script supports a "Lean Cloud, Heavy Disk" workflow:
1. **Metadata Only:** Sync your library metadata and annotations via the Zotero cloud for free.
2. **Selective Storage:** Keep only your *active* projects' PDFs in the Zotero `/storage` folder.
3. **Automated Archiving:** Move PDFs from inactive projects to an archive (e.g., Dropbox/Drive) without losing your Zotero database records.

---

## ⚠️ Mandatory Prerequisite
**CLOSE THE ZOTERO APP** before running this script. 

Zotero uses an SQLite database (`zotero.sqlite`). If the app is open, the database file is locked. Running this script while Zotero is active will result in a `database is locked` error.

---

## 🛠️ Installation & Setup

### 1. Open the Project
Open your terminal and navigate to the project folder, or open the folder directly in VS Code.

### 2. Create a Virtual Environment
```bash
python3 -m venv venv
```

### 3. Activate the Environment
```bash
source venv/bin/activate
```

### 4. Install Dependencies
```bash
pip install python-dotenv
```

---

## ⚙️ Configuration

1. **Create your .env file:**
   Copy the example template provided in the repo:
   ```bash
   cp .env.example .env
   ```
2. **Edit the .env file:**
   Open `.env` and fill in your actual paths and the collections you want to keep:
   - `ZOTERO_STORAGE_PATH`: Path to your active storage.
   - `ZOTERO_DB_PATH`: Path to your `zotero.sqlite`.
   - `ZOTERO_ARCHIVE_PATH`: Where you want the archived folders to go.
   - `ZOTERO_KEEP_COLLECTIONS`: A comma-separated list of collection names to protect.

## 💻 Usage
Once configured and Zotero is closed, run the script:
```bash
python purge_logic.py
```

## 📂 Project Structure
- `purge_logic.py`: The core archival logic.
- `.env.example`: Configuration template (Public).
- `.env`: Your private paths and settings (Private - Ignored by Git).
- `requirements.txt`: Minimal dependencies list.

## License
MIT