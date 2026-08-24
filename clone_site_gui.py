#!/usr/bin/env python3
import os
import sys
import threading
from pathlib import Path
from urllib.parse import urlparse

from PySide6.QtCore import QObject, QThread, QUrl, Signal, Slot
from PySide6.QtGui import QDesktopServices
from PySide6.QtWidgets import (
    QApplication, QFileDialog, QHBoxLayout, QLabel, QLineEdit, QMainWindow,
    QMessageBox, QPlainTextEdit, QProgressBar, QPushButton, QVBoxLayout, QWidget,
)

from clone_site import CloneCancelled, clone_site


class CloneWorker(QObject):
    progress = Signal(int, int, str)
    message = Signal(str)
    succeeded = Signal(dict)
    failed = Signal(str)
    cancelled = Signal()
    finished = Signal()

    def __init__(self, url, output_dir):
        super().__init__()
        self.url = url
        self.output_dir = output_dir
        self._cancel_event = threading.Event()

    @Slot()
    def run(self):
        try:
            result = clone_site(
                self.url,
                self.output_dir,
                progress_callback=self.progress.emit,
                log_callback=self.message.emit,
                is_cancelled=self._cancel_event.is_set,
            )
            self.succeeded.emit(result)
        except CloneCancelled:
            self.cancelled.emit()
        except Exception as exc:
            self.failed.emit(str(exc))
        finally:
            self.finished.emit()

    def cancel(self):
        self._cancel_event.set()


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.worker = None
        self.thread = None
        self.last_output_dir = None
        self.close_when_finished = False
        self.setWindowTitle("Clone Sites")
        self.setMinimumSize(720, 520)
        self._build_ui()

    def _build_ui(self):
        root = QWidget()
        layout = QVBoxLayout(root)
        layout.setContentsMargins(28, 24, 28, 24)
        layout.setSpacing(12)

        title = QLabel("Clone Sites")
        title.setObjectName("title")
        subtitle = QLabel("Baixe uma página e seus recursos para visualizar localmente.")
        subtitle.setObjectName("subtitle")
        layout.addWidget(title)
        layout.addWidget(subtitle)

        layout.addWidget(QLabel("Endereço da página"))
        self.url_input = QLineEdit()
        self.url_input.setPlaceholderText("https://exemplo.com/pagina")
        self.url_input.returnPressed.connect(self.start_clone)
        layout.addWidget(self.url_input)

        layout.addWidget(QLabel("Pasta de destino"))
        output_row = QHBoxLayout()
        self.output_input = QLineEdit(str(Path.home() / "CloneSites"))
        self.browse_button = QPushButton("Escolher…")
        self.browse_button.clicked.connect(self.choose_output)
        output_row.addWidget(self.output_input, 1)
        output_row.addWidget(self.browse_button)
        layout.addLayout(output_row)

        self.progress = QProgressBar()
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setFormat("Pronto")
        layout.addWidget(self.progress)

        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        self.log.setPlaceholderText("O andamento da clonagem aparecerá aqui.")
        layout.addWidget(self.log, 1)

        buttons = QHBoxLayout()
        self.start_button = QPushButton("Clonar página")
        self.start_button.setObjectName("primary")
        self.start_button.clicked.connect(self.start_clone)
        self.cancel_button = QPushButton("Cancelar")
        self.cancel_button.setEnabled(False)
        self.cancel_button.clicked.connect(self.cancel_clone)
        self.open_button = QPushButton("Abrir pasta")
        self.open_button.setEnabled(False)
        self.open_button.clicked.connect(self.open_output)
        buttons.addWidget(self.start_button)
        buttons.addWidget(self.cancel_button)
        buttons.addStretch()
        buttons.addWidget(self.open_button)
        layout.addLayout(buttons)

        self.setCentralWidget(root)
        self.setStyleSheet("""
            QMainWindow, QWidget { background: #f7f8fb; color: #172033; font-size: 14px; }
            QLabel#title { font-size: 28px; font-weight: 700; color: #101828; }
            QLabel#subtitle { color: #667085; margin-bottom: 10px; }
            QLineEdit, QPlainTextEdit { background: white; border: 1px solid #d0d5dd;
                border-radius: 7px; padding: 9px; }
            QLineEdit:focus, QPlainTextEdit:focus { border: 1px solid #6d5dfc; }
            QPushButton { border: 1px solid #d0d5dd; background: white; border-radius: 7px;
                padding: 9px 16px; }
            QPushButton:hover:enabled { background: #f0f1f5; }
            QPushButton#primary { background: #6557e8; color: white; border: none; font-weight: 600; }
            QPushButton#primary:hover:enabled { background: #5547d7; }
            QPushButton:disabled { color: #98a2b3; background: #f2f4f7; }
            QProgressBar { border: 1px solid #d0d5dd; border-radius: 6px; background: white;
                text-align: center; min-height: 24px; }
            QProgressBar::chunk { background: #7f70f5; border-radius: 5px; }
        """)

    @Slot()
    def choose_output(self):
        selected = QFileDialog.getExistingDirectory(
            self, "Escolha a pasta de destino", self.output_input.text()
        )
        if selected:
            self.output_input.setText(selected)

    def _validated_values(self):
        url = self.url_input.text().strip()
        parsed = urlparse(url)
        if parsed.scheme not in ("http", "https") or not parsed.netloc:
            QMessageBox.warning(self, "Endereço inválido", "Informe uma URL completa, começando com http:// ou https://.")
            return None
        output = self.output_input.text().strip()
        if not output:
            QMessageBox.warning(self, "Pasta inválida", "Escolha uma pasta para salvar os arquivos.")
            return None
        return url, os.path.abspath(os.path.expanduser(output))

    @Slot()
    def start_clone(self):
        if self.thread and self.thread.isRunning():
            return
        values = self._validated_values()
        if not values:
            return
        url, output = values
        self.log.clear()
        self.last_output_dir = None
        self.open_button.setEnabled(False)
        self._set_running(True)
        self.progress.setRange(0, 0)
        self.progress.setFormat("Preparando…")

        self.thread = QThread(self)
        self.worker = CloneWorker(url, output)
        self.worker.moveToThread(self.thread)
        self.thread.started.connect(self.worker.run)
        self.worker.message.connect(self.log.appendPlainText)
        self.worker.progress.connect(self.update_progress)
        self.worker.succeeded.connect(self.clone_succeeded)
        self.worker.failed.connect(self.clone_failed)
        self.worker.cancelled.connect(self.clone_cancelled)
        self.worker.finished.connect(self.thread.quit)
        self.worker.finished.connect(self.worker.deleteLater)
        self.thread.finished.connect(self.thread.deleteLater)
        self.thread.finished.connect(self.worker_finished)
        self.thread.start()

    @Slot(int, int, str)
    def update_progress(self, completed, total, current_url):
        total = max(total, 1)
        self.progress.setRange(0, total)
        self.progress.setValue(min(completed, total))
        self.progress.setFormat(f"{completed} de {total} recursos")

    @Slot(dict)
    def clone_succeeded(self, result):
        self.last_output_dir = result["output_dir"]
        self.progress.setRange(0, 1)
        self.progress.setValue(1)
        self.progress.setFormat("Concluído")
        self.open_button.setEnabled(True)
        QMessageBox.information(self, "Clonagem concluída", f"Arquivos salvos em:\n{self.last_output_dir}")

    @Slot(str)
    def clone_failed(self, error):
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setFormat("Falha")
        self.log.appendPlainText(f"Erro: {error}")
        QMessageBox.critical(self, "Não foi possível clonar", error)

    @Slot()
    def clone_cancelled(self):
        self.progress.setRange(0, 1)
        self.progress.setValue(0)
        self.progress.setFormat("Cancelado")
        self.log.appendPlainText("Operação cancelada.")

    @Slot()
    def worker_finished(self):
        self._set_running(False)
        self.worker = None
        self.thread = None
        if self.close_when_finished:
            self.close()

    def _set_running(self, running):
        self.start_button.setEnabled(not running)
        self.url_input.setEnabled(not running)
        self.output_input.setEnabled(not running)
        self.browse_button.setEnabled(not running)
        self.cancel_button.setEnabled(running)

    @Slot()
    def cancel_clone(self):
        if self.worker:
            self.cancel_button.setEnabled(False)
            self.progress.setFormat("Cancelando…")
            self.worker.cancel()

    @Slot()
    def open_output(self):
        if self.last_output_dir:
            QDesktopServices.openUrl(QUrl.fromLocalFile(self.last_output_dir))

    def closeEvent(self, event):
        if self.thread and self.thread.isRunning():
            self.close_when_finished = True
            self.worker.cancel()
            self.cancel_button.setEnabled(False)
            self.progress.setFormat("Cancelando antes de fechar…")
            event.ignore()
            return
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Clone Sites")
    window = MainWindow()
    window.show()
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
