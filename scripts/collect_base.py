"""Повторяемые проверки task01–task15 на настоящем стенде.

Требуется requests. Запуск: python scripts/collect_base.py.
ART_PASSWORD задаётся в окружении. UI-снимки делаются отдельно.
"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess

import requests

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "reports" / "evidence"
OUT.mkdir(parents=True, exist_ok=True)
URL = os.environ.get("ART_URL", "http://localhost:8081/artifactory").rstrip("/")
AUTH = (os.environ.get("ART_USER", "admin"), os.environ["ART_PASSWORD"])
SESSION = requests.Session()
SESSION.trust_env = False
SESSION.auth = AUTH
BASH = os.environ.get("BASH_EXE") or shutil.which("bash")


def save(name, content):
    text = json.dumps(content, ensure_ascii=False, indent=2) if isinstance(content, (dict, list)) else str(content)
    (OUT / name).write_text(text + "\n", encoding="utf-8")


def run(args, name):
    result = subprocess.run(args, cwd=ROOT, capture_output=True, encoding="utf-8", errors="replace")
    save(name, "$ " + " ".join(args) + "\n" + result.stdout + result.stderr)
    if result.returncode:
        raise RuntimeError(f"{args}: exit {result.returncode}: {result.stderr}")
    return result.stdout


def get(path):
    response = SESSION.get(URL + "/" + path, timeout=60)
    response.raise_for_status()
    return response


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    run(["docker", "compose", "ps"], "task01-compose.txt")
    router = URL.removesuffix("/artifactory").rsplit(":", 1)[0] + ":8082"
    health = SESSION.get(router + "/router/api/v1/system/health", timeout=60)
    health.raise_for_status()
    ui = SESSION.get(router + "/ui/", timeout=60)
    assert ui.status_code == 200
    save("task02-health.txt", f"Health HTTP {health.status_code}\n{health.text}\nUI HTTP {ui.status_code}")
    repos = get("api/repositories").json()
    assert any(r["key"] == "myapp-local" for r in repos)
    save("task05-repositories.json", repos)
    run([BASH, "task06-build-app/build.sh", "1.0.0"], "task06-archive.txt")
    run([BASH, "task07-upload/upload.sh", "1.0.0"], "task07-upload.json.txt")
    path = "myapp-local/myapp/1.0.0/myapp-1.0.0.tar.gz"
    data = get(path).content
    downloaded = ROOT / "task09-download" / "myapp-1.0.0.tar.gz"
    downloaded.write_bytes(data)
    run([BASH, "-c", "ls -la task09-download/myapp-1.0.0.tar.gz; tar -tzf task09-download/myapp-1.0.0.tar.gz"], "task09-download.txt")
    info = get("api/storage/" + path).json()
    local = sha(data)
    remote = info["checksums"]["sha256"]
    assert local == remote
    changed = sha(data + b"piece of garbage\n")
    assert changed != local
    save("task10-checksums.txt", f"Downloaded SHA-256: {local}\nAPI SHA-256:        {remote}\nModified copy:      {changed}\nOriginal file kept intact.")
    run([BASH, "task06-build-app/build.sh", "1.0.1"], "task11-build.txt")
    run([BASH, "task07-upload/upload.sh", "1.0.1"], "task11-upload.txt")
    second = get("api/storage/myapp-local/myapp/1.0.1/myapp-1.0.1.tar.gz").json()
    assert second["checksums"]["sha256"] != remote
    save("task11-versions.json", get("api/storage/myapp-local/myapp/").json())
    save("task12-file-info.json", info)
    pipe_sum = run([BASH, "task13-pipe/info.sh"], "task13-pipe.txt").strip()
    assert pipe_sum == remote
    good = run([BASH, "task14-checksum/checked-upload.sh"], "task14-correct.txt")
    assert "HTTP-код: 201" in good
    checked_path = "api/storage/myapp-local/myapp/1.0.1-checked/myapp-1.0.1.tar.gz"
    before = get(checked_path).json()["checksums"]["sha256"]
    bad = run([BASH, "-c", "SUM=0000 bash task14-checksum/checked-upload.sh"], "task14-wrong.txt")
    assert "HTTP-код: 409" in bad
    after = get(checked_path).json()["checksums"]["sha256"]
    assert before == after == second["checksums"]["sha256"]
    save("task14-unchanged.txt", f"Before: {before}\nAfter:  {after}")
    for query in ("all", "version-1.0.0"):
        response = SESSION.post(URL + "/api/search/aql", data=(ROOT / "task15-aql" / f"{query}.aql").read_bytes(), headers={"Content-Type": "text/plain"}, timeout=60)
        response.raise_for_status()
        result = response.json()
        save(f"task15-{query}.json", result)
        if query == "version-1.0.0":
            assert len(result["results"]) == 1
            assert result["results"][0]["path"] == "myapp/1.0.0"
    print("task01, task02, task05–task07, task09–task15: OK; UI-снимки отдельно.")


if __name__ == "__main__":
    main()
