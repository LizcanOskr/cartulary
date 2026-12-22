import os
import sys
from pathlib import Path

from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QAction, QIcon
from PySide6.QtWidgets import (
    QApplication, QCheckBox, QComboBox, QFileDialog, QFrame, QGridLayout,
    QGroupBox, QHBoxLayout, QLabel, QLineEdit, QMainWindow, QMessageBox,
    QPushButton, QScrollArea, QSizePolicy, QSpinBox, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget, QHeaderView, QDialog,
    QDialogButtonBox, QFormLayout
)

from .config import load_config, save_config, default_config, CONFIG_FILE
from .organizer import scan, move_file, human_size
from . import __version__, __appname__


APP_STYLE = """
QMainWindow, QWidget { background: #f6f7fb; color: #1f2430; font-size: 13px; }
QGroupBox { font-weight: 600; border: 1px solid #d9deea; border-radius: 10px; margin-top: 10px; padding-top: 10px; background: #ffffff; }
QGroupBox::title { subcontrol-origin: margin; left: 12px; padding: 0 4px; }
QPushButton { background: #2f6fed; color: white; border: none; border-radius: 8px; padding: 8px 14px; font-weight: 600; }
QPushButton:hover { background: #255fd0; }
QPushButton:disabled { background: #b9c7e6; color: #eef2fa; }
QPushButton.secondary { background: #e9edf6; color: #1f2430; border: 1px solid #d2d9e8; }
QPushButton.secondary:hover { background: #dde4f2; }
QPushButton.danger { background: #d9534f; }
QLineEdit, QSpinBox, QComboBox { background: #fff; border: 1px solid #ccd5e6; border-radius: 6px; padding: 6px; }
QTableWidget { background: #fff; border: 1px solid #d9deea; border-radius: 8px; gridline-color: #edf0f6; }
QHeaderView::section { background: #f0f3f9; border: none; border-bottom: 1px solid #d9deea; padding: 6px; font-weight: 600; }
QLabel.muted { color: #5e6b85; }
QLabel.title { font-size: 20px; font-weight: 700; color: #182033; }
QLabel.badge { background: #e8f0ff; color: #2f6fed; border-radius: 10px; padding: 2px 8px; font-weight: 600; }
"""


class CategoryRow(QWidget):
    def __init__(self, name: str, path: str, extensions: list[str], parent=None):
        super().__init__(parent)
        self.name = name
        self.extensions = extensions
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        self.label = QLabel(name)
        self.label.setMinimumWidth(110)
        self.label.setToolTip(", ".join(extensions))
        self.path_edit = QLineEdit(path)
        self.path_edit.setPlaceholderText("Selecciona la carpeta de destino...")
        self.browse = QPushButton("Elegir...")
        self.browse.setProperty("class", "secondary")
        self.browse.setObjectName("secondary")
        self.browse.setStyleSheet("background:#e9edf6;color:#1f2430;border:1px solid #d2d9e8;")
        self.browse.clicked.connect(self.pick)
        layout.addWidget(self.label)
        layout.addWidget(self.path_edit, 1)
        layout.addWidget(self.browse)

    def pick(self):
        start = self.path_edit.text().strip() or str(Path.home())
        d = QFileDialog.getExistingDirectory(self, f"Destino para {self.name}", start)
        if d:
            self.path_edit.setText(d)

    def value(self) -> dict:
        return {"name": self.name, "path": self.path_edit.text().strip(), "extensions": self.extensions}


