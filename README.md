# Звітний HTML-документ: Docker & Kubernetes: The Practical Guide

Звіт з предмету «Інфраструктура програмного забезпечення Web застосувань»
за курсом «Docker & Kubernetes: The Practical Guide» (Udemy).

**Переглянути звіт: https://elenakpi.github.io/docker-kubernetes-report/**

16 вкладок — по одній на розділ курсу. У кожній: зміст розділу, практичні завдання
(код, вивід термінала, знімки екрана з браузера) і тести.

Код практичних завдань — у репозиторії
[docker-kubernetes-practice](https://github.com/ElenaKPI/docker-kubernetes-practice).

## Структура

| Шлях | Призначення |
| --- | --- |
| `index.html` | Готовий звіт (генерується скриптом) |
| `assets/` | Стилі та скрипт навігації |
| `img/` | Знімки екрана; `img/tests/` — знімки тестів |
| `logs/` | Вивід термінала, записаний під час виконання завдань |
| `build/build.py` | Генератор звіту |
| `build/content/` | Текст розділів |
| `build/rec.sh`, `build/shot.sh` | Запис виводу команд і знімки сторінок |
| `Dockerfile`, `docker-compose.yaml` | Запуск звіту в контейнері Docker |
| `k8s/` | Маніфести для розгортання звіту в Kubernetes |

## Як зібрати й запустити

```bash
python3 build/build.py                         # зібрати index.html
docker compose up -d --build                   # Docker: http://localhost:8080
docker push olenakpi41/docker-kubernetes-report:1   # образ на Docker Hub
kubectl apply -f k8s/                          # Kubernetes: образ береться з Docker Hub
kubectl rollout restart deployment/report-deployment   # після оновлення образу
minikube service report-service --url
```

Генератор бере лістинги коду з сусідньої теки `../docker-kubernetes-practice`.

## Знімки, які додаються вручну

Достатньо покласти файл із потрібним іменем у теку `img/` — сторінка підхопить його сама:

| Файл | Що це |
| --- | --- |
| `img/photo.jpg` | Фото в шапці звіту |
| `img/tests/quiz-1.png` … `quiz-6.png` | Результати шести тестів курсу |
| `img/certificate.png` | Сертифікат про завершення курсу |
| `img/cabinet.png` | Особистий кабінет Udemy |
