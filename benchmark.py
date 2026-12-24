"""Compare the same synthetic inputs with a small exact-match reference."""
import sqlite3
import tempfile
from pathlib import Path
from time import perf_counter
from statistics import quantiles

from DB_File import database, search
from index import refresh, convert_2_Bi_trigrams


def measure(lookup, cases):
    hits = sum(expected in lookup(query) for query, expected in cases)
    times = []
    for _ in range(30):
        for query, _ in cases:
            start = perf_counter()
            lookup(query)
            times.append((perf_counter() - start) * 1000)
    return hits, round(quantiles(times, n=100, method="inclusive")[94], 4)


def run(folder):
    root = folder / "input"
    root.mkdir()
    for i in range(40):
        (root / f"route{i}.txt").write_text(f"route nx-{100+i} handles " +
            ("delayed parcel delivery" if i == 0 else "routine cargo pickup"))
    cases = [("route13", "route13.txt"), ("nx-125", "route25.txt"),
             ("nx 118", "route18.txt"), ("delayed parcel delivery", "route0.txt"),
             ("late shipment", "route0.txt"), ("nx-138", "route38.txt")]
    path = folder / "reference.db"
    start = perf_counter()
    with sqlite3.connect(path) as ref:
        ref.execute("CREATE TABLE terms(term TEXT, name TEXT)")
        for file in root.iterdir():
            words = file.read_text().split()
            for term in [file.stem, *words, *convert_2_Bi_trigrams(words)]:
                ref.execute("INSERT INTO terms VALUES (?,?)", (term, file.name))
                ref.commit()
        print("Exact index ms", round((perf_counter() - start)*1000, 2))
        def exact(query):
            return [r[0] for r in ref.execute(
                "SELECT name FROM terms WHERE term=? ORDER BY name LIMIT 5", (query,))]
        print("Exact hits, p95 ms", measure(exact, cases))
    ref.close()
    start = perf_counter()
    with database(folder / "fts.db") as db:
        refresh(db, root)
        print("FTS index ms", round((perf_counter() - start)*1000, 2))
        def lookup(query):
            return [Path(p).name for p, _ in search(db, query)]
        print("FTS hits, p95 ms", measure(lookup, cases))
        (root / "route25.txt").unlink()
        assert refresh(db, root)["removed"] == 1
        assert not lookup("nx-125")


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as temp:
        run(Path(temp))
