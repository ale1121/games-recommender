def table_count(db, table):
    return db.sql(f"select count(*) from {table}").fetchall()[0][0]


def load_csv(db, table, path, columns=[]):
    select_columns = ', '.join(columns) if columns else '*'
    db.execute(f"""
        create or replace table {table} as
        select {select_columns} from read_csv_auto(?)
    """, [path])

    print(f"Loaded {path} to {table}: {table_count(db, table)}")


def load_json(db, table, path):
    db.execute(f"""
        create or replace table {table} as
        select * from read_json_auto(?)
    """, [path])

    print(f"Loaded {path} to {table}: {table_count(db, table)}")


def load_parquet(db, table, path):
    db.execute(f"""
        create or replace table {table} as
        select * from read_parquet(?)
    """, [path])

    print(f"Loaded {path} to {table}: {table_count(db, table)}")


def save_parquet(db, table, path, columns=[], order_by=""):
    select_columns = ', '.join(columns) if columns else '*'
    order_clause = f"order by {order_by}" if order_by else ""

    db.execute(f"""
        copy (
            select {select_columns} from {table}
            {order_clause}
        )
        to ?
        (format parquet, compression zstd)
    """, [path])

    print(f"Saved {table} to {path}")


def duplicate_schema(db, table, new_table):
    db.sql(f"""
        create or replace table {new_table} as
        from {table} limit 0
    """)
