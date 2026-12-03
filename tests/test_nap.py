
"""Kiem thu khau nap du lieu."""

from pathlib import Path
import json

import pytest

from openalex_analysis import nap_du_lieu
from openalex_analysis.lop_co_so import LoiDuLieuError, DuLieuRongError
from openalex_analysis.nap import BoNapOpenAlex, BoNapWorldBank

MAU = Path(__file__).parent / "du_lieu_mau"
CHI_SO = ["dan_so", "gdp_dau_nguoi"]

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

def test_bo_nap_worldbank_gop_hai_chi_so():
    bang = BoNapWorldBank(
        MAU / "worldbank",
        CHI_SO
    ).tai()

    vn = bang[bang["country_code"] == "VN"].iloc[0]

    assert vn["dan_so"] == 97
    assert vn["gdp_dau_nguoi"] == 3500
    assert vn["publication_year"] == 2020

def test_bo_nap_worldbank_nam_khong_hop_le(tmp_path):
    noi_dung = [
        {"pages": 1},
        [
            {
                "country": {
                    "id": "VN",
                    "value": "Viet Nam"
                },
                "date": "abc",
                "value": 1
            }
        ]
    ]

    (tmp_path / "dan_so_trang001.json").write_text(
        json.dumps(noi_dung),
        encoding="utf-8"
    )

    with pytest.raises(LoiDuLieuError):
        BoNapWorldBank(tmp_path, ["dan_so"]).tai()
