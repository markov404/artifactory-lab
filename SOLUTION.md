# Решение лабораторной работы

Исходные условия сохранены в `task01-*` … `task15-*` и `pro01-*` … `pro10-*`.
Репозиторий с условиями: https://github.com/vladoky/artifactory-lab-students.

## Подготовка

Нужны Docker Compose, Bash, curl, tar, sha256sum, sort с флагом `-V`
и Python 3. В Windows команды Bash выполняются в Git Bash.
Скрипты можно запускать из любого рабочего каталога.

```bash
docker compose up -d
curl http://localhost:8082/router/api/v1/system/health
```

В интерфейсе http://localhost:8082 нужно войти под `admin`, сменить начальный
пароль и создать Generic local-репозиторий `myapp-local`.
Пароль вводится в терминале и не сохраняется в истории команд:

```bash
read -rsp 'Пароль Artifactory: ' ART_PASSWORD; echo
export ART_PASSWORD
export ART_USER=admin
export ART_URL=http://localhost:8081/artifactory
export PYTHON=python3  # В Git Bash при необходимости: python
```

## Базовый уровень

| Задание | Решение / проверка |
|---|---|
| 01 | `docker compose up -d`, затем `docker compose ps` |
| 02 | Health API и `curl -o /dev/null -w '%{http_code}\n' http://localhost:8082/ui/` |
| 03 | Вход в UI, смена пароля, скриншот главного экрана |
| 04 | UI → Administration → Repositories → Local → Generic → `myapp-local` |
| 05 | `curl -fsS -u "$ART_USER:$ART_PASSWORD" "$ART_URL/api/repositories"` |
| 06 | `bash task06-build-app/build.sh 1.0.0` |
| 07 | `bash task07-upload/upload.sh 1.0.0` |
| 08 | UI → Artifacts → `myapp-local/myapp/1.0.0/myapp-1.0.0.tar.gz` → Checksums |
| 09 | Скачать тот же URL через `curl -fS -O`, посмотреть `ls -la` и `tar -tzf` |
| 10 | Сравнить `sha256sum` скачанного файла с `checksums.sha256` из Storage API |
| 11 | `bash task06-build-app/build.sh 1.0.1`, затем `bash task07-upload/upload.sh 1.0.1` |
| 12 | GET `$ART_URL/api/storage/myapp-local/myapp/1.0.0/myapp-1.0.0.tar.gz` |
| 13 | `bash task13-pipe/info.sh` |
| 14 | `bash task14-checksum/checked-upload.sh`; повторить с `SUM=0000` |
| 15 | `bash task15-aql/search.sh all` и `bash task15-aql/search.sh version-1.0.0` |

В задании 14 корректный SHA-256 вычисляется из файла, а не вписывается
постоянным значением. Неверная сумма передаётся через переменную `SUM`.
Перед экспериментом и после него нужно проверить, что сумма файла
на сервере не изменилась.

## Повышенный уровень

1. `pro01-cleanup/cleanup.sh` получает папки версий из JSON, сортирует
   числовые версии и удаляет старые HTTP-методом `DELETE`. Оставляет две.
   Папка `1.0.1-checked` из задания 14 не является релизом: после сохранения
   результатов эксперимента она удаляется перед проверкой pro01.
   При числе релизов ≤ 2 удалений нет.
2. `pro02-publish/publish.sh <версия>` упаковывает `pro02-publish/myapp/`
   командой `tar -czf`, ожидает HTTP `201`, скачивает архив обратно
   и проверяет SHA-256. Неверный пароль даёт код выхода 1.
3. `pro03-deploy/deploy.sh` выбирает последнюю строку через `tail -n 1`,
   скачивает архив, проверяет сумму, распаковывает `tar -xzf`, сверяет
   `VERSION` и запускает приложение. Результат — `pro03-deploy/deploy/`.
4. В UI создаётся `developer` и permission `myapp-dev` с правами Read
   и Deploy/Cache на `myapp-local`, без Delete/Overwrite. Проверка —
   `pro04-permissions/check.sh` с `DEVELOPER_PASSWORD` в окружении.
5. Пароль во всех скриптах читается из `ART_PASSWORD`.
   `pro05-secrets/netrc.sh` показывает альтернативную авторизацию из netrc.
   Личный файл, например `.secrets/netrc`, нужно создать с `umask 077`
   и проверить права `chmod 600 .secrets/netrc`.
6. В UI создаётся Maven remote `maven-central` с адресом
   `https://repo1.maven.org/maven2`. `pro06-remote/check-cache.sh` скачивает
   JUnit дважды, измеряет время и запрашивает запись в remote cache.
7. Virtual `myapp-all` типа Maven включает `maven-central`.
   Generic-репозиторий `myapp-local` добавлять в Maven virtual нельзя.
   `pro07-virtual/check.sh` проверяет загрузку JUnit через общий URL.
