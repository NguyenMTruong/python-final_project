
"""Kiem thu khau nap du lieu."""

from pathlib import Path

import pytest

from openalex_analysis import nap_du_lieu
from openalex_analysis.lop_co_so import LoiDuLieuError, DuLieuRongError
from openalex_analysis.nap import BoNapOpenAlex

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


def test_bo_nap_openalex_lam_phang_nhieu_quoc_gia():
    bang = BoNapOpenAlex(MAU / "openalex").tai()

    assert bang["country_code"].tolist() == [
        "VN", "VN", "US", None, "XK"
    ]


def test_bo_nap_openalex_lam_phang_khong_co_quoc_gia():
    dong = BoNapOpenAlex.lam_phang({
        "id": "W9",
        "authorships": []
    })

    assert len(dong) == 1
    assert dong[0]["country_code"] is None


def test_bo_nap_openalex_lam_phang_giu_dong_lap():
    cong_bo = {
        "id": "W1",
        "authorships": [
            {"countries": ["VN"]},
            {"countries": ["VN"]}
        ]
    }

    assert len(BoNapOpenAlex.lam_phang(cong_bo)) == 2


def test_bo_nap_openalex_tep_thieu_khoa_results(tmp_path):
    (tmp_path / "nam2020_trang001.json").write_text(
        '{"meta": {}}',
        encoding="utf-8"
    )

    with pytest.raises(LoiDuLieuError):
        BoNapOpenAlex(tmp_path).tai()


def test_bo_nap_openalex_khong_co_cong_bo(tmp_path):
    (tmp_path / "nam2020_trang001.json").write_text(
        '{"results": []}',
        encoding="utf-8"
    )

    with pytest.raises(DuLieuRongError):
        BoNapOpenAlex(tmp_path).tai()
