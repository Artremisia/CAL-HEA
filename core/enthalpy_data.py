# core/enthalpy_data.py

import csv
from pathlib import Path
from typing import Dict, Tuple


class BinaryEnthalpyMatrix:
    """
    pair_data.csv içinden ΔH_mix (kJ/mol) tablosunu okur.

    Beklenen CSV formatı:
        Pair,ΔHmixAB
        Al-Ti,-30.0
        Al-V,-16.0
        Al-Cr,-10.0
        ...

    İçeride şu şekilde saklar:
        self.H[("Al", "Ti")] = -30.0
        self.H[("Ti", "Al")] = -30.0   # simetrik
    """

    def __init__(self, csv_path: Path):
        if not csv_path.exists():
            raise FileNotFoundError(f"pair_data.csv bulunamadı: {csv_path}")

        self.H: Dict[Tuple[str, str], float] = {}
        self._load(csv_path)

    # ----------------------------------------------------------
    # CSV yükleme
    # ----------------------------------------------------------
    def _load(self, csv_path: Path):
        with open(csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                pair_str = row["Pair"]              # örn. "Al-Ti"
                value = float(row["ΔHmixAB"])       # kJ/mol

                parts = [p.strip() for p in pair_str.split("-")]
                if len(parts) != 2:
                    # bozuk satır varsa atla
                    continue

                a, b = parts  # "Al", "Ti"
                # simetrik olarak kaydet
                self.H[(a, b)] = value
                self.H[(b, a)] = value

    # ----------------------------------------------------------
    # Lookup
    # ----------------------------------------------------------
    def get(self, a: str, b: str) -> float:
        """
        ΔH_mix^{ab} (kJ/mol) döndürür.
        a == b ise 0 kabul edilir.
        Pair yoksa 0.0 döner (bu fiziksel olarak eksik tablodur ama
        kod patlamasın diye böyle).
        """
        if a == b:
            return 0.0
        return self.H.get((a, b), 0.0)
