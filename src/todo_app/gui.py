"""Todo アプリのデスクトップ GUI を定義するモジュールです。

Flet を使って、入力欄・追加ボタン・タスク一覧・完了チェック・削除ボタンを
持つ画面を作っています。データ操作は `todo_app.core` の関数を使うため、
CLI と GUI は同じ `.todos.json` を読み書きできます。
"""

from __future__ import annotations

from collections.abc import Callable

import flet as ft

from .core import (
    Task,
    TodoAppError,
    add_task,
    complete_task,
    load_tasks,
    remove_task,
    todo_file,
)


def build_task_row(
    task: Task,
    refresh_tasks: Callable[[], None],
    show_error: Callable[[str], None],
) -> ft.Control:
    """タスク 1 件分の行を作ります。

    チェックボックスで完了、削除アイコンで削除できる行を返します。
    操作後は `refresh_tasks` で画面の一覧を再読み込みします。
    """
    task_id = int(task["id"])
    is_done = bool(task["done"])

    def complete_current_task(_event: ft.ControlEvent) -> None:
        """チェックボックスが押されたときにタスクを完了にします。"""
        try:
            if not is_done:
                complete_task(task_id)
        except TodoAppError as exc:
            show_error(str(exc))
            return

        refresh_tasks()

    def remove_current_task(_event: ft.ControlEvent) -> None:
        """削除アイコンが押されたときにタスクを削除します。"""
        try:
            remove_task(task_id)
        except TodoAppError as exc:
            show_error(str(exc))
            return

        refresh_tasks()

    # 完了済みのタスクは薄い色と取り消し線で表示します。
    task_text = ft.Text(
        str(task["text"]),
        expand=True,
        max_lines=2,
        overflow=ft.TextOverflow.ELLIPSIS,
        color=ft.Colors.GREY_600 if is_done else ft.Colors.BLACK87,
        style=ft.TextStyle(
            decoration=ft.TextDecoration.LINE_THROUGH if is_done else None,
        ),
    )

    return ft.Container(
        # Row は横並びのレイアウトです。チェック、本文、削除ボタンを並べます。
        content=ft.Row(
            controls=[
                ft.Checkbox(
                    value=is_done,
                    disabled=is_done,
                    tooltip="完了にする",
                    on_change=complete_current_task,
                ),
                task_text,
                ft.IconButton(
                    icon=ft.Icons.DELETE_OUTLINE,
                    tooltip="削除",
                    icon_color=ft.Colors.RED_700,
                    on_click=remove_current_task,
                ),
            ],
            alignment=ft.MainAxisAlignment.START,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
        ),
        bgcolor=ft.Colors.WHITE,
        border=ft.border.all(1, ft.Colors.GREY_200),
        border_radius=8,
        padding=ft.padding.symmetric(horizontal=12, vertical=6),
    )


def main_view(page: ft.Page) -> None:
    """Flet の画面全体を組み立てます。"""
    # ウィンドウ全体のタイトル、余白、サイズを設定します。
    page.title = "Todo App"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.padding = 24
    page.spacing = 16
    page.bgcolor = ft.Colors.GREY_100
    page.window.width = 620
    page.window.height = 720
    page.window.min_width = 420
    page.window.min_height = 560

    # 入力欄です。Enter キーでも追加できるように on_submit を設定します。
    task_input = ft.TextField(
        label="新しいタスク",
        hint_text="やることを入力",
        autofocus=True,
        expand=True,
        on_submit=lambda event: add_current_task(event),
    )
    status_text = ft.Text("", color=ft.Colors.GREY_700)
    task_list = ft.ListView(spacing=8, expand=True, auto_scroll=False)

    def show_status(message: str, *, error: bool = False) -> None:
        """画面上部の状態メッセージを更新します。"""
        status_text.value = message
        status_text.color = ft.Colors.RED_700 if error else ft.Colors.GREY_700

    def show_error(message: str) -> None:
        """エラーを表示して画面を更新します。"""
        show_status(message, error=True)
        page.update()

    def refresh_tasks() -> None:
        """保存ファイルからタスクを読み直し、一覧表示を作り直します。"""
        try:
            tasks = load_tasks()
        except TodoAppError as exc:
            task_list.controls = []
            show_status(str(exc), error=True)
            page.update()
            return

        # 保存済みタスクごとに GUI の行を作り直します。
        task_list.controls = [
            build_task_row(task, refresh_tasks, show_error)
            for task in tasks
        ]
        remaining_count = sum(1 for task in tasks if not task["done"])

        if tasks:
            show_status(f"未完了 {remaining_count} 件 / 全 {len(tasks)} 件")
        else:
            show_status("タスクはありません")

        page.update()

    def add_current_task(_event: ft.ControlEvent) -> None:
        """入力欄の内容を新しいタスクとして追加します。"""
        text = task_input.value.strip()
        if not text:
            show_status("タスクを入力してください", error=True)
            page.update()
            return

        try:
            add_task(text)
        except TodoAppError as exc:
            show_status(str(exc), error=True)
            page.update()
            return

        task_input.value = ""
        # 追加後もすぐ次のタスクを入力できるように、入力欄へフォーカスを戻します。
        task_input.focus()
        refresh_tasks()

    header = ft.Column(
        controls=[
            ft.Text("Todo App", size=28, weight=ft.FontWeight.BOLD),
            ft.Text(f"保存先: {todo_file()}", size=12, color=ft.Colors.GREY_700),
        ],
        spacing=2,
    )

    input_row = ft.Row(
        controls=[
            task_input,
            ft.IconButton(
                icon=ft.Icons.ADD,
                tooltip="追加",
                bgcolor=ft.Colors.BLUE_700,
                icon_color=ft.Colors.WHITE,
                on_click=add_current_task,
            ),
        ],
        vertical_alignment=ft.CrossAxisAlignment.CENTER,
    )

    page.add(
        # 上から順番に、見出し、入力欄、状態メッセージ、一覧を配置します。
        header,
        input_row,
        status_text,
        task_list,
    )
    refresh_tasks()


def main() -> None:
    """デスクトップ GUI アプリを起動します。"""
    ft.run(main_view, view=ft.AppView.FLET_APP)
