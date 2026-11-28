from db.connection import get_connection


def fetch_all(sql, params=None, conn=None):
    own_connection = conn is None
    connection = conn or get_connection()
    try:
        with connection.cursor() as cur:
            cur.execute(sql, params or ())
            columns = [item[0] for item in cur.description] if cur.description else []
            return [dict(zip(columns, row)) for row in cur.fetchall()]
    finally:
        if own_connection:
            connection.close()


def fetch_one(sql, params=None, conn=None):
    rows = fetch_all(sql, params, conn)
    return rows[0] if rows else None


def execute(sql, params=None, conn=None, returning=False):
    own_connection = conn is None
    connection = conn or get_connection()
    try:
        if own_connection:
            with connection:
                with connection.cursor() as cur:
                    cur.execute(sql, params or ())
                    if returning:
                        row = cur.fetchone()
                        return row[0] if row else None
                    return cur.rowcount
        with connection.cursor() as cur:
            cur.execute(sql, params or ())
            if returning:
                row = cur.fetchone()
                return row[0] if row else None
            return cur.rowcount
    finally:
        if own_connection:
            connection.close()
