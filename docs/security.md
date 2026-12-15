# ЛР7: DevSecOps и локальный Kubernetes

Основа: сервисы gateway и storage из ЛР5–6. Репозиторий содержит три последовательных состояния: коммит с намеренно внесёнными дефектами, коммит с логами красных ворот, коммит с исправлениями. Для воспроизведения см. `git log --oneline` и `git diff 1e144f4..HEAD`.

## Находки и исправления

| Класс | До | Детектор и правило | После | Защита дальше |
| --- | --- | --- | --- | --- |
| Инъекция команды | `/resolve` подставлял параметр `hostname` в строку для оболочки с `shell=True`. | Bandit `B602`, High, CWE-78. | `socket.getaddrinfo()` и проверка формата имени; оболочка не запускается. | Ворота Bandit при каждом push/PR и тест на инъекционный ввод. |
| Уязвимая зависимость | `requests==2.19.1` в gateway. | pip-audit, в том числе `PYSEC-2018-28` и `PYSEC-2023-74`. | Обновление до `requests==2.34.2`; повторный аудит без находок на момент проверки. | Закрепление версий и регулярный pip-audit. |
| Уязвимые зависимости из исходного проекта | Старые версии FastAPI ограничивали Starlette до ветки с известными уязвимостями; dev-зависимость `pytest==8.3.5` также получила advisory. | Полный pip-audit: `PYSEC-2026-1941`, `PYSEC-2026-1942` и другие для Starlette; `PYSEC-2026-1845` для pytest. | FastAPI `0.168.1`, Starlette `1.10.0`, pytest `9.2.0`; проверка совместимости тестами и запуском в Kubernetes. | Полный аудит дерева зависимостей в CI. |
| Секрет в коде | Токен диагностического эндпоинта был строкой в `gateway/config.py`. Это учебное, не действующее вне лабораторной окружения значение. | detect-secrets, `Base64 High Entropy String`. | `DIAGNOSTIC_TOKEN` стал обязательной переменной окружения; в Kubernetes берётся из Secret. | Ворота detect-secrets, игнорирование локального Secret-файла, отсутствие токена в образе. |
| Сетевой интерфейс | Оба сервиса привязывались к строковому литералу `0.0.0.0` в Python. | Bandit `B104`, Medium. | Адрес задаётся через `GATEWAY_HOST` и `STORAGE_HOST` из окружения/ConfigMap. | Bandit не пропускает новый литерал в коде. |

## Доказательства

- Красные ворота: [Bandit](evidence/before/bandit.txt), [pip-audit по прямым зависимостям](evidence/before/pip-audit.txt), [detect-secrets](evidence/before/detect-secrets.txt). Каждый лог содержит ненулевой код выхода `make`. [Дополнительный полный аудит](evidence/before/pip-audit-transitive.txt) был выполнен на промежуточном наборе зависимостей после обновления `requests`, но до обновления FastAPI/Starlette/pytest; он выявил старые транзитивные пакеты.
- Зелёные ворота: [Bandit](evidence/after/bandit.txt), [pip-audit](evidence/after/pip-audit.txt), [detect-secrets](evidence/after/detect-secrets.txt). Каждый лог содержит `exit=0`.
- Разница кода: [diff](evidence/after/fix.diff). Учебный токен в diff заменён маркером `<redacted-demo-token>`.
- Проверка Kubernetes: [вывод `kubectl` и `curl`](evidence/after/kubernetes.txt).

CI запускает три независимые цели Makefile. `secrets_gate.py` проверяет исходники, скрипты и манифесты (кроме локально сгенерированного `k8s/secret.yaml`) и преобразует JSON-результат detect-secrets в ненулевой код при любой находке: сама команда `detect-secrets scan` обычно завершается успешно даже при обнаружении значения. SCA разрешает транзитивные зависимости из `requirements.txt` и проверяет всё дерево.

## Развёртывание

`scripts/deploy_kind.sh` создаёт кластер `lab7`, собирает и загружает образы gateway/storage, локально генерирует `k8s/secret.yaml` с правами `0600` и применяет манифесты. Значения Secret не коммитятся. ConfigMap содержит обычные настройки, Deployment — лимиты ресурсов и readiness/liveness probes, Service — ClusterIP. База использует `emptyDir`, поэтому данные исчезают при пересоздании Pod.

Проверка:

```bash
scripts/deploy_kind.sh
kubectl get pods,svc
kubectl port-forward svc/gateway 8000:8000
curl -sS http://127.0.0.1:8000/health
```
