import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from classify import classify_depletion


def test_low_risk():
    assert classify_depletion(3) == "Low"


def test_moderate_risk():
    assert classify_depletion(8) == "Moderate"


def test_high_risk():
    assert classify_depletion(16) == "High"


def test_critical_risk():
    assert classify_depletion(25) == "Critical"
