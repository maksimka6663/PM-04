# модуль uic из библиотеки PyQt6 — он позволяет загружать UI‑файлы, созданные в Qt Designer
from PyQt6 import uic

# класс QApplication (основной класс приложения) 
# класс QMessageBox (для отображения диалоговых окон с сообщениями) из модуля QtWidgets
from PyQt6.QtWidgets import QApplication, QMessageBox

# модуль sys — он нужен для завершения программы с кодом ошибки (sys.exit)
import sys

# Классы для работы с базами данных из модуля QtSql:
# - QSqlDatabase — для подключения к БД;
# - QSqlTableModel — модель для отображения данных таблицы;
# - QSqlQueryModel — модель на основе SQL‑запроса;
# - QSqlQuery — для выполнения SQL‑запросов;
# - QSqlRelationalTableModel — расширенная модель с поддержкой связей между таблицами;
# - QSqlRelation — описание связи между таблицами;
# - QSqlRelationalDelegate — делегат для отображения связанных данных.
# Импортируем нужные классы
from PyQt6.QtSql import QSqlDatabase, QSqlTableModel, QSqlQuery, QSqlRelationalTableModel, QSqlRelation, QSqlRelationalDelegate

# - Qt — модуль с глобальными перечислениями и константами (например, флаги выравнивания, клавиши и т. д.)
from PyQt6.QtCore import Qt

# Загружаем UI‑файл "main.ui" (созданный в Qt Designer) и получаем два класса:
# - Form — класс формы (интерфейса);
# - Window — класс окна, в котором будет отображаться форма.
Form, Window = uic.loadUiType("main.ui")

# Создаём экземпляр приложения QApplication
app = QApplication([])

# Создаём объект окна на основе класса Window, полученного из UI‑файла
window = Window()

# Создаём объект формы на основе класса Form, полученного из UI‑файла
form = Form()

# Применяем интерфейс формы (из UI‑файла) к окну window — размещаем все виджеты (кнопки, поля и т. д.) внутри окна
form.setupUi(window)

# Подключение к базе данных SQLite:
# Создаём объект подключения к базе данных SQLite (драйвер 'QSQLITE')
db = QSqlDatabase.addDatabase('QSQLITE')

# Указываем путь к файлу базы данных: 
# файл toys.db - находится в папке с главной программой (файлом main.py)
db.setDatabaseName('toys.db')

# Пытаемся открыть соединение с БД. Если оно не удалось (db.open() возвращает False), выполняем блок if
if not db.open():
    # Выводим сообщение об ошибке подключения
    print('не подключились к БД')
    # Завершаем программу с кодом ошибки -1 (стандартный способ прервать выполнение скрипта)
    sys.exit(-1)
