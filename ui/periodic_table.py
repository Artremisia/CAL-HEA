from PySide6.QtWidgets import QWidget, QGridLayout, QLabel
from PySide6.QtCore import Signal, Qt

from ui.element_card import ElementCard


# ----------------------------------------------------------------------
# TAM PERİYODİK TABLO (Lantanitler 57–71, Aktinitler 89–103 hariç)
# 18 sütunluk grid
# ----------------------------------------------------------------------

FULL_PERIODIC_GRID = [
    # Period 1
    [1] + [None]*16 + [2],

    # Period 2
    [3, 4] + [None]*10 + [5, 6, 7, 8, 9, 10],

    # Period 3
    [11, 12] + [None]*10 + [13, 14, 15, 16, 17, 18],

    # Period 4
    [19, 20, 21, 22, 23, 24, 25, 26, 27, 28, 29, 30,
     31, 32, 33, 34, 35, 36],

    # Period 5
    [37, 38, 39, 40, 41, 42, 43, 44, 45, 46, 47, 48,
     49, 50, 51, 52, 53, 54],

    # Period 6 – 57–71 atlandı
    [55, 56, None] +
    [72, 73, 74, 75, 76, 77, 78, 79, 80] +
    [81, 82, 83, 84, 85, 86],

    # Period 7 – 89–103 atlandı
    [87, 88, None] +
    [104, 105, 106, 107, 108, 109, 110,
     111, 112] +
    [113, 114, 115, 116, 117, 118],
]


# ----------------------------------------------------------------------
# Atom numarası → sembol (gri kartlarda gözükecek)
# ----------------------------------------------------------------------

ELEMENT_SYMBOLS = {
    1:"H", 2:"He",
    3:"Li",4:"Be",5:"B",6:"C",7:"N",8:"O",9:"F",10:"Ne",
    11:"Na",12:"Mg",13:"Al",14:"Si",15:"P",16:"S",17:"Cl",18:"Ar",
    19:"K",20:"Ca",21:"Sc",22:"Ti",23:"V",24:"Cr",25:"Mn",26:"Fe",
    27:"Co",28:"Ni",29:"Cu",30:"Zn",31:"Ga",32:"Ge",33:"As",34:"Se",
    35:"Br",36:"Kr",37:"Rb",38:"Sr",39:"Y",40:"Zr",41:"Nb",42:"Mo",
    43:"Tc",44:"Ru",45:"Rh",46:"Pd",47:"Ag",48:"Cd",
    49:"In",50:"Sn",51:"Sb",52:"Te",53:"I",54:"Xe",
    55:"Cs",56:"Ba",
    72:"Hf",73:"Ta",74:"W",75:"Re",76:"Os",77:"Ir",78:"Pt",79:"Au",80:"Hg",
    81:"Tl",82:"Pb",83:"Bi",84:"Po",85:"At",86:"Rn",
    87:"Fr",88:"Ra",
    104:"Rf",105:"Db",106:"Sg",107:"Bh",108:"Hs",109:"Mt",
    110:"Ds",111:"Rg",112:"Cn",113:"Nh",114:"Fl",115:"Mc",
    116:"Lv",117:"Ts",118:"Og",
}


class PeriodicTable(QWidget):

    element_clicked = Signal(str)

    def __init__(self, element_db, parent=None):
        super().__init__(parent)
        self.element_db = element_db
        self.cards = {}
        self._build_ui()

    def _build_ui(self):
        grid = QGridLayout(self)
        grid.setSpacing(3)
        grid.setContentsMargins(6, 6, 6, 6)
        grid.setAlignment(Qt.AlignCenter)

        # element_data’yı atomic_number üzerinden map’le
        db_by_Z = {e.atomic_number: e for e in self.element_db.elements.values()}

        for row, row_data in enumerate(FULL_PERIODIC_GRID):
            for col, Z in enumerate(row_data):

                if Z is None:
                    spacer = QLabel("")
                    spacer.setFixedSize(48, 60)
                    grid.addWidget(spacer, row, col)
                    continue

                symbol = ELEMENT_SYMBOLS.get(Z, "")
                elem = db_by_Z.get(Z, None)

                if elem:
                    # CSV’de varsa aktif element
                    card = ElementCard(
                        symbol=elem.symbol,
                        atomic_number=elem.atomic_number,
                        radius=elem.radius,
                        category=elem.category,
                    )
                    card.clicked.connect(self._on_card_clicked)
                    self.cards[elem.symbol] = card
                else:
                    # CSV’de yoksa pasif gri element
                    card = ElementCard(
                        symbol=symbol,
                        atomic_number=Z,
                        radius=0.0,
                        category="ghost"
                    )
                    card.setEnabled(False)

                grid.addWidget(card, row, col)

    def _on_card_clicked(self, symbol):
        self.element_clicked.emit(symbol)
