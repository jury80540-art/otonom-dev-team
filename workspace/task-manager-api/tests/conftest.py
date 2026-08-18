"""pytest konfigürasyonu: proje kökünü (workspace/task-manager-api) sys.path'e
ekler ki testler `from app.main import app` şeklinde çalışabilsin.

Not: `app/` dizini altında hiçbir dosya değiştirilmez/oluşturulmaz (QA
görev kuralı); bu dosya yalnızca import yolunu düzeltir, uygulama
davranışını etkilemez.
"""

import os
import sys

_PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _PROJECT_ROOT not in sys.path:
    sys.path.insert(0, _PROJECT_ROOT)
