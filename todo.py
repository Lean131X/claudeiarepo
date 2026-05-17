import argparse
import sqlite3
import sys
from pathlib import Path

DB_PATH = Path(__file__).parent / "todos.db"


def _init_db():
    with sqlite3.connect(DB_PATH) as conn:
        conn.execute(
            "CREATE TABLE IF NOT EXISTS tasks ("
            "id INTEGER PRIMARY KEY AUTOINCREMENT,"
            "title TEXT NOT NULL,"
            "done INTEGER NOT NULL DEFAULT 0)"
        )


def add_task(title):
    title = title.strip()
    if not title:
        print("Error: title cannot be empty.", file=sys.stderr)
        sys.exit(1)
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("INSERT INTO tasks (title) VALUES (?)", (title,))
        print(f"Added: {title} [#{cur.lastrowid}]")


def list_tasks():
    with sqlite3.connect(DB_PATH) as conn:
        rows = conn.execute("SELECT id, title, done FROM tasks ORDER BY id").fetchall()
    if not rows:
        print("No tasks.")
        return
    for task_id, title, done in rows:
        mark = "x" if done else " "
        print(f"[{mark}] #{task_id} {title}")


def _set_done(task_id, value):
    state_label = "done" if value else "not done"
    with sqlite3.connect(DB_PATH) as conn:
        row = conn.execute("SELECT done FROM tasks WHERE id=?", (task_id,)).fetchone()
        if row is None:
            print(f"Error: task #{task_id} not found.", file=sys.stderr)
            sys.exit(1)
        if row[0] == value:
            print(f"Task #{task_id} is already {state_label}.")
            return
        conn.execute("UPDATE tasks SET done=? WHERE id=?", (value, task_id))
    print(f"{'Done' if value else 'Undone'}: #{task_id}")


def delete_task(task_id):
    with sqlite3.connect(DB_PATH) as conn:
        cur = conn.execute("DELETE FROM tasks WHERE id=?", (task_id,))
    if cur.rowcount == 0:
        print(f"Error: task #{task_id} not found.", file=sys.stderr)
        sys.exit(1)
    print(f"Deleted: #{task_id}")


def main():
    _init_db()

    parser = argparse.ArgumentParser(prog="todo", description="CLI todo app")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("add", help="Add a new task").add_argument("title", help="Task description")
    sub.add_parser("list", help="List all tasks")
    sub.add_parser("done", help="Mark a task as done").add_argument("id", type=int, help="Task id")
    sub.add_parser("undone", help="Un-mark a task as done").add_argument("id", type=int, help="Task id")
    sub.add_parser("delete", help="Delete a task").add_argument("id", type=int, help="Task id")

    args = parser.parse_args()

    if args.command == "add":
        add_task(args.title)
    elif args.command == "list":
        list_tasks()
    elif args.command == "done":
        _set_done(args.id, 1)
    elif args.command == "undone":
        _set_done(args.id, 0)
    elif args.command == "delete":
        delete_task(args.id)


if __name__ == "__main__":
    main()
