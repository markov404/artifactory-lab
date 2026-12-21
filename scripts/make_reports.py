"""Собрать Markdown-отчёты из сохранённых результатов. Не создаёт выводы за стенд."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports"
BASE = [
    ("01. Запуск стенда", ["task01-compose.txt"]),
    ("02. Healthcheck и UI", ["task02-health.txt"]),
    ("03. Вход и смена пароля", ["task03-main.png"]),
    ("04. Generic local-репозиторий", ["task04-repositories.png"]),
    ("05. Список репозиториев через API", ["task05-repositories.json"]),
    ("06. Приложение и архив", ["task06-archive.txt"]),
    ("07. Публикация 1.0.0", ["task07-upload.json.txt"]),
    ("08. Артефакт и контрольные суммы в UI", ["task08-artifact.png"]),
    ("09. Обратное скачивание", ["task09-download.txt"]),
    ("10. Проверка целостности", ["task10-checksums.txt"]),
    ("11. Новая версия 1.0.1", ["task11-build.txt", "task11-upload.txt", "task11-versions.json", "task11-tree.png"]),
    ("12. Паспорт артефакта", ["task12-file-info.json"]),
    ("13. Конвейер SHA-256", ["task13-pipe.txt"]),
    ("14. Проверка суммы при приёме", ["task14-correct.txt", "task14-wrong.txt", "task14-unchanged.txt"]),
    ("15. AQL", ["task15-all.json", "task15-version-1.0.0.json"]),
]
PRO = [
    ("01. Retention", ["pro01-remove-experiment.txt", "pro01-before.json", "pro01-cleanup.txt", "pro01-after.json", "pro01-repeat.txt"]),
    ("02. Публикация", ["pro02-success.txt", "pro02-wrong-password.txt"]),
    ("03. Деплой последней версии", ["pro03-before.txt", "pro03-publish-next.txt", "pro03-after.txt"]),
    ("04. Права доступа", ["pro04-permissions.txt", "pro04-permission.png"]),
    ("05. Секреты", ["pro05-missing-password.txt", "pro05-env-success.txt", "pro05-netrc.txt"]),
    ("06. Remote и кэш", ["pro06-cache.txt", "pro06-cache.png"]),
    ("07. Virtual", ["pro07-virtual.txt", "pro07-virtual.png"]),
    ("08. Promotion", ["pro08-publish-dev.txt", "pro08-promotion.txt"]),
    ("09. Мини-CI/CD", ["pro09-success.txt", "pro09-wrong-version.txt"]),
    ("10. GitHub Actions", ["pro10-run.json", "pro10-actions.txt"]),
]


def render(name, title, sections):
    lines = [f"# {title}", "", "Репозиторий: https://github.com/markov404/artifactory-lab.", "",
             "Проверки выполнены на локальном стенде из `docker-compose.yml`. Выводы команд и снимки интерфейса приведены ниже. Скрипты и ответы на вопросы — в [SOLUTION.md](../SOLUTION.md).", ""]
    missing = []
    for section, files in sections:
        lines.extend([f"## {section}", ""])
        for filename in files:
            path = OUT / "evidence" / filename
            if not path.exists():
                missing.append(filename)
                continue
            if filename.endswith(".png"):
                lines.extend([f"![{section}](evidence/{filename})", ""])
            else:
                text = path.read_text(encoding="utf-8-sig").strip()
                if len(text) > 12000:
                    lines.extend([f"[Полный вывод](evidence/{filename})", ""])
                else:
                    lines.extend([f"`{filename}`", "", "```text", text, "```", ""])
    if name == "HW1":
        lines.extend(["Итоговый AQL-запрос:", "", "```text",
                      'items.find({"repo":"myapp-local","path":{"$match":"myapp/1.0.0*"}})',
                      "```", "", "Конвейер задания 13:", "", "```bash",
                      (ROOT / "task13-pipe/info.sh").read_text(encoding="utf-8"), "```", ""])
    else:
        lines.extend(["## Пояснения", "",
                      "В pro01 учитываются релизные папки X.Y.Z. После записи результатов task14 его проверочная папка `1.0.1-checked` удалена при подготовке pro01. Из пяти релизов 1.0.0–1.0.4 после очистки остаются ровно две папки: 1.0.3 и 1.0.4. Повторный запуск ничего не удаляет.", "",
                      "В pro09 версия приложения подготовлена как 1.3.0. Запрос 9.9.9 с таким приложением отклоняется на этапе публикации: номер архива должен совпадать с VERSION.", "",
                      "В pro10 GitHub Actions собирает и сохраняет архив. Публикация в Artifactory явно пропущена: адрес общего стенда и Secrets не заданы. Это допускается условием pro10; localhost ноутбука недоступен с GitHub-hosted runner.", "",
                      "Готовый workflow: [.github/workflows/publish.yml](../.github/workflows/publish.yml). Письменные ответы: [SOLUTION.md](../SOLUTION.md#ответы-на-вопросы).", ""])
    if missing:
        raise RuntimeError("Нет подтверждений: " + ", ".join(missing))
    (OUT / f"{name}.md").write_text("\n".join(lines), encoding="utf-8")


if __name__ == "__main__":
    render("HW1", "Домашнее задание 1: task01–task15", BASE)
    render("HW2", "Домашнее задание 2: pro01–pro10", PRO)
