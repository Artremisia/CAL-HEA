# ui/element_card.py
from PySide6.QtWidgets import QWidget, QLabel, QVBoxLayout
from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QMouseEvent


class ElementCard(QWidget):
    clicked = Signal(str)  # tıklanınca sembol gönderir

    def __init__(self, symbol: str, atomic_number: int, radius: float,
                 category: str, parent=None):
        """
        symbol: "Al"
        atomic_number: 13
        radius: float (nm)
        category: "metal", "nonmetal" veya "ghost"
        """
        super().__init__(parent)

        self.symbol = symbol
        self.atomic_number = atomic_number
        self.radius = radius
        self.category = category
        self.selected = False

        # Biraz küçültelim
        self.setFixedSize(48, 60)

        # Renk
        if self.category == "metal":
            self.base_color = "#4DA3FF"   # mavi
        elif self.category == "nonmetal":
            self.base_color = "#7ED957"   # yeşil
        else:  # ghost
            self.base_color = "#555555"

        self._build_ui()
        self._update_style()

    # -------------------------------------------------------
    # UI
    # -------------------------------------------------------
    def _build_ui(self):
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignCenter)
        layout.setContentsMargins(3, 3, 3, 3)
        layout.setSpacing(1)

        # Atom numarası
        self.lbl_num = QLabel(str(self.atomic_number) if self.atomic_number else "")
        self.lbl_num.setAlignment(Qt.AlignLeft | Qt.AlignTop)
        self.lbl_num.setStyleSheet("font-size: 9px;")

        # Sembol
        self.lbl_symbol = QLabel(self.symbol)
        self.lbl_symbol.setAlignment(Qt.AlignCenter)
        self.lbl_symbol.setStyleSheet("font-size: 15px; font-weight: bold;")

        # Yarıçap bilgisi (ghost için boş bırakabiliriz)
        if self.radius > 0:
            rad_text = f"{self.radius:.3f} nm"
        else:
            rad_text = ""
        self.lbl_radius = QLabel(rad_text)
        self.lbl_radius.setAlignment(Qt.AlignCenter)
        self.lbl_radius.setStyleSheet("font-size: 8px;")

        layout.addWidget(self.lbl_num)
        layout.addWidget(self.lbl_symbol)
        layout.addWidget(self.lbl_radius)

    # -------------------------------------------------------
    # Stil
    # -------------------------------------------------------
    def _update_style(self):
        border = "2px solid #FFD700" if self.selected else "1px solid #222"

        self.setStyleSheet(f"""
            QWidget {{
                background-color: {self.base_color};
                border-radius: 5px;
                border: {border};
            }}
        """)

    # -------------------------------------------------------
    # Mouse
    # -------------------------------------------------------
    def mousePressEvent(self, event: QMouseEvent):
        # ghost kartı zaten disabled ekleyeceğiz, ama yine de kontrol:
        if not self.isEnabled():
            return

        if event.button() == Qt.LeftButton:
            self.selected = not self.selected
            self._update_style()
            if self.symbol:
                self.clicked.emit(self.symbol)

        super().mousePressEvent(event)