8. Создаются Generic local `myapp-dev-local` и `myapp-prod-local`.
   После загрузки 1.2.0 в dev запускается `pro08-promotion/promote.sh`:
   он переносит скачанный архив в prod без пересборки и сравнивает суммы
   и сами скачанные файлы.
9. `pro09-pipeline/pipeline.sh 1.3.0` выполняет публикацию, деплой и проверку.
   Перед запуском нужно скопировать приложение из задания 6 в
   `pro02-publish/myapp/` и записать нужную версию в `VERSION`.
   Запрос `9.9.9` при `VERSION=1.3.0` останавливается до загрузки.
10. Workflow находится в `.github/workflows/publish.yml`, копия для задания —
    `pro10-ci/publish.yml`. Архив собирается при push в main.
    При наличии Secrets `ART_URL`, `ART_USER`, `ART_PASSWORD` он публикуется
    в Artifactory. Без адреса общего стенда публикация явно пропускается,
    а архив сохраняется в GitHub Actions. По условию pro10 без общего
    стенда достаточно заполненного workflow. Адрес `localhost` ноутбука
    недоступен с GitHub-hosted runner.

`publish.sh` не меняет VERSION автоматически: номер в аргументе обязан
совпадать с содержимым приложения. Это предотвращает ошибочную маркировку
и делает отрицательную проверку из pro09 воспроизводимой.

## Повторение проверок

После подготовки UI, репозиториев и прав можно повторить проверки API:

```bash
python -m pip install -r scripts/requirements.txt
python scripts/collect_base.py
# Сначала сохраните снимки task03, task04, task08 и task11.
# pro01 удалит старые релизы из myapp-local.
python scripts/collect_pro.py
python scripts/make_reports.py
```

В Windows при наличии системного WSL вместо Git Bash задайте
`BASH_EXE='C:/Program Files/Git/bin/bash.exe'` для Python-проверок.
Для `collect_pro.py` нужен `DEVELOPER_PASSWORD` в окружении.
Команды сохраняют фактические выводы в `reports/evidence/` и останавливаются
при провале проверки. Скриншоты из UI добавляются отдельно. Сборщик отчётов
отказывается формировать отчёт, если обязательного подтверждения нет.

Скрипт сборки из задания 6 создаёт исходники в `task06-build-app/myapp/`.
Для отдельного запуска публикации их можно подготовить так:

```bash
bash task06-build-app/build.sh 1.3.0
mkdir -p pro02-publish/myapp
cp task06-build-app/myapp/main.py task06-build-app/myapp/VERSION pro02-publish/myapp/
bash pro09-pipeline/pipeline.sh 1.3.0
```

## Ответы на вопросы

**Почему CI-пользователю не дают удалять?** Для публикации нового артефакта
достаточно Read и Deploy/Cache. Запрет Delete/Overwrite защищает историю
релизов от ошибочного скрипта и снижает ущерб от утечки учётных данных CI.
Очистку выполняют отдельно с собственными полномочиями.

**Что выбрать для CI: окружение или netrc?** Окружение из Secrets CI:
секрет хранится отдельно от репозитория и передаётся конкретному заданию.
Его проще заменить и ограничить область использования. Нельзя включать
`set -x` и выводить окружение в логи. netrc удобен для локальной работы;
файл тоже содержит пароль открытым текстом и требует ограниченных прав.

**Чем remote отличается от local?** Local хранит загруженные нами артефакты.
Remote обращается к внешнему хранилищу и кэширует полученные зависимости.
Повторная загрузка обычно быстрее, но одно измерение времени не доказывает
попадание в кэш: подтверждение — наличие файла в remote-cache.

**Одинаковый путь в local и remote внутри virtual.** Artifactory ищет сначала
в local, затем в кэшах remote, затем во внешних remote. Внутри каждой группы
учитывается заданный порядок репозиториев. Для Maven также влияют метаданные и snapshots.
В этой работе Maven virtual включает только Maven remote, поэтому конфликта
с Generic local нет.
Источник: [документация JFrog о virtual resolution order](https://docs.jfrog.com/artifactory/docs/virtual-repositories).

**Почему не пересобирать для prod?** Повторная сборка может получить другие
зависимости, время сборки или конфигурацию. Тогда в prod попадает файл,
который не проходил проверку. Promotion переносит уже проверенные байты;
совпадение SHA-256 и файлов подтверждает сохранение артефакта.

**Чем CI отличается от запуска на ноутбуке?** CI стартует по событию из
зафиксированного коммита в заданном окружении, хранит логи и результат
сборки. На ноутбуке могут влиять незакоммиченные файлы, локальные программы
и настройки. CI помогает воспроизводимости, но для строгого повторения
нужно также фиксировать версии зависимостей и образы по digest.
