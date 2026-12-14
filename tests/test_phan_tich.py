"""Kiem thu khau phan tich.

Tep mau phan_tich_mau.csv co 8 dong (cap cong bo, quoc gia), 6 cong bo W1-W6.
Dap so tinh tay:
    - so cong bo moi nuoc: US = W1, W2, W4 -> 3; CN = W1, W3 -> 2; VN = W4, W5 -> 2; JP = W6 -> 1
    - nhom dan dau voi N = 2: US, CN (CN va VN hoa 2 bai, CN dung truoc theo ma)
    - cong bo co nuoc dan dau: W1, W2, W3, W4 -> 4/6 = 66.67%
    - ty le OA nhom dan dau: W1 T, W2 F, W3 T, W4 T -> 3/4 = 75%
    - ty le OA cac nuoc con lai (VN, JP): W4 T, W5 F, W6 F -> 1/3 = 33.33%
    - trung vi so cong bo 4 nuoc [3, 2, 2, 1] = 2 -> ty so US / trung vi = 1.5
    - nam 2021 co 4 dong nhung chi 3 cong bo (W1 xuat hien o US va CN)
"""

import json
from pathlib import Path

import pandas as pd
import pytest

from openalex_analysis import tong_hop, tra_loi_cau_hoi
from openalex_analysis.lop_co_so import DuLieuRongError, ThieuCotError
from openalex_analysis.phan_tich import BoPhanTich

MAU = Path(__file__).parent / "du_lieu_mau" / "phan_tich_mau.csv"
COT_BAT_BUOC = ["work_id", "publication_year", "country_code", "is_oa",
                "cited_by_count", "ten_quoc_gia", "dan_so", "gdp_dau_nguoi"]


@pytest.fixture
def bang_mau() -> pd.DataFrame:
    """Bang mau nho, doc giong chay.py (giu ma "NA" cua Namibia)."""
    return pd.read_csv(MAU, keep_default_na=False, na_values=[""])


@pytest.fixture
def bo_hai_nuoc(bang_mau) -> BoPhanTich:
    """Bo phan tich voi nhom dan dau 2 nuoc, de con nhom con lai de so sanh."""
    return BoPhanTich(bang_mau, so_quoc_gia_dan_dau=2, cot_bat_buoc=COT_BAT_BUOC)


def test_tong_hop_theo_quoc_gia(bang_mau):
    ket_qua = tong_hop(bang_mau, ["country_code"]).set_index("country_code")

    assert ket_qua["so_cong_bo"].to_dict() == {"CN": 2, "JP": 1, "US": 3, "VN": 2}
    assert ket_qua.loc["US", "so_cong_bo_oa"] == 2
    assert ket_qua.loc["US", "ty_le_oa_pct"] == 66.67
    assert ket_qua.loc["US", "trich_dan_trung_vi"] == 6


def test_tong_hop_moi_cong_bo_dem_mot_lan_moi_nhom(bang_mau):
    ket_qua = tong_hop(bang_mau, ["publication_year"]).set_index("publication_year")

    assert ket_qua["so_cong_bo"].to_dict() == {2021: 3, 2022: 3}
    assert ket_qua.loc[2021, "ty_le_oa_pct"] == 66.67


def test_tong_hop_khong_sua_dau_vao(bang_mau):
    ban_sao = bang_mau.copy()

    lan_1 = tong_hop(bang_mau, ["country_code", "publication_year"])
    lan_2 = tong_hop(bang_mau, ["country_code", "publication_year"])

    assert bang_mau.equals(ban_sao)
    assert lan_1.equals(lan_2)


def test_tong_hop_cot_nhom_khong_ton_tai(bang_mau):
    with pytest.raises(ThieuCotError):
        tong_hop(bang_mau, ["khong_co_cot_nay"])


def test_tong_hop_danh_sach_nhom_rong(bang_mau):
    with pytest.raises(ThieuCotError):
        tong_hop(bang_mau, [])


