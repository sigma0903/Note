"""自动测试：像用户一样给 main.py 输入命令，检查它有没有做对。"""

import json
import shutil
import subprocess
import sys
import uuid
from pathlib import Path

APP = Path(__file__).resolve().with_name("main.py")
PROJECT_DIR = APP.parent


def new_temp_folder():
    """在项目文件夹里建一个临时测试文件夹。"""
    folder = PROJECT_DIR / f"_test_tmp_{uuid.uuid4().hex[:8]}"
    folder.mkdir()
    return folder


def run(commands, folder):
    """在 folder 里启动 main.py，输入 commands，返回运行结果。"""
    result = subprocess.run(
        [sys.executable, "-X", "utf8", str(APP)],
        input=commands,
        text=True,
        encoding="utf-8",
        capture_output=True,
        cwd=folder,
    )
    assert result.returncode == 0, result.stderr
    return result


def test_add_list_persist(folder):
    """添加、显示，退出后再启动仍然记得。"""
    first = run("add 买牛奶\nadd 倒垃圾\nlist\nquit\n", folder)
    assert "已添加：买牛奶" in first.stdout
    assert "已添加：倒垃圾" in first.stdout
    assert "1. [ ] 买牛奶" in first.stdout
    assert "2. [ ] 倒垃圾" in first.stdout

    second = run("list\nquit\n", folder)
    assert "1. [ ] 买牛奶" in second.stdout
    assert "2. [ ] 倒垃圾" in second.stdout


def test_done_and_remove(folder):
    """完成、删除，并检查保存的 JSON 内容。"""
    result = run("add 写作业\nadd 倒垃圾\ndone 1\nremove 2\nlist\nquit\n", folder)
    assert "已勾选：写作业" in result.stdout
    assert "已删除：倒垃圾" in result.stdout
    assert "1. [✓] 写作业" in result.stdout

    saved = (folder / "todos.json").read_text(encoding="utf-8")
    assert json.loads(saved) == [{"title": "写作业", "done": True}]


def test_bad_inputs(folder):
    """错误输入只给提示，不让程序崩溃。"""
    result = run("add\ndone\nremove\ndone abc\nremove -1\ndone 99\nquit\n", folder)
    assert "用法：add 内容，比如 add 买牛奶" in result.stdout
    assert "用法：done 编号，比如 done 1" in result.stdout
    assert "用法：remove 编号，比如 remove 1" in result.stdout
    assert "没有第 99 条～现在一共 0 条" in result.stdout


def test_broken_json_backs_up(folder):
    """存档坏了：给出警告，把原文件保留成 .bak，程序不崩溃。"""
    path = folder / "todos.json"
    bad_text = '{"title": "买牛奶", "done": 没有引号}'
    path.write_text(bad_text, encoding="utf-8")

    result = run("list\nquit\n", folder)
    assert "警告：存档文件损坏或格式不对" in result.stdout
    backup = folder / "todos.json.bak"
    assert backup.exists()
    assert backup.read_text(encoding="utf-8") == bad_text
    assert not path.exists()


def main():
    tests = [
        ("添加、显示、重启后还在", test_add_list_persist),
        ("完成和删除", test_done_and_remove),
        ("错误输入只给提示", test_bad_inputs),
        ("坏存档自动备份", test_broken_json_backs_up),
    ]
    root = new_temp_folder()
    try:
        for name, test in tests:
            folder = root / test.__name__
            folder.mkdir()
            test(folder)
            print(f"通过：{name}")
    finally:
        shutil.rmtree(root)


if __name__ == "__main__":
    main()
