import sys
import time
from datetime import date

from PyQt6 import uic
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QPixmap, QPainter, QColor, QFont
from PyQt6.QtSql import QSqlDatabase, QSqlTableModel, QSqlQueryModel, QSqlQuery, QSqlRelationalTableModel, QSqlRelation, QSqlRelationalDelegate
from PyQt6.QtWidgets import QApplication, QMessageBox, QSplashScreen

Form, Window = uic.loadUiType("main.ui")

app = QApplication([])

# === ЗАСТАВКА ===
splash_pixmap = QPixmap(450, 250)
splash_pixmap.fill(QColor(230, 240, 255))  # Светло-голубой фон

painter = QPainter(splash_pixmap)
painter.setPen(QColor(0, 50, 120))
painter.setFont(QFont("Arial", 18, QFont.Weight.Bold))
painter.drawText(50, 70, "🐾 Ветеринарная клиника")

painter.setFont(QFont("Arial", 11))
painter.setPen(QColor(60, 60, 80))
painter.drawText(50, 120, "Загрузка базы данных...")
painter.drawText(50, 155, "Пожалуйста, подождите")
# Рисуем маленький значок (крестик/плюсик)
painter.setPen(QColor(0, 150, 0))
painter.drawText(380, 70, "❤️")

painter.end()

splash = QSplashScreen(splash_pixmap)
splash.show()
app.processEvents()
time.sleep(0.8)  # Задержка для красоты

# --- ОСНОВНОЙ КОД ---
window = Window()
form = Form()
form.setupUi(window)

# === ПОДКЛЮЧЕНИЕ К БД ===
db = QSqlDatabase.addDatabase('QSQLITE')
db.setDatabaseName('toys.db')  # БД та же, таблицы новые

if not db.open():
    print(' Ошибка подключения к БД')
    sys.exit(-1)
else:
    print(" Подключение к БД успешно")

# === ГЛАВНАЯ ТАБЛИЦА (Питомцы) ===
table = QSqlRelationalTableModel()
table.setTable('pets')
table.setFilter("")

table.setHeaderData(0, Qt.Orientation.Horizontal, "ID питомца")
table.setHeaderData(1, Qt.Orientation.Horizontal, "Кличка")
table.setHeaderData(2, Qt.Orientation.Horizontal, "Владелец")
table.setHeaderData(3, Qt.Orientation.Horizontal, "Вид")
table.setHeaderData(4, Qt.Orientation.Horizontal, "Порода")
table.setHeaderData(5, Qt.Orientation.Horizontal, "Дата рождения")

table.setRelation(2, QSqlRelation("owners", "id_owner", "full_name"))
table.setSort(0, Qt.SortOrder.AscendingOrder)

form.tableView.setSortingEnabled(True)
table.select()
form.tableView.setModel(table)
form.tableView.resizeColumnsToContents()

# === ПОДЧИНЁННАЯ ТАБЛИЦА (Приёмы) ===
table3 = QSqlTableModel()
table3.setTable('appointments')
table3.setFilter("")

table3.setHeaderData(0, Qt.Orientation.Horizontal, "ID приёма")
table3.setHeaderData(1, Qt.Orientation.Horizontal, "ID питомца")
table3.setHeaderData(2, Qt.Orientation.Horizontal, "Дата приёма")
table3.setHeaderData(3, Qt.Orientation.Horizontal, "Причина")
table3.setHeaderData(4, Qt.Orientation.Horizontal, "Врач")
table3.setHeaderData(5, Qt.Orientation.Horizontal, "Заметки")

table3.select()

# === АВТОСОХРАНЕНИЕ ПРИ РЕДАКТИРОВАНИИ ===
def on_data_changed():
    if not table3.submitAll():
        print(" Ошибка сохранения:", table3.lastError().text())
    else:
        print(" Изменения сохранены")

table3.dataChanged.connect(on_data_changed)