def test_tong_hop_bang_rong(bang_mau):
    with pytest.raises(DuLieuRongError):
        tong_hop(bang_mau.iloc[0:0], ["country_code"])


def test_tong_hop_thieu_cot_bat_buoc(bang_mau):
    with pytest.raises(ThieuCotError):
        tong_hop(bang_mau.drop(columns="is_oa"), ["country_code"])


def test_tong_hop_cot_toan_gia_tri_thieu(bang_mau):
    with pytest.raises(DuLieuRongError):
        tong_hop(bang_mau.assign(country_code=None), ["publication_year"])


def test_tra_loi_cau_hoi_bat_bien(bo_hai_nuoc):
    assert bo_hai_nuoc.tra_loi_cau_hoi() == {
        "so_cong_bo": 6,
        "so_quoc_gia": 4,
        "quoc_gia_dan_dau": "US",
        "so_cong_bo_dan_dau": 3,
        "nhom_dan_dau": "US, CN",
        "ty_le_cong_bo_co_nhom_dan_dau_pct": 66.67,
        "ty_le_oa_nhom_dan_dau_pct": 75.0,
        "ty_le_oa_con_lai_pct": 33.33,
        "chenh_lech_oa_diem_pct": 41.67,
        "ty_so_dan_dau_tren_trung_vi": 1.5,
    }


def test_tra_loi_cau_hoi_ghi_duoc_json(bang_mau):
    ket_qua = tra_loi_cau_hoi(bang_mau)

    assert len(ket_qua) >= 3
    assert json.loads(json.dumps(ket_qua)) == ket_qua


def test_tra_loi_cau_hoi_moi_nuoc_deu_dan_dau(bang_mau):
    # cau_hinh.yaml lay 10 nuoc dan dau, tep mau chi co 4 -> khong con nhom con lai
    ket_qua = tra_loi_cau_hoi(bang_mau)

    assert ket_qua["ty_le_cong_bo_co_nhom_dan_dau_pct"] == 100.0
    assert ket_qua["ty_le_oa_con_lai_pct"] is None
    assert ket_qua["chenh_lech_oa_diem_pct"] is None


def test_tra_loi_cau_hoi_bang_rong(bang_mau):
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(bang_mau.iloc[0:0])


def test_tra_loi_cau_hoi_thieu_cot(bang_mau):
    with pytest.raises(ThieuCotError):
        tra_loi_cau_hoi(bang_mau.drop(columns="country_code"))


def test_nhom_dan_dau_hoa_thi_xep_theo_ma(bo_hai_nuoc):
    assert bo_hai_nuoc.nhom_dan_dau == ["US", "CN"]


def test_ty_trong_theo_nam(bo_hai_nuoc):
    ty_trong = bo_hai_nuoc.ty_trong_theo_nam(["US", "JP"])

    assert ty_trong.loc[2021].to_dict() == {"US": 66.67, "JP": 0.0}
    assert ty_trong.loc[2022].to_dict() == {"US": 33.33, "JP": 33.33}


def test_cuong_do_theo_dan_so_bo_nuoc_thieu_dan_so(bo_hai_nuoc):
    bang = bo_hai_nuoc.cuong_do_theo_dan_so().set_index("country_code")

    assert "JP" not in bang.index
    assert bang["cong_bo_tren_trieu_dan"].to_dict() == {"CN": 1.0, "US": 3.0, "VN": 4.0}


def test_ten_quoc_gia_thieu_ten_dung_ma(bo_hai_nuoc):
    ten = bo_hai_nuoc.ten_quoc_gia()

    assert ten["US"] == "United States"
    assert ten["JP"] == "JP"


def test_bo_phan_tich_so_dan_dau_khong_hop_le(bang_mau):
    with pytest.raises(DuLieuRongError):
        BoPhanTich(bang_mau, so_quoc_gia_dan_dau=0, cot_bat_buoc=COT_BAT_BUOC)
