
"""Kiem thu khau nap du lieu."""

from pathlib import Path

import pytest

from openalex_analysis import nap_du_lieu
from openalex_analysis.lop_co_so import LoiDuLieuError

MAU = Path(__file__).parent / "du_lieu_mau"


def test_nap_du_lieu_giu_so_dong_ben_trai():
    bang = nap_du_lieu(MAU)

    assert len(bang) == 5

    vn = bang[bang["country_code"] == "VN"]
    assert vn["dan_so"].tolist() == [97, 97]

    assert bang["gdp_dau_nguoi"].isna().sum() == 3


def test_nap_du_lieu_thu_muc_rong(tmp_path):
    with pytest.raises(LoiDuLieuError):
        nap_du_lieu(tmp_path)