# === ИНФОРМАЦИОННАЯ ПАНЕЛЬ ===
def get_statistics():
    query = QSqlQuery()
    query.exec("SELECT min_birth, max_birth, max_app_count, min_app_count FROM pet_stats WHERE id=1")
    if query.next():
        min_birth = query.value(0)
        max_birth = query.value(1)
        max_app = query.value(2)
        min_app = query.value(3)
        
        if min_birth:
            form.label_3.setText(f"Минимальная дата рождения: {min_birth}")
        else:
            form.label_3.setText("Минимальная дата рождения: —")
        
        if max_birth:
            form.label_4.setText(f"Максимальная дата рождения: {max_birth}")
        else:
            form.label_4.setText("Максимальная дата рождения: —")
        
        form.label_7.setText(f"Наибольшее кол-во приёмов: {max_app}")
        form.label_8.setText(f"Наименьшее кол-во приёмов: {min_app}")

get_statistics()

# === СТАТУСНАЯ СТРОКА ===
# Проверяем, есть ли статусная строка в UI
if not hasattr(form, 'statusbar'):
    from PyQt6.QtWidgets import QStatusBar
    form.statusbar = QStatusBar(window)
    window.setStatusBar(form.statusbar)

def update_status():
    count = table.rowCount()
    form.statusbar.showMessage(f"Всего питомцев: {count}")

update_status()

# === СОСТОЯНИЕ ПО УМОЛЧАНИЮ ===
form.label_6.setStyleSheet("color: red;")
form.label_6.setText("Питомец не выбран")
form.tableView_2.setModel(None)

# === ОТОБРАЖЕНИЕ ПРИЁМОВ ПРИ ВЫБОРЕ ПИТОМЦА ===
def currentRow():
    current_row = form.tableView.currentIndex().row()
    if current_row < 0:
        form.label_6.setStyleSheet("color: red;")
        form.label_6.setText("Питомец не выбран")
        form.tableView_2.setModel(None)
        return
    else:
        form.label_6.setStyleSheet("")
        id_pet = table.data(table.index(current_row, 0))
        table3.setFilter(f"id_pet = {id_pet}")
        table3.select()
        form.tableView_2.setModel(table3)
        pet_name = table.data(table.index(current_row, 1))
        owner_name = table.data(table.index(current_row, 2))
        form.label_6.setText(f"Приёмы питомца: {pet_name} | Владелец: {owner_name}")
        form.tableView_2.resizeColumnsToContents()

# === ЗАПОЛНЕНИЕ ВЫПАДАЮЩЕГО СПИСКА (Владельцы) ===
query = QSqlQuery()
query.exec("SELECT id_owner, full_name FROM owners ORDER BY id_owner")
form.comboBox.clear()
form.comboBox.addItem("Все владельцы", 0)
while query.next():
    id_owner = query.value(0)
    full_name = query.value(1)
    form.comboBox.addItem(full_name, id_owner)
    

# === ЗАПОЛНЕНИЕ ВЫПАДАЮЩЕГО СПИСКА (Виды) ===
query = QSqlQuery()
query.exec("SELECT DISTINCT species FROM pets ORDER BY species")
form.comboBox_2.clear()
form.comboBox_2.addItem("Все виды", "")
while query.next():
    form.comboBox_2.addItem(query.value(0), query.value(0))

# === ДОБАВЛЕНИЕ/УДАЛЕНИЕ В ГЛАВНОЙ ТАБЛИЦЕ ===
def addRecord():
    row = table.rowCount()
    table.insertRow(row)
    table.setData(table.index(row, 2), 1)
    update_status()

def delRecord():
    if form.tableView.currentIndex().row() < 0:
        QMessageBox.warning(window, "Ошибка", "Выберите строку для удаления")
        return
    msg = QMessageBox()
    msg.setWindowTitle("Подтверждение удаления")
    msg.setText("Удалить питомца? Все приёмы тоже удалятся.")
    msg.setIcon(QMessageBox.Icon.Warning)
    yes = msg.addButton("Да", QMessageBox.ButtonRole.YesRole)
    no = msg.addButton("Нет", QMessageBox.ButtonRole.NoRole)
    msg.exec()
    if msg.clickedButton() == yes:
        table.removeRow(form.tableView.currentIndex().row())
        table.select()
        get_statistics()
        update_status()

