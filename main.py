import sys
import sqlite3
from PyQt6.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout,
                             QListWidget, QLineEdit, QPushButton, QTextEdit,
                             QHBoxLayout, QMessageBox, QLabel, QCalendarWidget)
from PyQt6.QtGui import QPixmap
from PyQt6.QtCore import Qt


class Ezhednevnik(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_db()
        self.init_ui()

    def init_db(self):
        self.conn = sqlite3.connect('ezhed.db')
        self.cursor = self.conn.cursor()

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS notes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT NOT NULL,
                title TEXT NOT NULL,
                content TEXT NOT NULL
            )
        ''')
        self.conn.commit()

    def init_ui(self):
        self.setWindowTitle("Eжедневник")
        self.setGeometry(100, 100, 700, 500)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        layout = QHBoxLayout(central_widget)

        left_widget = QWidget()
        left_layout = QVBoxLayout(left_widget)

        self.calendar = QCalendarWidget()
        left_layout.addWidget(self.calendar)
        self.calendar.clicked.connect(self.load_notes_list)

        self.title_input = QLineEdit()
        left_layout.addWidget(self.title_input)

        self.add_btn = QPushButton("Добавить заметку")
        self.add_btn.clicked.connect(self.add_note)
        left_layout.addWidget(self.add_btn)

        left_layout.addWidget(QLabel("Список заметок:"))
        self.notes_list = QListWidget()
        self.notes_list.currentRowChanged.connect(self.load_note)
        left_layout.addWidget(self.notes_list)

        buttons_layout = QHBoxLayout()
        self.delete_btn = QPushButton("Удалить")
        self.delete_btn.clicked.connect(self.delete_note)
        buttons_layout.addWidget(self.delete_btn)

        self.clear_btn = QPushButton("Удалить все")
        self.clear_btn.clicked.connect(self.clear_all)
        buttons_layout.addWidget(self.clear_btn)

        left_layout.addLayout(buttons_layout)

        right_widget = QWidget()
        right_layout = QVBoxLayout(right_widget)

        self.content_edit = QTextEdit()
        self.content_edit.textChanged.connect(self.save_note_content)
        right_layout.addWidget(self.content_edit)

        layout.addWidget(left_widget)
        layout.addWidget(right_widget)

        self.load_notes_list()

    def load_notes_list(self):
        self.notes_list.clear()
        self.cursor.execute("SELECT id, date, title FROM notes ORDER BY id")
        notes = self.cursor.fetchall()

        for note_id, date ,title in notes:
            print(note_id)
            if self.calendar.selectedDate().toString("MM/dd/yyyy") == date:
                self.notes_list.addItem(title)
                self.notes_list.item(self.notes_list.count() - 1).setData(Qt.ItemDataRole.UserRole, note_id)

    def load_note(self, row):
        self.row = row
        if row >= 0:
            note_id = self.notes_list.item(row).data(Qt.ItemDataRole.UserRole)
            self.current_note_id = note_id

            self.cursor.execute("SELECT title, content FROM notes WHERE id = ?", (note_id,))
            title, content = self.cursor.fetchone()

            self.content_edit.blockSignals(True)
            self.content_edit.setPlainText(content)
            self.content_edit.blockSignals(False)

    def add_note(self):
        date = str(self.calendar.selectedDate().toString("MM/dd/yyyy"))
        title = self.title_input.text().strip()
        print(date)
        if title:
            print(1)
            self.cursor.execute(
                "INSERT INTO notes (date, title, content) VALUES (?, ?, ?)",
                (date, title, "")
            )
            self.conn.commit()
            self.title_input.clear()
            self.load_notes_list()

            self.notes_list.setCurrentRow(self.notes_list.count() - 1)

    def save_note_content(self):
        if hasattr(self, 'current_note_id'):
            content = self.content_edit.toPlainText()
            self.cursor.execute(
                "UPDATE notes SET content = ? WHERE id = ?",
                (content, self.current_note_id)
            )
            self.conn.commit()

    def delete_note(self):
        current_row = self.notes_list.currentRow()
        if current_row >= 0:
            note_id = self.notes_list.item(current_row).data(Qt.ItemDataRole.UserRole)

            reply = QMessageBox.question(
                self, 'Удаление',
                'Удалить выбранную заметку?',
                QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
            )

            if reply == QMessageBox.StandardButton.Yes:
                self.cursor.execute("DELETE FROM notes WHERE id = ?", (note_id,))
                self.conn.commit()
                self.load_notes_list()
                self.content_clear()

    def clear_all(self):
        reply = QMessageBox.question(
            self, 'Очистка',
            'Удалить все заметки?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            self.cursor.execute("DELETE FROM notes")
            self.conn.commit()
            self.load_notes_list()
            self.content_clear()

    def content_clear(self):
        self.content_edit.blockSignals(True)
        self.content_edit.clear()
        self.content_edit.blockSignals(False)
        if hasattr(self, 'current_note_id'):
            del self.current_note_id

    def closeEvent(self, event):
        self.conn.close()
        event.accept()


if __name__ == '__main__':
    app = QApplication(sys.argv)
    notes_app = Ezhednevnik()
    notes_app.show()
    sys.exit(app.exec())