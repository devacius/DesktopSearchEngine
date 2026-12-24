import argparse

from DB_File import database, search


def display(query, filename=False, extension=None, db_path="desktopsearch.db"):
    with database(db_path) as db:
        for path, snippet in search(db, query, extension, filename):
            print(path, snippet, sep="\t")


def f_retrival(f_name):
    display(f_name, filename=True)


def w_retrival(w_name):
    display(w_name)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("query", nargs="?")
    parser.add_argument("--filename", action="store_true")
    parser.add_argument("--ext")
    parser.add_argument("--db", default="desktopsearch.db")
    args = parser.parse_args()
    if args.query is None:
        args.filename = input("1 for filename, 2 for text: ") == "1"
        args.query = input("Search: ")
    display(args.query, args.filename, args.ext, args.db)
