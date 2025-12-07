# core/element_data.py

import csv
from pathlib import Path


class Element:
    """
    Tek bir elementi temsil eder.
    """
    def __init__(self, name, symbol, atomic_number, radius, density, melt_point, vec, category):
        self.name = name
        self.symbol = symbol
        self.atomic_number = atomic_number
        self.radius = radius
        self.density = density
        self.melt_point = melt_point
        self.vec = vec
        self.category = category  # "metal" veya "nonmetal"


class ElementDatabase:
    """
    element_data.csv dosyasını yükler ve elementleri sembol üzerinden saklar.

    Kullanım:
        db = ElementDatabase("resources/element_data.csv")
        db.elements["Al"] → Element nesnesi
    """

    def __init__(self, csv_path: Path):
        if not csv_path.exists():
            raise FileNotFoundError(f"element_data.csv bulunamadı: {csv_path}")

        self.elements: dict[str, Element] = {}
        self._load(csv_path)

    # ----------------------------------------------------------
    # Element kategorisi belirleme
    # ----------------------------------------------------------
    METALS = {
        "Li","Mg","Sc","Ti","V","Cr","Mn","Fe","Co","Ni","Cu","Zn",
        "Ga","Zr","Nb","Mo","Ru","Ta","W","Al"
    }

    NONMETALS = {
        "Si","Ge","B"
    }

    def _infer_category(self, symbol: str) -> str:
        if symbol in self.METALS:
            return "metal"
        if symbol in self.NONMETALS:
            return "nonmetal"
        return "metal"

    # ----------------------------------------------------------
    # CSV Yükleyici
    # ----------------------------------------------------------
    def _load(self, csv_path: Path):
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)

            for row in reader:
                name = row["Element"]
                symbol = row["Element Symbol"]
                atomic_number = int(row["Atomic Number"])

                radius = float(row["Atomic Radius"])
                density = float(row["Density"])
                melt_point = float(row["Melting Point"])
                vec = float(row["VEC"])

                category = self._infer_category(symbol)

                element = Element(
                    name=name,
                    symbol=symbol,
                    atomic_number=atomic_number,
                    radius=radius,
                    density=density,
                    melt_point=melt_point,
                    vec=vec,
                    category=category,
                )

                self.elements[symbol] = element

    # ----------------------------------------------------------
    # Yardımcı fonksiyonlar
    # ----------------------------------------------------------
    def get(self, symbol: str) -> Element:
        return self.elements[symbol]

    def all_symbols(self):
        return list(self.elements.keys())