# === ДОБАВЛЕНИЕ/УДАЛЕНИЕ В ПОДЧИНЁННОЙ ТАБЛИЦЕ ===
def addRecord2():
    current_row = form.tableView.currentIndex().row()
    if current_row < 0:
        QMessageBox.warning(window, "Ошибка", "Выберите питомца в списке!")
        return

    id_pet = table.data(table.index(current_row, 0))
    row = table3.rowCount()
    table3.insertRow(row)
    table3.setData(table3.index(row, 1), id_pet)
    table3.setData(table3.index(row, 2), date.today().strftime("%Y-%m-%d"))
    table3.setData(table3.index(row, 3), "Осмотр")
    table3.setData(table3.index(row, 4), "Др. Иванов")
    table3.setData(table3.index(row, 5), "")
    
    if not table3.submitAll():
        print("Ошибка сохранения:", table3.lastError().text())
        QMessageBox.warning(window, "Ошибка", "Не удалось сохранить запись!")
        return
    
    table3.select()
   

def delRecord2():
    if form.tableView_2.currentIndex().row() < 0:
        QMessageBox.warning(window, "Ошибка", "Выберите строку для удаления")
        return
    msg = QMessageBox()
    msg.setWindowTitle("Подтверждение удаления")
    msg.setText("Удалить приём?")
    msg.setIcon(QMessageBox.Icon.Warning)
    yes = msg.addButton("Да", QMessageBox.ButtonRole.YesRole)
    no = msg.addButton("Нет", QMessageBox.ButtonRole.NoRole)
    msg.exec()
    if msg.clickedButton() == yes:
        table3.removeRow(form.tableView_2.currentIndex().row())
        table3.select()
        get_statistics()

# === ПОИСК ===
def search():
    owner_id = form.comboBox.currentData()
    species = form.comboBox_2.currentData()
    birth_from = form.dateEdit.date().toString("yyyy-MM-dd")
    birth_to = form.dateEdit_2.date().toString("yyyy-MM-dd")

    print(f" owner_id = {owner_id}, species = {species}")
    print(f" birth_from = {birth_from}, birth_to = {birth_to}")

    filter_parts = []

    if owner_id and owner_id != 0:
        filter_parts.append(f"pets.id_owner = {owner_id}")

    if species and species != "":
        filter_parts.append(f"pets.species = '{species}'")

    if birth_from != "2000-01-01" or birth_to != "2000-01-01":
        filter_parts.append(f"pets.birth_date BETWEEN '{birth_from}' AND '{birth_to}'")

    if filter_parts:
        full_filter = " AND ".join(filter_parts)
        print(f" Фильтр: {full_filter}")
        table.setFilter(full_filter)
    else:
        table.setFilter("")

    table.select()
    print(f" Количество записей после фильтра: {table.rowCount()}")
    update_status()

def reset_search():
    form.comboBox.setCurrentIndex(0)
    form.comboBox_2.setCurrentIndex(0)
    form.dateEdit.setDate(QDate(2000, 1, 1))
    form.dateEdit_2.setDate(QDate(2000, 1, 1))
    table.setFilter("")
    table.select()
    update_status()

# === ПОДКЛЮЧЕНИЕ КНОПОК ===
form.pushButton.clicked.connect(addRecord)
form.pushButton_2.clicked.connect(delRecord)
form.pushButton_3.clicked.connect(addRecord2)
form.pushButton_4.clicked.connect(delRecord2)
form.pushButton_5.clicked.connect(search)
form.pushButton_6.clicked.connect(reset_search)

# === ПОДСКАЗКИ ДЛЯ КНОПОК ===
form.pushButton.setToolTip(" Добавить нового питомца")
form.pushButton_2.setToolTip(" Удалить выбранного питомца")
form.pushButton_3.setToolTip(" Добавить новый приём")
form.pushButton_4.setToolTip(" Удалить выбранный приём")
form.pushButton_5.setToolTip(" Найти по заданным критериям")
form.pushButton_6.setToolTip(" Сбросить все фильтры")

form.tableView.clicked.connect(currentRow)

# === ЗАКРЫВАЕМ ЗАСТАВКУ ПЕРЕД ЗАПУСКОМ ===
splash.close()

# === ЗАПУСК ===
window.show()
app.exec()