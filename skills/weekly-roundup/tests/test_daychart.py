"""daychart.py (week and archive bar charts) and build_archive.py's `days` handling."""

import os
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import daychart  # noqa: E402

DAYS = [
    {"date": f"2026-10-{4 + k:02d}", "label": lab, "total_pct": 0, "segments": []}
    for k, lab in enumerate(["Sun", "Mon", "Tue", "Wed", "Thu", "Fri", "Sat"])
]
DAYS[1] = {
    **DAYS[1],
    "total_pct": 12.3,
    "segments": [
        {"project": "Alpha", "person": "Jet", "color": "#e5484d", "pct": 10.0},
        {"project": "Beta", "person": "Jaxon", "color": "#2f80ed", "pct": 2.3},
    ],
}


def test_week_chart():
    h = daychart.week_html(DAYS, solo=False)
    assert h.startswith('<div class="barchart-wrap"><h2 class="sub">Usage by day</h2>')
    assert re.findall(r'<span style="bottom:[^"]*">(\d+)%</span>', h) == ["0", "5", "10", "15"]  # 12.3 -> 15
    assert h.count('class="bc-grid"') == 3 and h.count('class="bc-col"') == 7
    assert 'title="Alpha · Jet · 10.0%"' in h and "background:#e5484d" in h
    assert h.index("Alpha") < h.index("Beta")  # largest first (drawn at the bottom)
    assert 'style="height:82.00%"' in h  # 12.3 / 15
    assert "Colors match the projects pie above." in h and "legend" not in h
    assert 'title="Alpha · 10.0%"' in daychart.week_html(DAYS, solo=True)
    # segments carry the pie slice name; the week chart (not the archive) gets the click script
    assert 'data-name="Alpha · Jet"' in h and 'data-name="Alpha"' in daychart.week_html(DAYS, solo=True)
    assert 'class="bc bc-wk"' in h and h.count("<script>") == 1 and "scrollIntoView" in h
