from pathlib import Path
import json
from typing import List, Dict, Any, Optional

DATA_FILE = Path(__file__).parent / "tasks.json"

# ---------- storage ----------
def load_tasks() -> List[Dict[str, Any]]:
    if not DATA_FILE.exists():
        return []
    try:
        raw = json.loads(DATA_FILE.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return []
    tasks: List[Dict[str, Any]] = []
    if isinstance(raw, list):
        for item in raw:
            if isinstance(item, str):
                tasks.append({"title": item.strip(), "done": False})
            elif isinstance(item, dict):
                title = str(item.get("title", "")).strip()
                done = bool(item.get("done", False))
                if title:
                    tasks.append({"title": title, "done": done})
    return tasks

def save_tasks(tasks: List[Dict[str, Any]]) -> None:
    DATA_FILE.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding="utf-8")

# ---------- ui ----------
def help_text():
    print(
        "\nКоманды:\n"
        "  ls [done|todo]    — показать задачи (можно фильтры: done/todo)\n"
        "  add [текст]       — добавить (если без текста, спросит отдельно)\n"
        "  rm N              — удалить задачу по номеру\n"
        "  done N            — отметить/снять выполнено\n"
        "  edit N [текст]    — изменить текст задачи\n"
        "  q                 — выход\n"
        "  help              — эта подсказка\n"
        "\nАлиасы (рус): список, добавить, удалить, готово, изменить, помощь, выход.\n"
        "Также работают цифры: 1=ls, 2=add, 3=rm, 4=help, 0=q\n"
    )

def show_list(tasks: List[Dict[str, Any]], status: Optional[str] = None):
    filtered = tasks
    if status == "done":
        filtered = [t for t in tasks if t.get("done")]
    elif status == "todo":
        filtered = [t for t in tasks if not t.get("done")]

    if not filtered:
        if status == "done":
            print("Нет выполненных задач.")
        elif status == "todo":
            print("Нет активных задач.")
        else:
            print("Список задач пуст.")
        return

    print("Твои задачи:")
    for i, t in enumerate(filtered, 1):
        mark = "[x]" if t.get("done") else "[ ]"
        print(f"{i:>2}. {mark} {t.get('title','')}")

def add_task(tasks: List[Dict[str, Any]], text: str | None = None):
    if not text:
        text = input("Текст задачи: ").strip()
    if text:
        tasks.append({"title": text.strip(), "done": False})
        save_tasks(tasks)
        print(f'Добавлено: "{text}"')
    else:
        print("Пустую задачу добавить нельзя.")

def rm_task(tasks: List[Dict[str, Any]], idx_str: str):
    if not idx_str.isdigit():
        print("Нужно число: rm 2")
        return
    idx = int(idx_str)
    if 1 <= idx <= len(tasks):
        removed = tasks.pop(idx - 1)
        save_tasks(tasks)
        print(f'Удалено: "{removed["title"]}"')
    else:
        print("Нет задачи с таким номером.")

def toggle_done(tasks: List[Dict[str, Any]], idx_str: str):
    if not idx_str.isdigit():
        print("Нужно число: done 2")
        return
    idx = int(idx_str)
    if 1 <= idx <= len(tasks):
        tasks[idx - 1]["done"] = not tasks[idx - 1]["done"]
        save_tasks(tasks)
        state = "выполнена" if tasks[idx - 1]["done"] else "не выполнена"
        print(f"Задача {idx} помечена как {state}.")
    else:
        print("Нет задачи с таким номером.")

def edit_task(tasks: List[Dict[str, Any]], idx_str: str, new_text: str | None):
    if not idx_str.isdigit():
        print("Нужно число: edit 3 новый текст")
        return
    idx = int(idx_str)
    if not (1 <= idx <= len(tasks)):
        print("Нет задачи с таким номером.")
        return
    if not new_text:
        new_text = input("Новый текст: ").strip()
    if new_text:
        tasks[idx - 1]["title"] = new_text.strip()
        save_tasks(tasks)
        print(f"Задача {idx} обновлена.")
    else:
        print("Пустой текст не принят.")

# ---------- app ----------
def main():
    tasks = load_tasks()
    help_text()
    while True:
        raw = input("cmd (help): ").strip()
        if not raw:
            continue

        parts = raw.split()
        cmd = parts[0].lower()
        args = parts[1:]

        # выход
        if cmd in {"q", "quit", "exit", "0", "выход", "стоп", "конец"}:
            print("Выход. До встречи!")
            break

        # помощь
        elif cmd in {"help", "h", "?", "помощь", "справка", "4"}:
            help_text()

        # список
        elif cmd in {"ls", "list", "1", "список"}:
            status = None
            if args:
                a0 = args[0].lower()
                if a0 in {"done", "готово", "выполнено"}:
                    status = "done"
                elif a0 in {"todo", "активно", "незавершено", "несделано"}:
                    status = "todo"
            show_list(tasks, status)

        # добавить
        elif cmd in {"add", "a", "2", "добавить", "добавь", "+", "плюс"}:
            add_task(tasks, " ".join(args) if args else None)

        # удалить
        elif cmd in {"rm", "del", "remove", "3", "удалить", "удали", "-", "минус"}:
            if args:
                rm_task(tasks, args[0])
            else:
                rm_task(tasks, input("Номер для удаления: ").strip())

        # done
        elif cmd in {"done", "x", "готово", "выполнено"}:
            if args:
                toggle_done(tasks, args[0])
            else:
                toggle_done(tasks, input("Номер для done: ").strip())

        # edit
        elif cmd in {"edit", "e", "изменить", "редактировать"}:
            if len(args) >= 2:
                edit_task(tasks, args[0], " ".join(args[1:]))
            elif len(args) == 1:
                edit_task(tasks, args[0], None)
            else:
                print("Формат: edit НОМЕР новый текст")

        else:
            print("Неизвестная команда. help — список команд.")

if __name__ == "__main__":
    main()
