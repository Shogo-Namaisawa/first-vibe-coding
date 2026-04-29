"""Todo アプリの中心となる処理をまとめたモジュールです。

このファイルには「タスクを読み込む」「追加する」「完了にする」
「削除する」といった、CLI と GUI の両方から使う共通処理があります。
画面やコマンドの表示は別ファイルに置き、ここではデータ操作に集中します。
"""

from __future__ import annotations

import json
import os
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

# 1 件のタスクは辞書で表します。例: {"id": 1, "text": "...", "done": False}
Task = dict[str, Any]


class TodoAppError(Exception):
    """Todo アプリで起きる独自エラーの親クラスです。"""


class TodoFileError(TodoAppError):
    """Todo の保存ファイルを正しく読めないときに使うエラーです。"""


class TaskNotFoundError(TodoAppError):
    """指定された ID のタスクが見つからないときに使うエラーです。"""

    def __init__(self, task_id: int) -> None:
        """見つからなかったタスク ID をエラーメッセージに含めます。"""
        super().__init__(f"No todo found with id {task_id}.")
        self.task_id = task_id


def todo_file() -> Path:
    """Todo を保存する JSON ファイルの場所を返します。

    環境変数 `TODO_APP_FILE` が指定されていればその値を使います。
    指定がなければ、今いるディレクトリの `.todos.json` を使います。
    """
    return Path(os.environ.get("TODO_APP_FILE", ".todos.json")).expanduser()


def now() -> str:
    """現在時刻を保存しやすい ISO 形式の文字列で返します。"""
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_tasks(path: Path | None = None) -> list[Task]:
    """JSON ファイルからタスク一覧を読み込みます。

    ファイルがまだない場合は、空のリストを返します。
    JSON が壊れている場合や、期待したリスト形式でない場合はエラーにします。
    """
    storage_path = path or todo_file()
    if not storage_path.exists():
        return []

    try:
        # JSON ファイルは文字列として読み込み、Python のリストに変換します。
        data = json.loads(storage_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise TodoFileError(f"Could not read {storage_path}: invalid JSON ({exc}).") from exc

    # このアプリでは保存データ全体を「タスクのリスト」として扱います。
    if not isinstance(data, list):
        raise TodoFileError(f"Could not read {storage_path}: expected a list of tasks.")

    return data


def save_tasks(tasks: list[Task], path: Path | None = None) -> None:
    """タスク一覧を JSON ファイルへ保存します。"""
    storage_path = path or todo_file()
    # 保存先のフォルダがまだない場合も、自動で作ってから保存します。
    storage_path.parent.mkdir(parents=True, exist_ok=True)
    storage_path.write_text(json.dumps(tasks, indent=2) + "\n", encoding="utf-8")


def next_id(tasks: list[Task]) -> int:
    """次に追加するタスク ID を計算します。"""
    # 既存 ID の最大値に 1 を足します。タスクがないときは 1 から始めます。
    return max((int(task["id"]) for task in tasks), default=0) + 1


def find_task(tasks: list[Task], task_id: int) -> Task:
    """タスク一覧から指定 ID のタスクを探して返します。"""
    for task in tasks:
        if task["id"] == task_id:
            return task

    raise TaskNotFoundError(task_id)


def add_task(text: str, path: Path | None = None) -> Task:
    """新しいタスクを追加して、追加したタスクを返します。"""
    tasks = load_tasks(path)
    task = {
        "id": next_id(tasks),
        "text": text,
        "done": False,
        "created_at": now(),
        "completed_at": None,
    }

    # メモリ上のリストに追加してから、ファイルへ保存します。
    tasks.append(task)
    save_tasks(tasks, path)
    return task


def visible_tasks(all_tasks: bool = False, path: Path | None = None) -> list[Task]:
    """表示対象のタスク一覧を返します。

    `all_tasks` が `False` のときは未完了タスクだけを返します。
    `True` のときは完了済みも含めてすべて返します。
    """
    tasks = load_tasks(path)
    if all_tasks:
        return tasks

    return [task for task in tasks if not task["done"]]


def complete_task(task_id: int, path: Path | None = None) -> tuple[Task, bool]:
    """指定 ID のタスクを完了にします。

    戻り値は `(タスク, 変更したかどうか)` です。
    すでに完了済みだった場合は、保存せず `False` を返します。
    """
    tasks = load_tasks(path)
    task = find_task(tasks, task_id)

    if task["done"]:
        return task, False

    # 完了フラグと完了時刻を更新し、ファイルへ保存します。
    task["done"] = True
    task["completed_at"] = now()
    save_tasks(tasks, path)
    return task, True


def remove_task(task_id: int, path: Path | None = None) -> Task:
    """指定 ID のタスクを削除して、削除したタスクを返します。"""
    tasks = load_tasks(path)
    task = find_task(tasks, task_id)

    tasks.remove(task)
    save_tasks(tasks, path)
    return task


def clear_tasks(done: bool = False, path: Path | None = None) -> int:
    """タスクをまとめて削除し、削除した件数を返します。

    `done` が `True` のときは完了済みタスクだけを削除します。
    `False` のときはすべてのタスクを削除します。
    """
    tasks = load_tasks(path)

    if done:
        # 未完了タスクだけを残すことで、完了済みタスクを削除します。
        remaining_tasks = [task for task in tasks if not task["done"]]
        removed_count = len(tasks) - len(remaining_tasks)
        save_tasks(remaining_tasks, path)
        return removed_count

    save_tasks([], path)
    return len(tasks)
