# ui/main_window.py

from pathlib import Path

from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout,
    QLabel, QPushButton, QTextEdit, QSizePolicy
)
from PySide6.QtCore import Qt

from core.element_data import ElementDatabase
from core.enthalpy_data import BinaryEnthalpyMatrix
from core.regular_solution import analyze_alloy
from ui.periodic_table import PeriodicTable
from ui.composition_panel import CompositionPanel


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        self.setWindowTitle("CAL-HEA – Multicomponent HEA Analyzer")
        self.resize(1300, 750)

        # ------------------------------------------------------------------
        # 1) Veri tabanlarını yükle
        # ------------------------------------------------------------------
        root = Path(__file__).resolve().parent.parent
        resources_dir = root / "resources"

        element_csv = resources_dir / "element_data.csv"
        pair_csv = resources_dir / "pair_data.csv"

        self.element_db = ElementDatabase(element_csv)
        self.hmix_db = BinaryEnthalpyMatrix(pair_csv)

        # ------------------------------------------------------------------
        # 2) Ana layout
        # ------------------------------------------------------------------
        main_layout = QHBoxLayout(self)

        # ------------------------------------------------------------------
        # SOL PANEL: Periyodik tablo
        # ------------------------------------------------------------------
        left_layout = QVBoxLayout()
        left_layout.addWidget(QLabel("Periodic Table"))

        self.ptable = PeriodicTable(self.element_db)
        self.ptable.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.ptable.setMinimumSize(700, 400)
        self.ptable.element_clicked.connect(self.on_element_clicked)

        left_layout.addWidget(self.ptable)
        main_layout.addLayout(left_layout, 3)

        # ------------------------------------------------------------------
        # SAĞ PANEL: Kompozisyon ve Sonuçlar
        # ------------------------------------------------------------------
        right_layout = QVBoxLayout()

        # *** Kompozisyon paneli burada oluşturulacak ***
        self.comp_panel = CompositionPanel()
        right_layout.addWidget(self.comp_panel)
        # Clear Composition button
        self.btn_clear = QPushButton("Clear Composition")
        self.btn_clear.clicked.connect(self.clear_composition)
        right_layout.addWidget(self.btn_clear)

        # Hesapla butonu
        self.btn_analyze = QPushButton("Analyze Alloy")
        self.btn_analyze.clicked.connect(self.run_analysis)
        right_layout.addWidget(self.btn_analyze)

        # Sonuç kutusu
        right_layout.addWidget(QLabel("Results"))
        self.result_box = QTextEdit()
        self.result_box.setReadOnly(True)
        self.result_box.setStyleSheet("font-family: Consolas, monospace;")
        right_layout.addWidget(self.result_box, 1)

        main_layout.addLayout(right_layout, 2)

    # ----------------------------------------------------------------------
    # Periyodik tablodan element tıklanınca → kompozisyon paneline ekle
    # ----------------------------------------------------------------------
    def on_element_clicked(self, symbol: str):
        self.comp_panel.add_element(symbol)

    # ----------------------------------------------------------------------
    # ANALİZ
    # ----------------------------------------------------------------------
    def clear_composition(self):
        self.comp_panel.clear()
        self.result_box.clear()

        # periyodik tablodaki seçim çerçevelerini de kaldır
        for card in self.ptable.cards.values():
            card.selected = False
            card._update_style()
    # ------------------------------------------------------
    # Kompozisyonu tamamen temizle
    # ------------------------------------------------------
    def clear(self):
        self.selected_elements.clear()
        self.inputs.clear()

        self.table.setRowCount(0)
        self.total_label.setText("Total = 0.000")


    def run_analysis(self):
        comp = self.comp_panel.get_composition()
        if not comp:
            self.result_box.setPlainText("No elements selected or composition is zero.")
            return

        # Element özellik tablolarını hazırla
        radii = {}
        dens = {}
        vec = {}
        melts = {}

        for sym, elem in self.element_db.elements.items():
            radii[sym] = elem.radius
            dens[sym] = elem.density
            vec[sym] = elem.vec
            melts[sym] = elem.melt_point

        # Enthalpy tablosu
        if hasattr(self.hmix_db, "H"):
            H_pairs = self.hmix_db.H
        elif hasattr(self.hmix_db, "table"):
            H_pairs = self.hmix_db.table
        else:
            H_pairs = {}

        # Termodinamik analiz
        result = analyze_alloy(
            composition=comp,
            H_pairs=H_pairs,
            radii=radii,
            dens=dens,
            vec=vec,
            melting_points=melts,
            T_work=1000.0,
        )

        # ------------------------------------------------------------------
        # Sonucu formatla
        # ------------------------------------------------------------------
        lines = []

        lines.append("=== COMPOSITION ===")
        for sym, c in comp.items():
            lines.append(f"  {sym}: {c:.3f}")
        lines.append("")

        lines.append("=== THERMODYNAMIC PARAMETERS ===")
        lines.append(f"ΔH_mix      = {result['ΔH_mix_kJ']:.3f} kJ/mol")
        lines.append(f"ΔS_mix      = {result['ΔS_mix_JK']:.3f} J/mol·K")
        if result["T_c"] is not None:
            lines.append(f"T_c (mix)   = {result['T_c']:.1f} K")
        else:
            lines.append("T_c (mix)   = - (not defined)")
        lines.append(f"δ (mismatch) = {result['delta']:.2f} %")
        lines.append(f"Ω parameter = {result['Omega']:.2f}")
        lines.append(f"ρ_mix       = {result['density']:.3f}")
        lines.append(f"VEC_avg     = {result['VEC_avg']:.3f}")
        lines.append(f"T_m,avg     = {result['Tm_avg']:.1f} K")
        lines.append("")

        lines.append("=== PHASE PREDICTION ===")
        lines.append(result["phase_prediction"])
        lines.append("")

        if result["im_pairs"]:
            lines.append("Intermetallic-forming pairs:")
            for pair_label, val in result["im_pairs"]:
                lines.append(f"  {pair_label}: {val:.1f} kJ/mol")
            lines.append("")

        if result["seg_pairs"]:
            lines.append("Strongly segregating pairs:")
            for pair_label, val in result["seg_pairs"]:
                lines.append(f"  {pair_label}: {val:.1f} kJ/mol")
            lines.append("")

        if result["notes"]:
            lines.append("=== NOTES ===")
            for n in result["notes"]:
                lines.append(f"  - {n}")
            lines.append("")

        self.result_box.setPlainText("\n".join(lines))
