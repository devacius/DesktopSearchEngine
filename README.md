# Desktop Search Engine

Index local PDF, DOCX and UTF-8 text files with Python 3.10+ and SQLite with FTS5. Run both commands from the same working directory or pass the same `--db PATH` to each.

```sh
python -m pip install -r requirements.txt
python index.py ./documents
python retrival.py "NX-125"
python retrival.py "quarterly review" --ext pdf
python retrival.py report --filename
```

The original no-argument commands still prompt for input. After upgrading, run the indexer once for each source directory. Old n-gram tables cannot reconstruct the document text. Use a fresh private database if you want to leave the old index untouched.

Each refresh scans one root, skips files with matching size and nanosecond modification time and removes vanished paths from that root. A file that fails extraction keeps its last good entry for retry. Failures are reported on stderr and set a nonzero exit code. Use non-overlapping roots to avoid duplicate hits. Text searches use literal phrases ranked with BM25, with extra weight on filenames. Results include snippets. Filename mode searches partial names, most recent first.

The database contains local paths and document text. Keep it private. Removing the old generated database from this branch leaves previous Git history intact.

## Reproduce the benchmark

Run `python -m unittest -v` and `python benchmark.py`. The benchmark creates 40 short synthetic text files. The reference writes exact terms and n-grams with one commit per term. FTS5 writes one transaction per refresh. The reference is a simplified comparison implementation. Both use the same six cases, one warmup pass and 180 timed lookups.

| Local run | Index ms | Warm p95 ms | Expected document in top five |
| --- | ---: | ---: | ---: |
| Exact terms | 73.45 | 0.5736 | 4/6 |
| FTS5 | 14.37 | 1.0678 | 5/6 |

FTS5 matched the spaced version of a hyphenated identifier. Both missed the paraphrase “late shipment” for “delayed parcel delivery”. The benchmark also asserts that a deleted document disappears on refresh. This small run includes snippet generation in FTS5 lookup time. Timing varies with hardware and filesystem.
