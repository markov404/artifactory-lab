"""Проверки pro01–pro09 на живом Artifactory после базовых заданий.

Внимание: pro01 удаляет старые версии myapp из ART_REPO.
Перед запуском в UI нужно создать пользователей, права и репозитории
из pro04, pro06, pro07, pro08. Требуется requests.
"""
import os
from pathlib import Path
import subprocess

from collect_base import AUTH, BASH, OUT, ROOT, SESSION, URL, get, save


def shell(script, *args, name, expected=0, extra=None, unset=()):
    env = os.environ.copy()
    env.update(extra or {})
    for key in unset:
        env.pop(key, None)
    result = subprocess.run([BASH, script, *args], cwd=ROOT, env=env, capture_output=True, encoding="utf-8", errors="replace")
    output = result.stdout + result.stderr
    save(name, f"$ bash {script} {' '.join(args)}\n{output}\nExit code: {result.returncode}")
    assert result.returncode == expected, output
    return output


def app(version):
    source = ROOT / "pro02-publish" / "myapp"
    source.mkdir(exist_ok=True)
    (source / "VERSION").write_text(version + "\n", encoding="utf-8")
    (source / "main.py").write_text(f"print('hello from myapp v{version}')\n", encoding="utf-8")


def release_versions():
    return sorted(c["uri"] for c in get("api/storage/myapp-local/myapp/").json()["children"] if c["uri"] != "/1.0.1-checked")


def main():
    # Task14 уже записан в отчёт; убираем его экспериментальную папку,
    # чтобы pro01 проверял ровно пять релизов 1.0.0–1.0.4.
    response = SESSION.delete(URL + "/myapp-local/myapp/1.0.1-checked/", timeout=60)
    assert response.status_code in (204, 404), response.text
    save("pro01-remove-experiment.txt", f"DELETE myapp-local/myapp/1.0.1-checked/\nHTTP {response.status_code}")
    for version in ("1.0.2", "1.0.3", "1.0.4"):
        shell("task06-build-app/build.sh", version, name=f"pro01-build-{version}.txt")
        shell("task07-upload/upload.sh", version, name=f"pro01-upload-{version}.txt")
    save("pro01-before.json", get("api/storage/myapp-local/myapp/").json())
    shell("pro01-cleanup/cleanup.sh", name="pro01-cleanup.txt")
    assert release_versions() == ["/1.0.3", "/1.0.4"]
    assert {c["uri"] for c in get("api/storage/myapp-local/myapp/").json()["children"]} == {"/1.0.3", "/1.0.4"}
    save("pro01-after.json", get("api/storage/myapp-local/myapp/").json())
    output = shell("pro01-cleanup/cleanup.sh", name="pro01-repeat.txt")
    assert "Удалять нечего" in output
    app("1.1.0")
    shell("pro02-publish/publish.sh", "1.1.0", name="pro02-success.txt")
    shell("pro02-publish/publish.sh", "1.1.0", name="pro02-wrong-password.txt", expected=1, extra={"ART_PASSWORD": "intentionally-wrong-password"})
    shell("pro03-deploy/deploy.sh", name="pro03-before.txt")
    assert (ROOT / "pro03-deploy/deploy/VERSION").read_text().strip() == "1.1.0"
    app("1.1.1")
    shell("pro02-publish/publish.sh", "1.1.1", name="pro03-publish-next.txt")
    shell("pro03-deploy/deploy.sh", name="pro03-after.txt")
    assert (ROOT / "pro03-deploy/deploy/VERSION").read_text().strip() == "1.1.1"
    shell("pro04-permissions/check.sh", name="pro04-permissions.txt")
    shell("pro02-publish/publish.sh", "1.1.1", name="pro05-missing-password.txt", expected=1, unset=("ART_PASSWORD",))
    app("1.2.0")
    shell("pro02-publish/publish.sh", "1.2.0", name="pro05-env-success.txt")
    # Секретный netrc исключён из git. Не печатаем его содержимое.
    netrc = ROOT / ".secrets" / "netrc"
    netrc.parent.mkdir(exist_ok=True)
    from urllib.parse import urlsplit
    netrc.write_text(f"machine {urlsplit(URL).hostname}\nlogin {AUTH[0]}\npassword {AUTH[1]}\n", encoding="utf-8")
    netrc.chmod(0o600)
    shell("pro05-secrets/netrc.sh", name="pro05-netrc.txt", extra={"NETRC_FILE": netrc.as_posix()})
    shell("pro06-remote/check-cache.sh", name="pro06-cache.txt")
    shell("pro07-virtual/check.sh", name="pro07-virtual.txt")
    shell("pro02-publish/publish.sh", "1.2.0", name="pro08-publish-dev.txt", extra={"ART_REPO": "myapp-dev-local"})
    shell("pro08-promotion/promote.sh", "1.2.0", name="pro08-promotion.txt")
    app("1.3.0")
    shell("pro09-pipeline/pipeline.sh", "1.3.0", name="pro09-success.txt")
    shell("pro09-pipeline/pipeline.sh", "9.9.9", name="pro09-wrong-version.txt", expected=1)
    assert "/9.9.9" not in release_versions()
    save("pro09-final-versions.json", get("api/storage/myapp-local/myapp/").json())
    print("pro01–pro09: OK. Workflow pro10 проверяется отдельно.")


if __name__ == "__main__":
    main()
