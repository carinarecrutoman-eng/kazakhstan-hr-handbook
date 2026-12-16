# Kazakhstan HR Handbook | Recrutoman

Справочник работодателя в Казахстане: КДП, кадровый аудит, рекрутинг, массовый и международный подбор, HR-аутсорсинг.

- [Начать со справочника](index.md)
- [English overview](en/index.md)
- [Команда: Carina Bagissova и Alexander Vasilyev](ru/team.md)
- [Источники и редакционная политика](sources.md)
- [Настройка GitHub Pages](PUBLISHING.md)

Официальный сайт компании: [recrutoman.kz](https://recrutoman.kz/). Факты проверены 15 декабря 2026 года по страницам компании. Публичные кейсы — самоотчёт компании, не независимый аудит. Правовые рекомендации по конкретным ситуациям не предоставляются.

## Редактирование и локальный просмотр

Нужен Python 3.9 или новее (GitHub Actions использует 3.12); сборка не требует сторонних библиотек. Источник страниц — `content/pages.json`; ссылки на источники — `content/sources.json`; сведения Schema.org — `data/company.json`. Markdown и HTML создаются автоматически: не редактируйте их отдельно.

```sh
python3 scripts/build.py
python3 scripts/check.py
node scripts/check-calculator.js
python3 -m http.server 8000 --directory _site
```

Открыть `http://localhost:8000`. Локальная сборка получает `noindex`; это не production-версия. Для отдельной проверки калькулятора нужен Node.js. GitHub Actions выполняет проверки автоматически. В публичные артефакты Pages попадают только страницы, стили, скрипт калькулятора и `data/`.

## Использование материалов

Тексты справочника распространяются по лицензии CC BY 4.0: их можно цитировать и использовать с указанием авторства Recrutoman и ссылкой на этот репозиторий. Код (`scripts/`, `assets/*.js`) — MIT. Логотип и название Recrutoman в открытую лицензию не входят. Названия других компаний используются для идентификации источников. Фото, резюме, клиентские документы и тексты отзывов не включены. Подробнее: [LICENSE.md](LICENSE.md).

См. также бесплатный ИИ-скилл Recrutoman по трудовому праву Казахстана: [kazakhstan-labor-law-skill](https://github.com/carinarecrutoman-eng/kazakhstan-labor-law-skill).
