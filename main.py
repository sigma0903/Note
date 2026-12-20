# main.py —— 待办清单 v0.8
# v0.8：用 split 把命令和内容分开，不再用数位置的切片写法。

import json
import os

FILE = "todos.json"


def is_valid_todos(data):
    """检查读出来的数据是不是合法的待办清单。"""
    if not isinstance(data, list):
        return False
    for todo in data:
        if not isinstance(todo, dict):
            return False
        if "title" not in todo or "done" not in todo:
            return False
        if not isinstance(todo["title"], str):
            return False
        if not isinstance(todo["done"], bool):
            return False
    return True


def load_todos():
    """读存档；损坏就备份，然后返回空清单。"""
    try:
        with open(FILE, "r", encoding="utf-8-sig") as f:
            data = json.load(f)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        data = None

    if not is_valid_todos(data):
        print("警告：存档文件损坏或格式不对，已备份为 todos.json.bak，本次从空清单开始。")
        os.replace(FILE, FILE + ".bak")
        return []

    return data


def save_todos():
    """把当前的 todos 整个写回文件。"""
    with open(FILE, "w", encoding="utf-8") as f:
        json.dump(todos, f, ensure_ascii=False, indent=2)


def add_todo(title):
    """处理 add 命令：添加一条待办并保存。"""
    todos.append({"title": title, "done": False})
    save_todos()
    print(f"已添加：{title}（现在共 {len(todos)} 条）")


def mark_done(num_text):
    """处理 done 命令：把指定编号的待办标为完成。"""
    if not num_text.isdigit():
        print("用法：done 编号，比如 done 1")
    else:
        n = int(num_text)
        if 1 <= n <= len(todos):
            todos[n - 1]["done"] = True
            save_todos()
            print(f"已勾选：{todos[n - 1]['title']}")
        else:
            print(f"没有第 {n} 条～现在一共 {len(todos)} 条")


def remove_todo(num_text):
    """处理 remove 命令：删除指定编号的待办。"""
    if not num_text.isdigit():
        print("用法：remove 编号，比如 remove 1")
    else:
        n = int(num_text)
        if 1 <= n <= len(todos):
            deleted = todos.pop(n - 1)
            save_todos()
            print(f"已删除：{deleted['title']}")
        else:
            print(f"没有第 {n} 条～现在一共 {len(todos)} 条")


def show_todos():
    """处理 list 命令：显示全部待办。"""
    if len(todos) == 0:
        print("清单还是空的，用 add 加一条吧～")
    else:
        for i, todo in enumerate(todos, start=1):
            if todo["done"]:
                mark = "✓"
            else:
                mark = " "
            print(f"{i}. [{mark}] {todo['title']}")


def show_help():
    """处理 help 命令：显示可用命令。"""
    print("可用命令：")
    print("  add 内容   —— 添加一条待办")
    print("  list       —— 查看所有待办")
    print("  done 编号  —— 把某条标记为完成")
    print("  remove 编号 —— 删除某条")
    print("  help       —— 显示这份帮助")
    print("  quit       —— 退出程序")


todos = load_todos()

print("=" * 30)
print("      我的待办清单 v0.8")
print("=" * 30)

while True:
    command = input("命令（add/list/done/remove/help/quit）：").strip()

    if command in ("quit", "exit"):
        print("再见！")
        break

    parts = command.split(" ", 1)
    name = parts[0]

    if name == "help" and len(parts) == 1:
        show_help()

    elif name == "list" and len(parts) == 1:
        show_todos()

    elif name == "add":
        if len(parts) == 2:
            add_todo(parts[1].strip())
        else:
            print("用法：add 内容，比如 add 买牛奶")

    elif name == "done":
        if len(parts) == 2:
            mark_done(parts[1].strip())
        else:
            print("用法：done 编号，比如 done 1")

    elif name == "remove":
        if len(parts) == 2:
            remove_todo(parts[1].strip())
        else:
            print("用法：remove 编号，比如 remove 1")

    else:
        print(f"不认识的命令：「{command}」，输入 help 看看")
