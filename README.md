# Todo App

Python で作った小さな Todo アプリです。タスクを追加し、一覧で確認し、完了にし、不要になったら削除できます。

このプロジェクトには 2 つの使い方があります。

- CLI アプリ: ターミナルでコマンドを入力して使います。
- デスクトップ GUI アプリ: Flet の画面でボタンやチェックボックスを使います。

どちらも同じ Todo ロジックを使い、同じ `.todos.json` ファイルにタスクを保存します。

## 依存関係の準備

このプロジェクトでは依存関係の管理に `uv` だけを使います。`pip` は使いません。

最初に次のコマンドを実行してください。

```bash
uv sync
```

`uv sync` は `pyproject.toml` と `uv.lock` を見て、必要なライブラリをインストールします。

## ファイル構成

```text
to_do_app/
├── README.md
├── pyproject.toml
├── uv.lock
└── src/
    └── todo_app/
        ├── __init__.py
        ├── core.py
        └── gui.py
```

- `README.md`: この説明ファイルです。起動方法や手動テスト手順を書いています。
- `pyproject.toml`: プロジェクト名、依存ライブラリ、実行コマンドを定義しています。
- `uv.lock`: `uv` が作るロックファイルです。インストールするライブラリの正確なバージョンを固定します。
- `src/todo_app/core.py`: Todo の追加、読み込み、完了、削除、保存を行う中心部分です。
- `src/todo_app/__init__.py`: CLI アプリの入口です。`uv run todo-app ...` のコマンドを定義しています。
- `src/todo_app/gui.py`: デスクトップ GUI アプリの入口です。Flet で画面を作っています。
- `.todos.json`: アプリを実行すると作られる保存ファイルです。タスクのデータが JSON 形式で入ります。

## 保存ファイルについて

タスクは、通常はコマンドを実行したディレクトリの `.todos.json` に保存されます。

保存先を変えたい場合は、`TODO_APP_FILE` を指定します。

```bash
TODO_APP_FILE=~/todos.json uv run todo-app list
```

GUI でも同じ指定ができます。

```bash
TODO_APP_FILE=~/todos.json uv run todo-app-gui
```

## CLI アプリの実行方法

CLI は「Command Line Interface」の略で、ターミナルから文字で操作するアプリです。

### タスクを追加する

```bash
uv run todo-app add "牛乳を買う"
```

### 未完了のタスクを一覧表示する

```bash
uv run todo-app list
```

### 指定した ID のタスクを完了にする

```bash
uv run todo-app done 1
```

### 完了済みも含めて一覧表示する

```bash
uv run todo-app list --all
```

### 指定した ID のタスクを削除する

```bash
uv run todo-app remove 1
```

### 完了済みタスクだけをまとめて削除する

```bash
uv run todo-app clear --done
```

### すべてのタスクを削除する

```bash
uv run todo-app clear
```

## デスクトップ GUI アプリの実行方法

GUI は「Graphical User Interface」の略で、画面上の入力欄やボタンで操作するアプリです。

次のコマンドで起動します。

```bash
uv run todo-app-gui
```

画面でできることは次のとおりです。

- 入力欄にタスクを書いて、追加ボタンを押す。
- タスクのチェックボックスを押して、完了にする。
- 削除アイコンを押して、タスクを削除する。
- アプリを閉じても、未削除のタスクは `.todos.json` に残る。

## 手動テストチェックリスト

初めて動かすときやコードを変更したあとに、次の順番で確認してください。

- [ ] `uv sync` を実行し、エラーなく完了する。
- [ ] `uv run todo-app add "牛乳を買う"` を実行し、タスクが追加される。
- [ ] `uv run todo-app list` を実行し、追加したタスクが表示される。
- [ ] `uv run todo-app done 1` を実行し、タスクを完了にできる。
- [ ] `uv run todo-app list --all` を実行し、完了済みタスクも表示される。
- [ ] `uv run todo-app remove 1` を実行し、タスクを削除できる。
- [ ] `uv run todo-app-gui` を実行し、デスクトップウィンドウが開く。
- [ ] GUI の入力欄からタスクを追加できる。
- [ ] GUI のチェックボックスでタスクを完了にできる。
- [ ] GUI の削除アイコンでタスクを削除できる。
- [ ] GUI を閉じてもう一度起動し、未削除のタスクが残っている。

## 開発時の確認コマンド

Python ファイルに文法エラーがないか確認するには、次のコマンドを使います。

```bash
uv run python -m compileall src
```

このコマンドも `uv run` で実行します。`pip` は使いません。
