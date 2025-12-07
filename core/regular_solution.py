# core/regular_solution.py

import math
from typing import Dict, Tuple, List


R = 8.314  # J/mol K
IM_THRESHOLD = -30.0     # kJ/mol
SEG_THRESHOLD = 20.0     # kJ/mol


# -----------------------------------------------------------------------------
# Çok bileşenli HEA karışım entalpisi
# -----------------------------------------------------------------------------
def compute_H_mix(composition: Dict[str, float],
                  H_pairs: Dict[Tuple[str, str], float]) -> Tuple[float, Tuple[str, float], Tuple[str, float]]:
    """
    ΔH_mix (kJ/mol) çok bileşenli
    ayrıca:
      - en negatif çift
      - en pozitif çift
    döndürülür.
    """
    elements = list(composition.keys())
    H_total = 0.0

    most_neg = (None, 999)
    most_pos = (None, -999)

    n = len(elements)
    for i in range(n):
        ei = elements[i]
        ci = composition[ei]

        for j in range(i + 1, n):
            ej = elements[j]
            cj = composition[ej]

            Hij = H_pairs.get((ei, ej), 0.0)  # kJ/mol

            H_total += 4 * ci * cj * Hij

            pair_label = f"{ei}-{ej}"
            if Hij < most_neg[1]:
                most_neg = (pair_label, Hij)
            if Hij > most_pos[1]:
                most_pos = (pair_label, Hij)

    return H_total, most_neg, most_pos


# -----------------------------------------------------------------------------
# Karışım entropisi (ideal)
# -----------------------------------------------------------------------------
def compute_S_mix(composition: Dict[str, float]) -> float:
    S = -R * sum(c * math.log(c) for c in composition.values())
    return S  # J/mol K


# -----------------------------------------------------------------------------
# atomic radius mismatch δ
# -----------------------------------------------------------------------------
def compute_delta(composition: Dict[str, float],
                  radii: Dict[str, float]) -> float:
    """
    radii: nm cinsinden atomic radius
    """
    r_avg = sum(composition[e] * radii[e] for e in composition.keys())

    delta_sq = 0.0
    for e in composition:
        ci = composition[e]
        ri = radii[e]
        delta_sq += ci * (1 - ri / r_avg) ** 2

    return (delta_sq ** 0.5) * 100  # %


# -----------------------------------------------------------------------------
# Average VEC
# -----------------------------------------------------------------------------
def compute_VEC_avg(composition: Dict[str, float],
                    vec_table: Dict[str, float]) -> float:
    return sum(composition[e] * vec_table[e] for e in composition)


# -----------------------------------------------------------------------------
# Density (rule of mixtures)
# -----------------------------------------------------------------------------
def compute_density(composition: Dict[str, float],
                    density_table: Dict[str, float]) -> float:
    """
    ρ_mix = (Σ c_i / ρ_i)^-1
    """
    denom = sum(composition[e] / density_table[e] for e in composition)
    return 1.0 / denom


# -----------------------------------------------------------------------------
# Omega stability parameter
# -----------------------------------------------------------------------------
def compute_Omega(Tm: float, S_mix: float, H_mix_kJ: float) -> float:
    if H_mix_kJ == 0:
        return 0.0
    return (Tm * S_mix) / abs(H_mix_kJ * 1000.0)  # H J/mol'e çevrilir


# -----------------------------------------------------------------------------
# Critical temperature
# -----------------------------------------------------------------------------
def compute_Tc(H_mix_kJ: float, S_mix: float) -> float:
    if H_mix_kJ <= 0 or S_mix <= 0:
        return None
    return (H_mix_kJ * 1000.0) / S_mix


# -----------------------------------------------------------------------------
# ΔG_mix(T)
# -----------------------------------------------------------------------------
def compute_G_mix(T: float, H_mix_kJ: float, S_mix: float) -> float:
    """
    kJ/mol olarak ΔG döndürür.
    """
    return (H_mix_kJ * 1000.0 - T * S_mix) / 1000.0


# -----------------------------------------------------------------------------
# FULL ANALYSIS
# -----------------------------------------------------------------------------
def analyze_alloy(composition: Dict[str, float],
                  H_pairs: Dict[Tuple[str, str], float],
                  radii: Dict[str, float],
                  dens: Dict[str, float],
                  vec: Dict[str, float],
                  melting_points: Dict[str, float],
                  T_work: float = 1000):
    """
    HEA için tam termodinamik değerlendirme.
    """

    # 1) ΔH_mix
    H_mix_kJ, most_neg, most_pos = compute_H_mix(composition, H_pairs)

    # 2) ΔS_mix
    S_mix = compute_S_mix(composition)

    # 3) δ mismatch
    delta_val = compute_delta(composition, radii)

    # 4) avg density
    rho = compute_density(composition, dens)

    # 5) avg VEC
    vec_avg = compute_VEC_avg(composition, vec)

    # 6) avg melting point (rule of mixtures)
    Tm = sum(composition[e] * melting_points[e] for e in composition)

    # 7) Omega
    Omega = compute_Omega(Tm, S_mix, H_mix_kJ)

    # 8) Critical temperature
    Tc = compute_Tc(H_mix_kJ, S_mix)

    # 9) Phase prediction (basit literatür kuralları)
    notes = []
    phase_prediction = "Unknown"

    if delta_val < 6.6 and Omega > 1.1 and H_mix_kJ > -15:
        phase_prediction = "Single-phase SS likely"
    else:
        phase_prediction = "Multi-phase / segregation possible"

    # IM risk
    im_pairs = []
    if most_neg[1] <= IM_THRESHOLD:
        notes.append(f"Strong IM-forming pair detected: {most_neg[0]} = {most_neg[1]:.1f} kJ/mol")
        im_pairs.append(most_neg)

    # Segregation risk
    seg_pairs = []
    if most_pos[1] >= SEG_THRESHOLD:
        notes.append(f"Strong repulsive pair detected: {most_pos[0]} = {most_pos[1]:.1f} kJ/mol")
        seg_pairs.append(most_pos)

    # Final result dict
    return {
        "ΔH_mix_kJ": H_mix_kJ,
        "ΔS_mix_JK": S_mix,
        "delta": delta_val,
        "density": rho,
        "VEC_avg": vec_avg,
        "Omega": Omega,
        "T_c": Tc,
        "Tm_avg": Tm,
        "phase_prediction": phase_prediction,
        "notes": notes,
        "im_pairs": im_pairs,
        "seg_pairs": seg_pairs,
    }
