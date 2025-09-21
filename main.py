import os
import sys
import json
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QListWidget, QTextEdit, QPushButton,
    QVBoxLayout, QHBoxLayout, QWidget, QInputDialog, QComboBox
)
from PyQt6.QtGui import QIcon, QFont
from PyQt6.QtCore import Qt

class NoteApp(QMainWindow):
    def __init__(self):
        super().__init__()
        # Window settings
        self.setWindowTitle("✨ Note App")
        self.setGeometry(300, 100, 900, 600)
        self.setStyleSheet("background-color: #1E1E2F; color: #FFFFFF; font-family: 'Segoe UI';")

        # Database
        self.notes = {}                  # Dictionary to store notes
        self.notes_file = "notes.json"   # JSON file to persist notes
        self.load_notes()                # Load existing notes

        # Left panel: Note list
        self.list_widget = QListWidget()
        self.list_widget.setStyleSheet("""
            QListWidget { background-color: #2A2A3E; border: none; }
            QListWidget::item { padding: 10px; }
            QListWidget::item:selected { background-color: #FFCC00; color: #000000; }
        """)
        self.list_widget.itemClicked.connect(self.load_note)  # Load note on click

        # Right panel: Note content
        self.text_edit = QTextEdit()
        self.text_edit.setStyleSheet("background-color: #2A2A3E; border-radius: 5px; padding: 10px;")
        self.text_edit.setFont(QFont("Segoe UI", 12))

        # Category selector
        self.category_box = QComboBox()
        self.category_box.addItems(["Personal", "Work", "School", "Other"])
        self.category_box.setStyleSheet("""
            QComboBox { background-color: #FFFFFF; color: #000000; border-radius: 5px; padding: 3px; }
        """)

        # Buttons
        self.add_btn = QPushButton()
        self.add_btn.setIcon(QIcon("assets/icons/add.png"))
        self.add_btn.setToolTip("Add Note")
        self.add_btn.setStyleSheet("""
            QPushButton { background-color: #FFFFFF; border-radius: 5px; padding: 5px; }
            QPushButton:hover { background-color: #F0F0F0; }
        """)
        self.add_btn.clicked.connect(self.add_note)

        self.save_btn = QPushButton()
        self.save_btn.setIcon(QIcon("assets/icons/save.png"))
        self.save_btn.setToolTip("Save Note")
        self.save_btn.setStyleSheet("""
            QPushButton { background-color: #FFFFFF; border-radius: 5px; padding: 5px; }
            QPushButton:hover { background-color: #F0F0F0; }
        """)
        self.save_btn.clicked.connect(self.save_note)

        self.delete_btn = QPushButton()
        self.delete_btn.setIcon(QIcon("assets/icons/delete.png"))
        self.delete_btn.setToolTip("Delete Note")
        self.delete_btn.setStyleSheet("""
            QPushButton { background-color: #FFFFFF; border-radius: 5px; padding: 5px; }
            QPushButton:hover { background-color: #F0F0F0; }
        """)
        self.delete_btn.clicked.connect(self.delete_note)

        self.pin_btn = QPushButton()
        self.pin_btn.setIcon(QIcon("assets/icons/star_line.png"))
        self.pin_btn.setToolTip("Toggle Favorite")
        self.pin_btn.setStyleSheet("""
            QPushButton { background-color: #FFFFFF; border-radius: 5px; padding: 5px; }
            QPushButton:hover { background-color: #F0F0F0; }
        """)
        self.pin_btn.clicked.connect(self.toggle_favorite)

        # Layout for buttons and category selector
        btn_layout = QHBoxLayout()
        btn_layout.addWidget(self.add_btn)
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.delete_btn)
        btn_layout.addWidget(self.pin_btn)
        btn_layout.addWidget(self.category_box)

        # Right panel layout
        right_layout = QVBoxLayout()
        right_layout.addWidget(self.text_edit)
        right_layout.addLayout(btn_layout)

        # Main layout
        main_layout = QHBoxLayout()
        main_layout.addWidget(self.list_widget, 30)
        main_layout.addLayout(right_layout, 70)

        container = QWidget()
        container.setLayout(main_layout)
        self.setCentralWidget(container)

        # Initial list refresh
        self.refresh_list()

    # Load notes from JSON and convert old format if needed
    def load_notes(self):
        if os.path.exists(self.notes_file):
            with open(self.notes_file, "r") as f:
                data = json.load(f)
                new_notes = {}
                for k, v in data.items():
                    if isinstance(v, str):
                        # Convert old string notes to dict format
                        new_notes[k] = {"content": v, "category": "Other", "favorite": False}
                    else:
                        new_notes[k] = v
                self.notes = new_notes
        else:
            self.notes = {}

    # Refresh the note list; favorites appear on top
    def refresh_list(self):
        self.list_widget.clear()
        favorites = [k for k,v in self.notes.items() if v.get("favorite")]
        normal = [k for k,v in self.notes.items() if not v.get("favorite")]
        for title in favorites + normal:
            display_title = f"⭐ {title}" if self.notes[title].get("favorite") else title
            self.list_widget.addItem(display_title)

    # Load selected note
    def load_note(self, item):
        title = item.text().replace("⭐ ", "")
        data = self.notes.get(title, {"content": "", "category": "Other", "favorite": False})
        self.text_edit.setText(data["content"])
        self.category_box.setCurrentText(data["category"])
        # Update pin button icon
        if data.get("favorite"):
            self.pin_btn.setIcon(QIcon("assets/icons/star_line.png"))
        else:
            self.pin_btn.setIcon(QIcon("assets/icons/star.png"))

    # Add a new note
    def add_note(self):
        title, ok = QInputDialog.getText(self, "New Note", "Enter note title:")
        if ok and title:
            if title in self.notes:
                count = 1
                new_title = f"{title} ({count})"
                while new_title in self.notes:
                    count += 1
                    new_title = f"{title} ({count})"
                title = new_title
            self.notes[title] = {"content": "", "category": self.category_box.currentText(), "favorite": False}
            self.refresh_list()
            self.list_widget.setCurrentRow(0)
            self.text_edit.setText("")
            self.pin_btn.setIcon(QIcon("assets/icons/star_line.png"))

    # Save the currently selected note
    def save_note(self):
        current_item = self.list_widget.currentItem()
        if current_item:
            title = current_item.text().replace("⭐ ", "")
            self.notes[title] = {
                "content": self.text_edit.toPlainText(),
                "category": self.category_box.currentText(),
                "favorite": self.notes[title].get("favorite", False)
            }
            self.refresh_list()
            with open(self.notes_file, "w") as f:
                json.dump(self.notes, f, indent=4)

    # Delete the currently selected note
    def delete_note(self):
        current_item = self.list_widget.currentItem()
        if current_item:
            title = current_item.text().replace("⭐ ", "")
            del self.notes[title]
            self.refresh_list()
            self.text_edit.setText("")
            self.pin_btn.setIcon(QIcon("assets/icons/star_line.png"))
            with open(self.notes_file, "w") as f:
                json.dump(self.notes, f, indent=4)

    # Toggle favorite status
    def toggle_favorite(self):
        current_item = self.list_widget.currentItem()
        if current_item:
            title = current_item.text().replace("⭐ ", "")
            self.notes[title]["favorite"] = not self.notes[title].get("favorite", False)
            # Change pin icon
            if self.notes[title]["favorite"]:
                self.pin_btn.setIcon(QIcon("assets/icons/star_line.png"))
            else:
                self.pin_btn.setIcon(QIcon("assets/icons/star.png"))
            self.refresh_list()

# Run the application
if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = NoteApp()
    window.show()
    sys.exit(app.exec())
