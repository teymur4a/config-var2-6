# Сопоставление с отчётами Maven

Выбраны три артефакта org.apache.commons версии 2.0.0-M5.
Сопоставлены разделы Dependency Tree отчётов Apache от 08.02.2026
и результат команды `py -3 -m src.demo`. Ссылки ведут на страницы
проектов, поэтому опубликованные версии со временем могут измениться.

| Артефакт | В отчёте Apache, compile | Граф примера, вершины / дуги |
| --- | --- | --- |
| [commons-fileupload2-core][core] | commons-io 2.21.0 | 2 / 1 |
| [commons-fileupload2-javax][javax] | core 2.0.0-M5 и commons-io 2.21.0 | 3 / 3 |
| [commons-fileupload2-jakarta-servlet6][jakarta] | core 2.0.0-M5 и commons-io 2.21.0 | 3 / 3 |

[core]: https://commons.apache.org/proper/commons-fileupload/commons-fileupload2-core/dependencies.html
[javax]: https://commons.apache.org/proper/commons-fileupload/commons-fileupload2-javax/dependencies.html
[jakarta]: https://commons.apache.org/proper/commons-fileupload/commons-fileupload2-jakarta-servlet6/dependencies.html

## Как читать результаты

У core единственная прямая compile-зависимость. В двух адаптерах
commons-io достижима напрямую и через core. В опубликованных деревьях
она показана один раз на верхнем уровне. Программа сохраняет обе дуги,
поэтому в ASCII второе вхождение помечено [*], а на SVG к одной вершине
идут две стрелки. Набор уникальных compile-пакетов совпадает.

В полных отчётах присутствуют тестовые библиотеки и предоставляемые
контейнером API. Например, у javax это javax.servlet:servlet-api:2.5,
у jakarta — jakarta.servlet:jakarta.servlet-api:6.0.0 со scope provided.
В режиме анализа потребителя исключены test, provided и optional.

## Границы проверки

Сравнение выполнено по опубликованным отчётам. Локальные примеры
воспроизводят выбранные связи в сокращённых POM, составленных по этим
отчётам. Они проверяют HTTP, разбор, обход и отрисовку. Независимый
запуск Maven и загрузка оригинальных POM из Central здесь не выполнялись.

Для повторения на машине с Maven и JDK выполните в папке stage-5

```powershell
mvn -f compare/core.xml dependency:tree "-Dscope=runtime"
mvn -f compare/javax.xml dependency:tree "-Dscope=runtime"
mvn -f compare/jakarta-servlet6.xml dependency:tree "-Dscope=runtime"
```

Сравните с запуском трёх сетевых INI из README. Пропустите верхнюю
строку проекта consumer. Пакеты сопоставляйте по группе, имени и версии.
Команды Maven служат только для отдельной сверки. Анализатор их не вызывает.
