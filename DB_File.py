"""Local FTS5 index. Each directory owns its own set of document rows."""
import sqlite3
from contextlib import contextmanager


@contextmanager
def database(path="desktopsearch.db"):
    db = sqlite3.connect(path, timeout=15)
    try:
        with db:
            db.execute("""CREATE TABLE IF NOT EXISTS documents(
                id INTEGER PRIMARY KEY, root TEXT, path TEXT, size INTEGER,
                modified INTEGER, UNIQUE(root,path))""")
            db.execute("""CREATE VIRTUAL TABLE IF NOT EXISTS contents
                          USING fts5(name, body, tokenize='unicode61')""")
            yield db
    finally:
        db.close()


def search(db, query, extension=None, filename=False, limit=5):
    terms = query.strip().split()
    if not terms or limit < 1:
        return []
    params = []
    if filename:
        sql = """SELECT DISTINCT path, '' FROM documents JOIN contents ON documents.id=contents.rowid
                 WHERE instr(lower(name), lower(?)) > 0"""
        params.append(query.strip())
        order = "modified DESC, path"
    else:
        # Treat punctuation and FTS operators as part of a literal phrase.
        phrase = '"' + ' '.join(terms).replace('"', '""') + '"'
        sql = """SELECT path, snippet(contents, -1, '[', ']', '…', 18)
                 FROM contents JOIN documents ON documents.id=contents.rowid
                 WHERE contents MATCH ?"""
        params.append(phrase)
        order = "bm25(contents, 4.0, 1.0), path"
    if extension:
        suffix = "." + extension.lstrip(".").lower()
        sql += " AND substr(lower(path), -length(?))=?"
        params.extend([suffix, suffix])
    return db.execute(sql + " ORDER BY " + order + " LIMIT ?", [*params, limit]).fetchall()
