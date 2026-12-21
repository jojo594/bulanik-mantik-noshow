"""Crisp baseline: geçmiş gelmeme oranı %30'dan büyükse riskli.

Salonların bugün elle yaptığı şeyin kodlanmış hali. Puan ikili: 0 ya da 100.
"""

from __future__ import annotations

import numpy as np

ESIK = 30.0


def risk(oran) -> np.ndarray:
    return np.where(np.asarray(oran, dtype=float) > ESIK, 100.0, 0.0)