class SettingsDialog(QDialog):
    def __init__(self, cfg: dict, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Configuración - Cartulary")
        self.resize(760, 560)
        self.cfg = cfg
        root = QVBoxLayout(self)

        info = QLabel("Elige las rutas de destino (por ejemplo tu Google Drive montado). Solo se moverán archivos con la antigüedad mínima indicada.")
        info.setWordWrap(True)
        info.setStyleSheet("color:#5e6b85;")
        root.addWidget(info)

        src_group = QGroupBox("Carpetas a organizar (solo lectura hasta que pulses Organizar)")
        src_layout = QGridLayout(src_group)
        self.source_edits = []
        for i, src in enumerate(cfg.get("sources", [])):
            le = QLineEdit(src)
            btn = QPushButton("Elegir...")
            btn.setStyleSheet("background:#e9edf6;color:#1f2430;border:1px solid #d2d9e8;")
            btn.clicked.connect(lambda _, e=le, idx=i: self.pick_source(e))
            src_layout.addWidget(QLabel(f"Origen {i+1}"), i, 0)
            src_layout.addWidget(le, i, 1)
            src_layout.addWidget(btn, i, 2)
            self.source_edits.append(le)
        # ensure at least 2
        while len(self.source_edits) < 2:
            i = len(self.source_edits)
            le = QLineEdit("")
            btn = QPushButton("Elegir...")
            btn.setStyleSheet("background:#e9edf6;color:#1f2430;border:1px solid #d2d9e8;")
            btn.clicked.connect(lambda _, e=le: self.pick_source(e))
            src_layout.addWidget(QLabel(f"Origen {i+1}"), i, 0)
            src_layout.addWidget(le, i, 1)
            src_layout.addWidget(btn, i, 2)
            self.source_edits.append(le)
        root.addWidget(src_group)

        age_row = QHBoxLayout()
        age_row.addWidget(QLabel("Organizar solo archivos con al menos"))
        self.age_spin = QSpinBox()
        self.age_spin.setRange(1, 3650)
        self.age_spin.setValue(int(cfg.get("min_age_days", 7)))
        age_row.addWidget(self.age_spin)
        age_row.addWidget(QLabel("días de antigüedad"))
        age_row.addStretch(1)
        root.addLayout(age_row)

        cat_group = QGroupBox("Destino por tipo de archivo")
        cat_layout = QVBoxLayout(cat_group)
        self.cat_rows = []
        for cat in cfg.get("categories", []):
            row = CategoryRow(cat.get("name", ""), cat.get("path", ""), cat.get("extensions", []))
            self.cat_rows.append(row)
            cat_layout.addWidget(row)
        root.addWidget(cat_group)

        des_group = QGroupBox("Desván (archivos sin categoría)")
        des_layout = QHBoxLayout(des_group)
        self.desvan_edit = QLineEdit(cfg.get("desvan_path", ""))
        self.desvan_edit.setPlaceholderText("Carpeta para archivos sin categorizar...")
        des_btn = QPushButton("Elegir...")
        des_btn.setStyleSheet("background:#e9edf6;color:#1f2430;border:1px solid #d2d9e8;")
        des_btn.clicked.connect(self.pick_desvan)
        des_layout.addWidget(self.desvan_edit, 1)
        des_layout.addWidget(des_btn)
        root.addWidget(des_group)

        root.addStretch(1)

        buttons = QDialogButtonBox(QDialogButtonBox.Save | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        root.addWidget(buttons)

    def pick_source(self, edit: QLineEdit):
        start = edit.text().strip() or str(Path.home())
        d = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta origen", start)
        if d:
            edit.setText(d)

    def pick_desvan(self):
        start = self.desvan_edit.text().strip() or str(Path.home())
        d = QFileDialog.getExistingDirectory(self, "Seleccionar carpeta Desván", start)
        if d:
            self.desvan_edit.setText(d)

    def result_config(self) -> dict:
        sources = [e.text().strip() for e in self.source_edits if e.text().strip()]
        return {
            "sources": sources,
            "min_age_days": int(self.age_spin.value()),
            "categories": [r.value() for r in self.cat_rows],
            "desvan_path": self.desvan_edit.text().strip(),
        }


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.cfg = load_config()
        self.entries = []
        self.setWindowTitle(f"{__appname__} — Organizador de archivos")
        self.resize(1100, 700)

        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(18, 18, 18, 18)
        root.setSpacing(12)

        header = QHBoxLayout()
        title_col = QVBoxLayout()
        title = QLabel("Cartulary")
        title.setStyleSheet("font-size:24px;font-weight:800;color:#182033;")
        subtitle = QLabel("Organiza Escritorio y Descargas. Solo lectura hasta que tú pulses «Organizar».")
        subtitle.setStyleSheet("color:#5e6b85;")
        title_col.addWidget(title)
        title_col.addWidget(subtitle)
        header.addLayout(title_col, 1)

        self.settings_btn = QPushButton("Configuración")
        self.settings_btn.setStyleSheet("background:#e9edf6;color:#1f2430;border:1px solid #d2d9e8;padding:8px 14px;border-radius:8px;font-weight:600;")
        self.settings_btn.clicked.connect(self.open_settings)
        self.about_btn = QPushButton("Acerca de")
        self.about_btn.setStyleSheet("background:#e9edf6;color:#1f2430;border:1px solid #d2d9e8;padding:8px 14px;border-radius:8px;font-weight:600;")
        self.about_btn.clicked.connect(self.show_about)
        header.addWidget(self.settings_btn)
        header.addWidget(self.about_btn)
        root.addLayout(header)

        info_bar = QHBoxLayout()
        self.status_label = QLabel("")
        self.status_label.setStyleSheet("color:#5e6b85;")
        info_bar.addWidget(self.status_label, 1)
        self.scan_btn = QPushButton("Escanear")
        self.scan_btn.setStyleSheet("background:#e9edf6;color:#1f2430;border:1px solid #d2d9e8;padding:8px 14px;border-radius:8px;font-weight:600;")
        self.scan_btn.clicked.connect(self.do_scan)
        self.organize_btn = QPushButton("Organizar ahora")
        self.organize_btn.clicked.connect(self.do_organize)
        info_bar.addWidget(self.scan_btn)
        info_bar.addWidget(self.organize_btn)
        root.addLayout(info_bar)

        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(["Archivo", "Origen", "Antigüedad", "Tamaño", "Categoría / Destino", "Estado"])
        self.table.horizontalHeader().setSectionResizeMode(0, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(1, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(2, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(3, QHeaderView.ResizeToContents)
        self.table.horizontalHeader().setSectionResizeMode(4, QHeaderView.Stretch)
        self.table.horizontalHeader().setSectionResizeMode(5, QHeaderView.ResizeToContents)
        self.table.setSelectionBehavior(QTableWidget.SelectRows)
        self.table.setEditTriggers(QTableWidget.NoEditTriggers)
        self.table.verticalHeader().setVisible(False)
        root.addWidget(self.table, 1)

        footer = QLabel("Firmado por una IA · Beta 0.1.0 · No organiza nada automáticamente")
        footer.setStyleSheet("color:#7a869e; font-size: 11px;")
        footer.setAlignment(Qt.AlignCenter)
        root.addWidget(footer)

        self.refresh_status()
        self.do_scan()

    def refresh_status(self):
        sources = ", ".join(self.cfg.get("sources", [])) or "(sin configurar)"
        days = self.cfg.get("min_age_days", 7)
        self.status_label.setText(f"Orígenes: {sources}  ·  Antigüedad mínima: {days} días  ·  Config: {CONFIG_FILE}")

    def open_settings(self):
        dlg = SettingsDialog(self.cfg, self)
        if dlg.exec() == QDialog.Accepted:
            self.cfg = dlg.result_config()
            save_config(self.cfg)
            self.refresh_status()
            self.do_scan()

    def show_about(self):
        QMessageBox.information(self, f"Acerca de {__appname__}",
            f"<b>{__appname__}</b> {__version__} (beta)<br><br>"
            "Organizador simple de archivos para Escritorio y Descargas.<br>"
            "Solo mueve archivos con la antigüedad mínima configurada (por defecto 7 días).<br>"
            "Las rutas de destino las eliges tú (por ejemplo tu Google Drive montado).<br><br>"
            "<b>No organiza nada automáticamente:</b> solo lee y muestra; organiza cuando tú lo pides.<br><br>"
            "<i>Firmado por una IA.</i>"
        )

    def do_scan(self):
        self.entries = scan(self.cfg.get("sources", []), self.cfg.get("categories", []), int(self.cfg.get("min_age_days", 7)))
        self.table.setRowCount(0)
        for e in self.entries:
            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(e.name))
            self.table.setItem(row, 1, QTableWidgetItem(str(e.path.parent)))
            self.table.setItem(row, 2, QTableWidgetItem(f"{e.age_days} días"))
            self.table.setItem(row, 3, QTableWidgetItem(human_size(e.size)))
            if e.category and e.destination:
                dest_text = f"{e.category} → {e.destination}"
            elif e.category and not e.destination:
                dest_text = f"{e.category} → (sin ruta configurada)"
            else:
                dest_text = "Sin categoría (se preguntará)"
            self.table.setItem(row, 4, QTableWidgetItem(dest_text))
            self.table.setItem(row, 5, QTableWidgetItem("Pendiente"))
        self.status_label.setText(
            f"{len(self.entries)} archivo(s) candidatos (>= {self.cfg.get('min_age_days', 7)} días). "
            f"Orígenes: {', '.join(self.cfg.get('sources', [])) or '(sin configurar)'}"
        )
        self.organize_btn.setEnabled(len(self.entries) > 0)

    def _configured_destinations(self) -> list[tuple[str, str]]:
        dests = []
        for c in self.cfg.get("categories", []):
            p = (c.get("path") or "").strip()
            if p:
                dests.append((c.get("name", "Categoría"), p))
        desvan = (self.cfg.get("desvan_path") or "").strip()
        if desvan:
            dests.append(("Desván", desvan))
        # unique by path preserving order
        seen = set()
        out = []
        for name, p in dests:
            if p not in seen:
                seen.add(p)
                out.append((name, p))
        return out

    def _ask_destination(self, entry) -> str | None:
        dests = self._configured_destinations()
        if not dests:
            QMessageBox.warning(self, "Sin rutas configuradas",
                "No hay rutas de destino configuradas. Abre Configuración y elige rutas (incluido el Desván).")
            return None
        dlg = QDialog(self)
        dlg.setWindowTitle("Archivo sin categoría")
        dlg.resize(560, 180)
        lay = QVBoxLayout(dlg)
        lay.addWidget(QLabel(f"El archivo no encaja con ningún filtro:\n\n<b>{entry.name}</b>\n\nElige dónde guardarlo:"))
        combo = QComboBox()
        for name, p in dests:
            combo.addItem(f"{name}  —  {p}", p)
        lay.addWidget(combo)
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(dlg.accept)
        buttons.rejected.connect(dlg.reject)
        lay.addWidget(buttons)
        if dlg.exec() == QDialog.Accepted:
            return combo.currentData()
        return None

    def do_organize(self):
        if not self.entries:
            QMessageBox.information(self, "Nada que organizar", "No hay archivos candidatos. Pulsa Escanear.")
            return

        dests = self._configured_destinations()
        missing = [c.get("name") for c in self.cfg.get("categories", []) if not (c.get("path") or "").strip()]
        # allow organizing even if some categories missing, but unmatched will need desvan/options; warn if nothing configured
        if not dests:
            QMessageBox.warning(self, "Configura destinos",
                "Antes de organizar debes configurar al menos una ruta de destino (y el Desván) en Configuración.")
            self.open_settings()
            return

        if missing:
            reply = QMessageBox.question(self, "Rutas sin configurar",
                "Estas categorías no tienen ruta configurada:\n- " + "\n- ".join(missing) +
                "\n\nLos archivos de esas categorías se tratarán como 'sin categoría' y se te preguntará. ¿Continuar?",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply != QMessageBox.Yes:
                return

        reply = QMessageBox.question(self, "Confirmar organización",
            f"Se van a mover {len(self.entries)} archivo(s) con >= {self.cfg.get('min_age_days',7)} días de antigüedad.\n\n"
            "Esta acción mueve archivos (no copia). ¿Continuar?",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply != QMessageBox.Yes:
            return

        moved = 0
        errors = 0
        skipped = 0
        for row, entry in enumerate(self.entries):
            if entry.status == "moved":
                continue
            dest = entry.destination
            if not dest:
                # unmatched or category without path -> ask user
                chosen = self._ask_destination(entry)
                if not chosen:
                    entry.status = "skipped"
                    entry.message = "Omitido por el usuario"
                    skipped += 1
                    self.table.setItem(row, 5, QTableWidgetItem("Omitido"))
                    continue
                dest = chosen
            move_file(entry, dest)
            self.table.setItem(row, 5, QTableWidgetItem("Movido" if entry.status == "moved" else f"Error: {entry.message}"))
            if entry.category:
                self.table.setItem(row, 4, QTableWidgetItem(f"{entry.category} → {entry.destination}"))
            else:
                self.table.setItem(row, 4, QTableWidgetItem(f"Manual → {entry.destination}"))
            if entry.status == "moved":
                moved += 1
            else:
                errors += 1
            QApplication.processEvents()

        QMessageBox.information(self, "Organización completada",
            f"Resultado:\n- Movidos: {moved}\n- Omitidos: {skipped}\n- Errores: {errors}")
        # rescan to reflect reality
        self.do_scan()


def main():
    app = QApplication(sys.argv)
    app.setApplicationName(__appname__)
    app.setOrganizationName("cartulary")
    app.setStyleSheet(APP_STYLE)
    w = MainWindow()
    w.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
