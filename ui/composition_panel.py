# ui/composition_panel.py

from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QTableWidget, QTableWidgetItem,
    QDoubleSpinBox, QPushButton, QHeaderView
)
from PySide6.QtCore import Qt


class CompositionPanel(QWidget):
    """
    Kullanıcı periyodik tablodan element seçtikçe
    burada mol fraksiyonları ayarlanır.
    """

    def __init__(self, parent=None):
        super().__init__(parent)

        self.selected_elements = []        # ["Al", "Ti", ...]
        self.inputs = {}                   # symbol → QDoubleSpinBox

        self._build_ui()

    # ------------------------------------------------------
    # UI
    # ------------------------------------------------------
    def _build_ui(self):
        layout = QVBoxLayout(self)

        title = QLabel("Alloy Composition")
        title.setStyleSheet("font-size: 16px; font-weight: bold;")
        layout.addWidget(title)

        self.table = QTableWidget(0, 2)
        self.table.setHorizontalHeaderLabels(["Element", "Mol Fraction (xᵢ)"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        layout.addWidget(self.table)

        # Normalize button
        self.norm_button = QPushButton("Normalize to 1.00")
        self.norm_button.clicked.connect(self._normalize)
        layout.addWidget(self.norm_button)

        # Total Value
        self.total_label = QLabel("Total = 0.00")
        self.total_label.setAlignment(Qt.AlignRight)
        layout.addWidget(self.total_label)

    # ------------------------------------------------------
    # Periyodik tablodan tıklama → element ekle
    # ------------------------------------------------------
    def add_element(self, symbol: str):
        if symbol in self.selected_elements:
            return

        self.selected_elements.append(symbol)
        self._rebuild()

    # ------------------------------------------------------
    # Element listesi güncellendiğinde tabloyu yeniden kur
    # ------------------------------------------------------
    def _rebuild(self):
        self.table.setRowCount(len(self.selected_elements))
        self.inputs.clear()

        for row, sym in enumerate(self.selected_elements):
            self.table.setItem(row, 0, QTableWidgetItem(sym))

            sb = QDoubleSpinBox()
            sb.setRange(0, 1)
            sb.setDecimals(3)
            sb.setSingleStep(0.01)
            sb.setValue(1.0 / len(self.selected_elements))
            sb.valueChanged.connect(self._update_total)

            self.table.setCellWidget(row, 1, sb)
            self.inputs[sym] = sb

        self._update_total()

    # ------------------------------------------------------
    # Mol fraksiyonlarının toplamını hesapla
    # ------------------------------------------------------
    def _update_total(self):
        total = sum(sb.value() for sb in self.inputs.values())
        self.total_label.setText(f"Total = {total:.3f}")

    # ------------------------------------------------------
    # Normalize butonu → toplamı 1.00 yap
    # ------------------------------------------------------
    def _normalize(self):
        total = sum(sb.value() for sb in self.inputs.values())
        if total <= 0:
            return

        for sb in self.inputs.values():
            sb.setValue(sb.value() / total)

        self._update_total()

    # ------------------------------------------------------
    # Calculation engine için çıktı
    # ------------------------------------------------------
    def get_composition(self):
        """
        Returns:
          dict → { "Al": 0.25, "Ti": 0.25, ... }
        """
        comp = {sym: self.inputs[sym].value() for sym in self.selected_elements}
        total = sum(comp.values())
        if total > 0:
            comp = {k: v / total for k, v in comp.items()}
        return comp
    # ------------------------------------------------------
    # Kompozisyonu tamamen temizle
    # ------------------------------------------------------
    def clear(self):
    
        self.selected_elements.clear()
        self.inputs.clear()

        self.table.setRowCount(0)
        self.total_label.setText("Total = 0.000")