else:
    # Если подключение прошло успешно, выводим подтверждающее сообщение
    print("подключение к БД успешно")

    # Создаём расширенную модель таблицы с поддержкой связей (QSqlRelationalTableModel)
    # Она позволяет отображать связанные данные из других таблиц
    table = QSqlRelationalTableModel()
    # Указываем, что модель должна работать с таблицей toys в базе данных
    table.setTable('toys')
    # Устанавливаем пустой фильтр — это означает, что будут отображены все записи таблицы без ограничений
    table.setFilter("")
    
    # Устанавливаем новые названия столбцов с помощью метода setHeaderData():
    table.setHeaderData(0, Qt.Orientation.Horizontal, "Код игрушки")
    table.setHeaderData(1, Qt.Orientation.Horizontal, "Название")
    table.setHeaderData(2, Qt.Orientation.Horizontal, "Категория")
    table.setHeaderData(3, Qt.Orientation.Horizontal, "Производитель")
    table.setHeaderData(4, Qt.Orientation.Horizontal, "Цена")
    table.setHeaderData(5, Qt.Orientation.Horizontal, "Возраст")
    table.setHeaderData(6, Qt.Orientation.Horizontal, "Количество")
    table.setHeaderData(7, Qt.Orientation.Horizontal, "Описание")

    # table3 = QSqlRelationalTableModel()
    table3 = QSqlTableModel()
    # Указываем, что модель должна работать с таблицей reviews в базе данных
    table3.setTable('reviews')
    # Устанавливаем пустой фильтр — это означает, что будут отображены все записи таблицы без ограничений
    table3.setFilter("")
    # Устанавливаем новые названия столбцов в подчиненной таблице:
    table3.setHeaderData(0, Qt.Orientation.Horizontal, "Код отзыва")
    table3.setHeaderData(1, Qt.Orientation.Horizontal, "Код игрушки")
    table3.setHeaderData(2, Qt.Orientation.Horizontal, "Имя покупателя")
    table3.setHeaderData(3, Qt.Orientation.Horizontal, "Оценка")
    table3.setHeaderData(4, Qt.Orientation.Horizontal, "Отзыв")
    table3.setHeaderData(5, Qt.Orientation.Horizontal, "Дата покупки")
    table3.setHeaderData(6, Qt.Orientation.Horizontal, "Дата написания отзыва")

    # Устанавливаем сортировку по первому полю (индекс 0), порядок — по возрастанию
    # Qt.SortOrder.DescendingOrder - сортировка по убыванию
    table.setSort(0, Qt.SortOrder.AscendingOrder)
    
    # Устанавливаем связь (отношение) для столбца с индексом 2 (третий столбец, нумерация с 0) в модели table.
    # QSqlRelation создаёт описание связи между таблицами:
    # - "category" — имя связанной таблицы в БД;
    # - "id_category" — поле в таблице "category", которое служит первичным ключом (ID категории);
    # - "title_category" — поле из таблицы "category", значения которого будут отображаться в интерфейсе вместо ID (название категории).
    # В результате вместо числового ID раздела пользователь увидит его текстовое название.
    table.setRelation(2, QSqlRelation("category", "id_category", "title_category"))

    # QSqlRelationalDelegate — это специальный класс‑делегат в PyQt, который:
    # - автоматически обрабатывает столбцы с установленными связями (setRelation);
    # - обеспечивает корректное отображение связанных данных (названий разделов и издательств вместо ID);
    # - создаёт выпадающие списки (комбобоксы) в режиме редактирования — пользователь может выбирать значение из связанной таблицы;
    # - синхронизирует изменения с базой данных.
    # Аргумент form.tableView передаётся в конструктор делегата, чтобы он «знал», к какому виджету применяется.
    # В итоге таблица становится интерактивной: можно просматривать понятные названия и редактировать данные через удобные выпадающие списки.
    form.tableView.setItemDelegate(QSqlRelationalDelegate(form.tableView))

    # сортировка при нажатии на заголовки столбцов
    form.tableView.setSortingEnabled(True)
    
    # Выполняем запрос к БД для загрузки данных в модель
    # После этого модель готова к отображению данных в интерфейсе
    table.select()
    # отображение данных из БД в таблице tableView
    form.tableView.setModel(table) 
    
    # подбор ширины столбца по содержимому
    form.tableView.resizeColumnsToContents()

    # реализация "Информационной панели"
    def get_statistics():
        # модель для sql-запроса
        query = QSqlQuery()
        # задаем начальные значения переменным
        min_cost=0.0
        max_cost=0.0
        count_toys=0
        all_cost=0.0
        # выполняем запрос на отбор данных из таблицы toys_statistics
        query.exec("SELECT max_cost, min_cost, count_toys, all_cost FROM toys_statistics WHERE id=1")
        # если результат запроса непустой
        if query.next():
            max_cost = query.value(0)  # первый столбец результата
            min_cost = query.value(1)  # второй столбец результата
            count_toys = query.value(2)  # третий столбец результата
            all_cost = query.value(3)  # четвертый столбец результата
        # статистические данные помещаем в Информационную панель
        form.label_3.setText(f"Минимальная цена игрушки: {min_cost:.2f} ₽")
        form.label_4.setText(f"Максимальная цена игрушки: {max_cost:.2f} ₽")
        form.label_7.setText(f"Количество всех игрушек: {count_toys}")
        form.label_8.setText(f"Стоимость всех игрушек: {all_cost:.2f} ₽")
        
    # отбираем статистические данные
    get_statistics()
    
    # задаем надпись перед подчиненной таблицей по умолчанию
    form.label_6.setStyleSheet("color: red;")
    form.label_6.setText("Игрушка не выбрана")
    # данные из таблицы очищаем
    form.tableView_2.setModel(None) 
     
    # ------------------------ Функция отбора отзывов по выбранной игрушке ------------------------ 
    def currentRow():
        # определяем индекс выбранной строки в главной таблице
        current_row = form.tableView.currentIndex().row() 
        # если строка в главной таблице не выбрана
        if current_row < 0:     
            form.label_6.setStyleSheet("color: red;")
            form.label_6.setText("Игрушка не выбрана")
            form.tableView_2.setModel(None) 
            return
        else: 
            # если строка в главной таблице выбрана
            # очищаем текст надписи
            form.label_6.setStyleSheet("")
            # отбираем отзывы из подчиненной таблицы, если номер игрушки совпадает с номером игрушки,
            # выбранной в главной таблице
            table3.setFilter(f"id_toy = { table.data(table.index(current_row, 0)) }")
            table3.select()
            form.tableView_2.setModel(table3)
            # создаем надпись перед подчиненной таблицей в виде:
            # "Отзывы об игрушке: Набор развивающих кубиков | Категория: конструкторы"
            form.label_6.setText("Отзывы об игрушке: "+table.data(table.index(current_row, 1))+" | Категория: "+table.data(table.index(current_row, 2))) 
            form.tableView_2.resizeColumnsToContents()
            
            # скрываем первый и второй столбцы (идентификатор отзыва и номер игрушки), т.е. под номером  0 и 1
            # form.tableView_2.setColumnHidden(0,True)
            # form.tableView_2.setColumnHidden(1,True)
            
    # ------------------------ Создание выпадающего списка ------------------------    
    # Модель для отбора разделов из таблицы "Категория"
    # Создаём объект QSqlQuery — инструмент для выполнения SQL‑запросов к базе данных
    query = QSqlQuery()

    # Выполняем SQL‑запрос: выбираем ID и название категории из таблицы category, сортируем по ID
    query.exec("SELECT id_category, title_category FROM category ORDER BY id_category")

    # Очищаем выпадающий список comboBox в форме — удаляем все ранее добавленные элементы
    form.comboBox.clear()

    # Добавляем в comboBox первый элемент «Все разделы» с привязанным значением 0 (будет использоваться как фильтр «все»)
    form.comboBox.addItem("Все категории", 0)

    # Запускаем цикл, который будет выполняться, пока в результате запроса есть следующие записи
    while query.next():
        # Получаем значение первого столбца (id_category) из текущей строки результата запроса
        id_category = query.value(0)
        # Получаем значение второго столбца (title_category) из текущей строки результата запроса
        title_category = query.value(1)
        # Добавляем в comboBox элемент с отображаемым текстом (название категории) и привязанным ID категории
        form.comboBox.addItem(title_category, id_category)

      
    # создание новой строки в главной таблице
    def addRecord():
        # Получаем текущее количество строк в модели таблицы (table) и преобразуем в целое число
        row = int(table.rowCount())
        # Вставляем новую пустую строку в модель таблицы на позицию row 
        # (в конец таблицы, так как row равно текущему количеству строк)
        table.insertRow(row)

    # удаление строки в главной таблице
    def delRecord():
        # Проверяем, выбрана ли какая‑либо строка в таблице (индекс строки >= 0). 
        if form.tableView.currentIndex().row() < 0:
            # Показываем предупреждающее сообщение с ошибкой
            QMessageBox.warning(window, "Ошибка", "Выберите строку для удаления")
            # Завершаем выполнение функции — удаление не производится
            return
        else:
            # Создаём новый экземпляр диалогового окна QMessageBox для подтверждения действия
            msg_box = QMessageBox()
            # Устанавливаем заголовок окна подтверждения
            msg_box.setWindowTitle("Подтверждение удаления")
            # Задаём текст сообщения в окне подтверждения
            msg_box.setText(f"Вы действительно хотите удалить запись?")
            # Устанавливаем иконку предупреждения в окне
            msg_box.setIcon(QMessageBox.Icon.Warning)
            # Добавляем кнопку «Да» с ролью YesRole (подтверждение удаления)
            button_yes = msg_box.addButton("Да", QMessageBox.ButtonRole.YesRole)
            # Добавляем кнопку «Нет» с ролью NoRole (отмена удаления)
            button_no = msg_box.addButton("Нет", QMessageBox.ButtonRole.NoRole)
            # Отображаем диалоговое окно и ждём выбора пользователя
            msg_box.exec()

            # Если пользователь нажал кнопку «Нет», завершаем функцию без удаления
            if msg_box.clickedButton() == button_no:
                return
            # Если пользователь нажал кнопку «Да», выполняем удаление строки
            if msg_box.clickedButton() == button_yes:
                # Удаляем выбранную строку из модели данных (по индексу текущей строки в tableView)
                table.removeRow(form.tableView.currentIndex().row())
                # Обновляем данные в модели — перезагружаем таблицу из БД
                table.select() 
                # Отбираем новые статистические данные
                get_statistics()
                

    # создание новой строки в подчиненной таблице
    def addRecord2():
        # определяем индекс выбранной строки в главной таблице
        current_row = form.tableView.currentIndex().row()
        # если строка не выбрана - выводим сообщение
        if current_row < 0:
            QMessageBox.warning(window, "Ошибка", "Выберите игрушку в каталоге!")
            return
        # Извлекаем id_toy (колонка 0) из текущей строки (current_row) главной таблицы
        id_toy = table.data(table.index(current_row, 0))

        # Получаем текущее количество строк в модели таблицы (table) и преобразуем в целое число
        row = int(table3.rowCount())
               
        # Вставляем новую пустую строку в модель таблицы на позицию row 
        # (в конец таблицы, так как row равно текущему количеству строк)
        table3.insertRow(row)
        
        # Заполняем автоматически поля, чтобы БД не отклонила запрос на добавление записи
        # Индексы:      1-id_toy,       6-дата написания отзыва
        # ставим номер игрушки во 2‑ю колонку (индекс 1)
        table3.setData(table3.index(row, 1), id_toy)
        from datetime import date
        # ставим текущую дату в 7‑ю колонку (индекс 6)
        table3.setData(table3.index(row, 6), date.today())
        
    # удаление строки в подчиненной таблице
    def delRecord2():
        # Проверяем, выбрана ли какая‑либо строка в таблице (индекс строки >= 0). 
        if form.tableView_2.currentIndex().row() < 0:
            # Показываем предупреждающее сообщение с ошибкой
            QMessageBox.warning(window, "Ошибка", "Выберите строку для удаления")
            # Завершаем выполнение функции — удаление не производится
            return
        else:
            # Создаём новый экземпляр диалогового окна QMessageBox для подтверждения действия
            msg_box = QMessageBox()
            # Устанавливаем заголовок окна подтверждения
            msg_box.setWindowTitle("Подтверждение удаления")
            # Задаём текст сообщения в окне подтверждения
            msg_box.setText(f"Вы действительно хотите удалить запись?")
            # Устанавливаем иконку предупреждения в окне
            msg_box.setIcon(QMessageBox.Icon.Warning)
            # Добавляем кнопку «Да» с ролью YesRole (подтверждение удаления)
            button_yes = msg_box.addButton("Да", QMessageBox.ButtonRole.YesRole)
            # Добавляем кнопку «Нет» с ролью NoRole (отмена удаления)
            button_no = msg_box.addButton("Нет", QMessageBox.ButtonRole.NoRole)
            # Отображаем диалоговое окно и ждём выбора пользователя
            msg_box.exec()

            # Если пользователь нажал кнопку «Нет», завершаем функцию без удаления
            if msg_box.clickedButton() == button_no:
                return
            # Если пользователь нажал кнопку «Да», выполняем удаление строки
            if msg_box.clickedButton() == button_yes:
                # Удаляем выбранную строку из модели данных (по индексу текущей строки в tableView)
                table3.removeRow(form.tableView_2.currentIndex().row())
                # Обновляем данные в модели — перезагружаем таблицу из БД
                table3.select()  
                    
    # функция поиска
    def search():
        # Получаем ID выбранного раздела из comboBox (0 — «Все категории»)
        id_category = form.comboBox.currentData()
        # Получаем текст выбранного раздела (название) из comboBox
        title_category = form.comboBox.currentText()
        # Получаем текст из поля поиска по названию игрушки (textEdit)
        title_toy = form.textEdit.toPlainText()
        # Получаем минимальное значение цены из spinBox
        cost_ot = form.doubleSpinBox.value()
        # Получаем максимальное значение цены из spinBox_2
        cost_do = form.doubleSpinBox_2.value()
        
        # Отладочный вывод — печатаем все параметры поиска для проверки
        print("----------- для проверки выводим данные из формы поиска --------------")
        print(f"id_category={id_category}")
        print(f"title_category={title_category}")
        print(f"title_toy={title_toy}")
        print(f"cost_ot={cost_ot}")
        print(f"cost_do={cost_do}")
        print("-"*70)

        # Инициализируем пустую строку для SQL‑фильтра
        query = ""

        # Если выбрана конкретная категория (id_category не равен 0), добавляем условие по разделу
        if id_category != 0:
            query = f" title_category='{title_category}'"

        # Если введено название книги, добавляем условие поиска по частичному совпадению
        if title_toy != "":
            if query != "":  # Если уже есть какие‑то условия, добавляем через AND
                query += f" and title_toy like '%{title_toy}%'"
            else:  # Иначе начинаем запрос с этого условия
                query = f" title_toy like '%{title_toy}%'"

        # Добавляем условие по цене, если указаны оба значения (не нули)
        if cost_ot != 0 and cost_do != 0:
            if query != "":
                query += f" and cost between {cost_ot} and {cost_do}"
            else:
                query = f" cost between {cost_ot} and {cost_do}"

        # Выводим сформированный SQL‑запрос для отладки
        print(f"запрос на поиск={query}")

        # Устанавливаем фильтр для модели таблицы — применяем условия поиска
        table.setFilter(query)
        # # Перезагружаем данные в модели с учётом фильтра
        table.select()
        # # Обновляем отображение таблицы в интерфейсе
        form.tableView.setModel(table)
    
    # функция сброса поиска
    def reset_search():
        # Очищаем поля поиска
        form.comboBox.setCurrentIndex(0)   # "Все категории"
        form.textEdit.clear()
        form.doubleSpinBox.setValue(0)
        form.doubleSpinBox_2.setValue(0)
        # Сбрасываем фильтр
        table.setFilter("")
        table.select()
        form.tableView.setModel(table)
    
    # функция корректного закрытия дочерних окон, вызванных нажатием в меню "Справочники"
    def on_close(event):
        # Разблокируем главное окно при закрытии дочернего окна
        window.setDisabled(False)
        # Принимаем событие закрытия окна (разрешаем закрытие)
        event.accept()        
                    
          
    
    # Обработчики событий в главной (основной) форме
    # Подключаем обработчик delRecord к сигналу нажатия кнопки pushButton_2 в основной форме (кнопка удаления записи)
    form.pushButton_2.clicked.connect(delRecord)
    # Подключаем обработчик addRecord к сигналу нажатия кнопки pushButton_3 в основной форме (кнопка добавления записи)
    form.pushButton.clicked.connect(addRecord)
    
    # Подключаем обработчик delRecord к сигналу нажатия кнопки pushButton_2 в основной форме (кнопка удаления записи)
    form.pushButton_4.clicked.connect(delRecord2)
    # Подключаем обработчик addRecord к сигналу нажатия кнопки pushButton_3 в основной форме (кнопка добавления записи)
    form.pushButton_3.clicked.connect(addRecord2)
    # Подключаем обработчик search к сигналу нажатия кнопки pushButton_4 в основной форме (кнопка поиска)
    form.pushButton_5.clicked.connect(search)
    # Подключаем обработчик reset_search к сигналу нажатия кнопки pushButton_6 (кнопка сброса)
    form.pushButton_6.clicked.connect(reset_search)
   
    # вызываем функцию при выборе строки из главной таблицы book
    # для отображения записей из подчиненной таблицы vydacha
    form.tableView.clicked.connect(currentRow)
    
    # Назначаем функцию on_close обработчиком события закрытия для главного окна window
    window.closeEvent = on_close
    # Показываем главное окно приложения пользователю
    window.show()
    # Запускаем цикл обработки событий приложения (основной цикл PyQt) 
    # приложение начинает работать и ждать действий пользователя
    app.exec()