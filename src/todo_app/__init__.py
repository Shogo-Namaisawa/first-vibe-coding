"""Todo アプリの CLI を定義するモジュールです。

Typer を使って `uv run todo-app ...` で実行できるコマンドを作っています。
タスクの追加や保存などの本体処理は `todo_app.core` に任せ、
このファイルではコマンド入力とターミナル表示だけを担当します。
"""

from __future__ import annotations

import typer
from rich.console import Console
from rich.table import Table

from .core import (
    TaskNotFoundError,
    TodoFileError,
    add_task,
    clear_tasks,
    complete_task,
    remove_task,
    visible_tasks,
)

# Typer はコマンドライン引数を受け取り、各関数をコマンドとして実行します。
app = typer.Typer(
    add_completion=False,
    help="A small persistent todo list.",
)
console = Console()


def _exit_with_error(exc: Exception) -> None:
    """エラーを赤色で表示して、CLI を終了します。"""
    console.print(f"[red]{exc}[/red]")
    raise typer.Exit(1) from exc


@app.command("add")
def add_todo(text: str = typer.Argument(..., help="Todo text.")) -> None:
    """新しい Todo を追加します。"""
    try:
        task = add_task(text)
    except TodoFileError as exc:
        _exit_with_error(exc)

    console.print(f"[green]Added #{task['id']}:[/green] {text}")


@app.command("list")
def list_todos(
    all_tasks: bool = typer.Option(
        False,
        "--all",
        "-a",
        help="Show completed todos too.",
    ),
) -> None:
    """Todo の一覧を表示します。"""
    try:
        tasks = visible_tasks(all_tasks)
    except TodoFileError as exc:
        _exit_with_error(exc)

    if not tasks:
        console.print("[dim]No todos found.[/dim]")
        return

    table = Table(title="Todos")
    table.add_column("ID", justify="right", style="cyan", no_wrap=True)
    table.add_column("Status", no_wrap=True)
    table.add_column("Task")

    for task in tasks:
        # 完了済みのタスクは薄い表示にして、未完了と見分けやすくします。
        status = "[green]done[/green]" if task["done"] else "[yellow]open[/yellow]"
        text = f"[dim]{task['text']}[/dim]" if task["done"] else str(task["text"])
        table.add_row(str(task["id"]), status, text)

    console.print(table)


@app.command("done")
def complete_todo(task_id: int = typer.Argument(..., help="Todo id to mark done.")) -> None:
    """指定した ID の Todo を完了にします。"""
    try:
        task, changed = complete_task(task_id)
    except (TaskNotFoundError, TodoFileError) as exc:
        _exit_with_error(exc)

    if not changed:
        console.print(f"[yellow]Todo #{task_id} is already done.[/yellow]")
        return

    console.print(f"[green]Completed #{task_id}:[/green] {task['text']}")


@app.command("remove")
def remove_todo(task_id: int = typer.Argument(..., help="Todo id to remove.")) -> None:
    """指定した ID の Todo を削除します。"""
    try:
        task = remove_task(task_id)
    except (TaskNotFoundError, TodoFileError) as exc:
        _exit_with_error(exc)

    console.print(f"[green]Removed #{task_id}:[/green] {task['text']}")


@app.command("clear")
def clear_todos(
    done: bool = typer.Option(
        False,
        "--done",
        help="Only remove completed todos.",
    ),
) -> None:
    """Todo をまとめて削除します。"""
    try:
        removed_count = clear_tasks(done)
    except TodoFileError as exc:
        _exit_with_error(exc)

    if done:
        console.print(f"[green]Removed {removed_count} completed todo(s).[/green]")
    else:
        console.print(f"[green]Removed {removed_count} todo(s).[/green]")


def main() -> None:
    """CLI アプリを起動します。"""
    app()
