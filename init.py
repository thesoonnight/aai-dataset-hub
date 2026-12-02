"""Initialize a new local installation. Never migrate an existing catalogue."""
import os
import sqlite3
from pathlib import Path

root = Path(__file__).resolve().parent
os.umask(0o077)
if os.path.lexists(root / 'catalog.db') or os.path.lexists(root / 'db/catalog.db'):
    raise SystemExit('Existing catalogue detected. Initialization cancelled.')
for name in ('db', 'data', 'backups'):
    (root / name).mkdir(exist_ok=True)
path = root / 'db/catalog.db'
path.touch(exist_ok=False)
with sqlite3.connect(path) as db:
    db.executescript("""
    BEGIN;
    CREATE TABLE datasets(
        id INTEGER PRIMARY KEY, name TEXT NOT NULL CHECK(length(trim(name))>0),
        path TEXT NOT NULL UNIQUE, version TEXT DEFAULT '', kind TEXT DEFAULT '',
        tags TEXT DEFAULT '', notes TEXT DEFAULT '', updated_utc TEXT DEFAULT CURRENT_TIMESTAMP,
        topics TEXT NOT NULL DEFAULT '', project TEXT NOT NULL DEFAULT '',
        contact TEXT NOT NULL DEFAULT '', source TEXT NOT NULL DEFAULT '',
        license TEXT NOT NULL DEFAULT '', usage TEXT NOT NULL DEFAULT ''
    );
    CREATE TABLE projects(id INTEGER PRIMARY KEY,name TEXT NOT NULL UNIQUE,path TEXT,notes TEXT,contact TEXT);
    CREATE TABLE changes(actor TEXT,action TEXT,record INTEGER,fields TEXT,utc TEXT DEFAULT CURRENT_TIMESTAMP);
    CREATE TABLE favorites(actor TEXT,record INTEGER,PRIMARY KEY(actor,record));
    COMMIT;
    """)
db.close()
(root / 'catalog.db').symlink_to('db/catalog.db')
if not (root / 'preview-roots.json').exists():
    (root / 'preview-roots.json').write_text('[]')
