import sqlite3

def connect_db(database_name):
    connection = sqlite3.connect(f"{database_name}.db")
    connection.execute("PRAGMA foreign_keys = ON")
    return connection

def close_conn(connection):
    connection.close()

def get_cursor(connection):
    return connection.cursor()

def initialize_db(connection, cursor):
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL UNIQUE
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            amount INTEGER NOT NULL,
            date TEXT NOT NULL,
            description TEXT,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
        )
        """
    )
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS limits (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            category_id INTEGER NOT NULL,
            max_spent INTEGER NOT NULL,
            FOREIGN KEY (category_id) REFERENCES categories(id) ON DELETE CASCADE
        )
        """
    )
    connection.commit()

def category_exists(cursor, category):
    cursor.execute(
        "SELECT 1 FROM categories WHERE name = ?",
        (category,)
    )
    return cursor.fetchone() is not None

def get_category_id(cursor, category):
    cursor.execute(
        "SELECT id FROM categories WHERE name = ?",
        (category,)
    )
    row = cursor.fetchone()
    return row[0] if row else None

def create_category(connection, cursor, category):
    try:
        cursor.execute(
            "INSERT INTO categories (name) VALUES (?)",
            (category,)
        )
        connection.commit()
        return True
    except sqlite3.IntegrityError:
        return False

def delete_category(connection, cursor, category):
    cursor.execute(
        "DELETE FROM categories WHERE name = ?",
        (category,)
    )
    connection.commit()
    return cursor.rowcount > 0

def fetch_all_cats(cursor):
    cursor.execute(
        "SELECT name FROM categories ORDER BY name"
    )
    return [row[0] for row in cursor.fetchall()]

def create_limit(connection, cursor, category, limit):
    category_id = get_category_id(cursor, category)
    if category_id is None or has_limit(cursor, category):
        return False

    cursor.execute(
        """
        INSERT INTO limits(
            category_id,
            max_spent
        ) VALUES (?, ?)
        """, (category_id, limit)
    )
    connection.commit()
    return True

def has_limit(cursor, category):
    category_id = get_category_id(cursor, category)
    cursor.execute(
        "SELECT 1 FROM limits WHERE category_id = ?",
        (category_id, )
    )
    return cursor.fetchone() is not None

def create_expense(connection, cursor, category, amount, date, description=None):
    category_id = get_category_id(cursor, category)
    if category_id is None:
        return False

    cursor.execute(
        """
        INSERT INTO expenses (
            category_id,
            amount,
            date,
            description
        ) VALUES (?, ?, ?, ?)
        """, (category_id, amount, date, description)
    )
    connection.commit()
    return True

def delete_expense(connection, cursor, expense_id):
    cursor.execute(
        "DELETE FROM expenses WHERE id = ?",
        (expense_id,)
    )
    connection.commit()
    return cursor.rowcount > 0

def get_expenses_by_cat(cursor, category):
    cursor.execute(
        """
        SELECT expenses.id, amount, date, description
        FROM expenses
        JOIN categories ON categories.id = expenses.category_id
        WHERE categories.name = ?
        ORDER BY date
        """, (category,)
    )
    return cursor.fetchall()

# get_expenses_by_cat_month not useful currently, will be used in later versions

def get_expenses_by_cat_month(cursor, category, year, month):
    month = f"{month:02d}"
    cursor.execute(
        """
        SELECT amount, date FROM expenses
        JOIN categories ON categories.id = expenses.category_id
        WHERE categories.name = ?
        AND substr(date, 1, 7) = ?
        """, (category, f"{year}-{month}")
    )
    return cursor.fetchall()

def get_total_spent_cat(cursor, category):
    cursor.execute(
        """
        SELECT COALESCE(SUM(amount), 0)
        FROM expenses
        JOIN categories ON categories.id = expenses.category_id
        WHERE categories.name = ?
        """, (category,)
    )
    return cursor.fetchone()[0]

def get_limit_cat(cursor, category):
    category_id = get_category_id(cursor, category)
    cursor.execute(
        """
        SELECT max_spent FROM limits
        WHERE category_id = ?
        """, (category_id,)
    )
    return cursor.fetchone()[0] if not None else 0
