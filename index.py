import argparse
import os
import sys
from pathlib import Path

from DB_File import database
from Text_Extractor import extract


def convert_2_Bi_trigrams(word_list):
    return [" ".join(word_list[i:i + n]) for n in (2, 3)
            for i in range(len(word_list) - n + 1)]


def fail_walk(error):
    raise error


def refresh(db, directory):
    root = Path(directory).resolve(strict=True)
    if not root.is_dir():
        raise NotADirectoryError(root)
    stats = dict(indexed=0, unchanged=0, removed=0, failed=0)
    with db:
        db.execute("BEGIN IMMEDIATE")
        old = {path: (key, size, modified) for key, path, size, modified in db.execute(
            "SELECT id,path,size,modified FROM documents WHERE root=?", (str(root),))}
        for folder, _, names in os.walk(root, onerror=fail_walk):
            for name in names:
                path = Path(folder, name)
                if path.suffix.lower() not in {".docx", ".txt", ".pdf"} or path.is_symlink():
                    continue
                key, size, modified = old.pop(str(path), (None, None, None))
                try:
                    stat = path.stat()
                    if not path.is_file():
                        continue
                    if (size, modified) == (stat.st_size, stat.st_mtime_ns):
                        stats["unchanged"] += 1
                        continue
                    body = extract(path)
                except Exception as error:
                    # A broken parser input must not remove the last good version.
                    print(f"Skipped {path}: {type(error).__name__}", file=sys.stderr)
                    stats["failed"] += 1
                    continue
                if key is not None:
                    db.execute("DELETE FROM contents WHERE rowid=?", (key,))
                cursor = db.execute("""INSERT OR REPLACE INTO documents
                    (id,root,path,size,modified) VALUES(?,?,?,?,?)""",
                    (key, str(root), str(path), stat.st_size, stat.st_mtime_ns))
                db.execute("INSERT INTO contents(rowid,name,body) VALUES(?,?,?)",
                           (cursor.lastrowid, name, body))
                stats["indexed"] += 1
        stale = [(row[0],) for row in old.values()]
        db.executemany("DELETE FROM contents WHERE rowid=?", stale)
        db.executemany("DELETE FROM documents WHERE id=?", stale)
        stats["removed"] = len(stale)
    return stats


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("folder", nargs="?")
    parser.add_argument("--db", default="desktopsearch.db")
    args = parser.parse_args()
    with database(args.db) as connection:
        result = refresh(connection, args.folder or input("Folder: "))
        print(result)
        sys.exit(int(result["failed"] > 0))
