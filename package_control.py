#!/usr/bin/env python3
import os
import sys
import subprocess
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QTextEdit, QLabel, QSystemTrayIcon, QMenu, QGroupBox, QGridLayout
)
from PyQt6.QtGui import QIcon, QAction, QFont
from PyQt6.QtCore import QProcess, Qt

ICON_PATH = os.path.expanduser("~/.local/share/package-control/icon.svg")

class PackageControl(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Package Control")
        self.setWindowIcon(QIcon(ICON_PATH))
        self.resize(780, 560)
        self.setMinimumSize(450, 350)

        # Native KDE dark/black hybrid styling
        self.setStyleSheet("""
            QMainWindow, QWidget {
                background-color: #0d0d0d;
                color: #f0f0f0;
            }
            QGroupBox {
                border: 1px solid #2a2a2a;
                border-radius: 6px;
                margin-top: 10px;
                font-weight: bold;
                color: #00e5ff;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
            QPushButton {
                background-color: #1a1a1a;
                border: 1px solid #333333;
                border-radius: 5px;
                padding: 8px 12px;
                color: #ffffff;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #262626;
                border: 1px solid #00e5ff;
            }
            QPushButton:pressed {
                background-color: #005f73;
            }
            QTextEdit {
                background-color: #050505;
                color: #00ff9d;
                border: 1px solid #222222;
                border-radius: 5px;
                font-family: monospace;
                font-size: 10pt;
            }
        """)

        self.process = QProcess(self)
        self.process.setProcessChannelMode(QProcess.ProcessChannelMode.MergedChannels)
        self.process.readyReadStandardOutput.connect(self.handle_stdout)
        self.process.finished.connect(self.process_finished)

        self.init_ui()
        self.init_tray()

    def init_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QVBoxLayout(central)

        # Status Header
        self.status_label = QLabel("Status: Ready")
        self.status_label.setStyleSheet("color: #00ff9d; font-weight: bold; font-size: 11pt;")
        main_layout.addWidget(self.status_label)

        # Update Group
        update_group = QGroupBox("System & Package Updates")
        update_layout = QGridLayout()
        
        btn_fast_upd = QPushButton("Fast Update (Official Repos)")
        btn_fast_upd.clicked.connect(lambda: self.run_cmd("Fast Update", "sudo pacman -Syu --noconfirm"))
        
        btn_full_upd = QPushButton("Full System Update (Repos + AUR)")
        btn_full_upd.clicked.connect(lambda: self.run_cmd("Full Update", "paru -Syu --noconfirm"))

        btn_garuda_upd = QPushButton("Garuda Native Update")
        btn_garuda_upd.clicked.connect(lambda: self.run_cmd("Garuda Update", "garuda-update --noconfirm"))

        update_layout.addWidget(btn_fast_upd, 0, 0)
        update_layout.addWidget(btn_full_upd, 0, 1)
        update_layout.addWidget(btn_garuda_upd, 0, 2)
        update_group.setLayout(update_layout)
        main_layout.addWidget(update_group)

        # Clean Group
        clean_group = QGroupBox("Safe System & Cache Cleaning")
        clean_layout = QGridLayout()

        btn_fast_clean = QPushButton("Fast Clean (Keep 2 Versions)")
        btn_fast_clean.clicked.connect(lambda: self.run_cmd("Fast Clean", "sudo paccache -rk2 && paru -Sc --noconfirm"))

        btn_full_clean = QPushButton("Full Clean (Orphans + Caches + Logs)")
        btn_full_clean.clicked.connect(lambda: self.run_cmd(
            "Full Clean",
            "sudo pacman -Rns $(pacman -Qtdq) --noconfirm 2>/dev/null; sudo paccache -rk1; paru -Scc --noconfirm; rm -rf ~/.cache/paru/clone/*; sudo journalctl --vacuum-time=7d"
        ))

        btn_aur_clean = QPushButton("Clean AUR Build Cache Only")
        btn_aur_clean.clicked.connect(lambda: self.run_cmd("AUR Clean", "rm -rf ~/.cache/paru/clone/* && paru -Sc --noconfirm"))

        clean_layout.addWidget(btn_fast_clean, 0, 0)
        clean_layout.addWidget(btn_full_clean, 0, 1)
        clean_layout.addWidget(btn_aur_clean, 0, 2)
        clean_group.setLayout(clean_layout)
        main_layout.addWidget(clean_group)

        # Maintenance & Fixes Group
        fix_group = QGroupBox("Garuda Health & System Fixes")
        fix_layout = QGridLayout()

        btn_health = QPushButton("Garuda Health Check")
        btn_health.clicked.connect(lambda: self.run_cmd("Garuda Health", "sudo garuda-health"))

        btn_full_fix = QPushButton("Full Fix (DB Lock, Keys & Mirrors)")
        btn_full_fix.clicked.connect(lambda: self.run_cmd(
            "Full Fix",
            "sudo rm -f /var/lib/pacman/db.lck && sudo pacman-key --init && sudo pacman-key --populate archlinux garuda && sudo pacman -Syyu --noconfirm"
        ))

        btn_stop = QPushButton("Stop Current Task")
        btn_stop.setStyleSheet("background-color: #4a0e0e; border-color: #ff4d4d;")
        btn_stop.clicked.connect(self.stop_process)

        fix_layout.addWidget(btn_health, 0, 0)
        fix_layout.addWidget(btn_full_fix, 0, 1)
        fix_layout.addWidget(btn_stop, 0, 2)
        fix_group.setLayout(fix_layout)
        main_layout.addWidget(fix_group)

        # Output Console
        self.console = QTextEdit()
        self.console.setReadOnly(True)
        main_layout.addWidget(self.console)

    def init_tray(self):
        self.tray = QSystemTrayIcon(QIcon(ICON_PATH), self)
        tray_menu = QMenu()

        show_action = QAction("Open Package Control", self)
        show_action.triggered.connect(self.showNormal)

        upd_action = QAction("Quick Full Update", self)
        upd_action.triggered.connect(lambda: self.run_cmd("Full Update", "paru -Syu --noconfirm"))

        clean_action = QAction("Quick Fast Clean", self)
        clean_action.triggered.connect(lambda: self.run_cmd("Fast Clean", "sudo paccache -rk2"))

        quit_action = QAction("Exit", self)
        quit_action.triggered.connect(QApplication.instance().quit)

        tray_menu.addAction(show_action)
        tray_menu.addAction(upd_action)
        tray_menu.addAction(clean_action)
        tray_menu.addSeparator()
        tray_menu.addAction(quit_action)

        self.tray.setContextMenu(tray_menu)
        self.tray.activated.connect(self.tray_clicked)
        self.tray.show()

    def tray_clicked(self, reason):
        if reason == QSystemTrayIcon.ActivationReason.Trigger:
            if self.isVisible():
                self.hide()
            else:
                self.showNormal()
                self.activateWindow()

    def notify(self, title, message):
        subprocess.run(["notify-send", "-i", ICON_PATH, title, message])

    def run_cmd(self, task_name, cmd):
        if self.process.state() != QProcess.ProcessState.NotRunning:
            self.console.append("\n[!] A task is already running. Please wait or stop it.\n")
            return
        self.current_task = task_name
        self.status_label.setText(f"Status: Running {task_name}...")
        self.status_label.setStyleSheet("color: #ffbe0b; font-weight: bold; font-size: 11pt;")
        self.console.clear()
        self.console.append(f">>> Executing: {cmd}\n")
        self.notify("Package Control", f"Started: {task_name}")
        self.process.start("bash", ["-c", cmd])

    def handle_stdout(self):
        data = self.process.readAllStandardOutput().data().decode("utf-8", errors="replace")
        self.console.moveCursor(self.console.textCursor().MoveOperation.End)
        self.console.insertPlainText(data)
        self.console.moveCursor(self.console.textCursor().MoveOperation.End)

    def process_finished(self, exit_code, exit_status):
        if exit_code == 0:
            self.status_label.setText(f"Status: {self.current_task} Completed Successfully")
            self.status_label.setStyleSheet("color: #00ff9d; font-weight: bold; font-size: 11pt;")
            self.notify("Package Control", f"Completed: {self.current_task}")
        else:
            self.status_label.setText(f"Status: {self.current_task} Finished with Code {exit_code}")
            self.status_label.setStyleSheet("color: #ff4d4d; font-weight: bold; font-size: 11pt;")
            self.notify("Package Control", f"Attention needed on: {self.current_task}")

    def stop_process(self):
        if self.process.state() != QProcess.ProcessState.NotRunning:
            self.process.kill()
            self.console.append("\n[!] Task stopped by user.\n")
            self.status_label.setText("Status: Stopped")

    def closeEvent(self, event):
        event.ignore()
        self.hide()
        self.notify("Package Control", "Minimized to system tray.")

if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setQuitOnLastWindowClosed(False)
    window = PackageControl()
    window.show()
    sys.exit(app.exec())
