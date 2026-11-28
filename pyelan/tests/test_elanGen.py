import pytest
import os
import tempfile
from pathlib import Path

from pyelan.pyelan import *

TEST_DATA_DIR = Path(__file__).resolve().parent 

def test_tierset():
    tier_set = tierSet(file=TEST_DATA_DIR / "Letters.eaf")
    assert tier_set.media == ["pyelan/templates/480.mp4"]

    # now write it out to ensure we can reference
    dir = tempfile.gettempdir()
    out = tierSet.elanOut(tier_set, dest = os.path.join(dir, "test.eaf"))
    out.write(os.path.join(dir, "test.eaf"))
    assert os.path.exists(os.path.join(dir, "test.eaf"))


def test_lcs():
    assert lcs("a", "aaaaa") == 1
    assert lcs("abc", "def") == 0
    assert lcs("/a/b/video.mp4", "/x/a/b/video.mp4") == len("/a/b/video.mp4")


def test_find_path_match_and_fix_links(tmp_path):
    sub1 = tmp_path / "session1"
    sub2 = tmp_path / "session2"
    sub1.mkdir()
    sub2.mkdir()
    f1 = sub1 / "clip[1].mp4"
    f2 = sub2 / "clip[1].mp4"
    f1.write_bytes(b"")
    f2.write_bytes(b"")

    matched = findPathMatch(str(tmp_path / "missing" / "session2" / "clip[1].mp4"), searchDir=str(tmp_path))
    assert Path(matched).resolve() == f2.resolve()

    ts = tierSet(file=TEST_DATA_DIR / "Letters.eaf")
    ts.fixLinks(searchDir=str(TEST_DATA_DIR.parent))
    assert os.path.basename(ts.media[0]) == "480.mp4"
    assert ts.linkedFiles is None


def test_tierset_without_path_and_timeseries_default_properties():
    with pytest.warns(UserWarning):
        ts = tierSet(media=["nonexistent.mp4"], tiers=[tier("t", [annotation(0, 10, "a")])])
    tree = tierSet.elanOut(ts)
    tier_elem = tree.getroot().find("TIER")
    assert tier_elem.attrib["DEFAULT_LOCALE"] == "en"

    t_series = timeSeries(source="data.csv", tracks=[track("ch1", 1)])
    ts_tree, prefs = timeSeries.timeSeriesOut(t_series)
    assert ts_tree.getroot().tag == "timeseries"
    assert prefs == {"TimeSeriesViewer.Panel-1": "ch1"}

