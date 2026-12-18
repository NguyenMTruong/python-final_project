import pandas as pd
import pytest

from openalex_analysis.lop_co_so import DuLieuRongError, ThieuCotError
from openalex_analysis.phan_tich import (BoPhanTichCongBo, _tao_bo_phan_tich, tong_hop,
                                         tra_loi_cau_hoi)


@pytest.fixture
def bang_mau() -> pd.DataFrame:
    return pd.DataFrame(
        [
            {"country_code": "US", "work_id": "W1", "is_oa": True, "cited_by_count": 1},
            {"country_code": "US", "work_id": "W2", "is_oa": False, "cited_by_count": 3},
            {"country_code": "US", "work_id": "W3", "is_oa": True, "cited_by_count": 5},
            {"country_code": "VN", "work_id": "W4", "is_oa": False, "cited_by_count": 4},
        ]
    )


def test_tong_hop_theo_quoc_gia(bang_mau):
    bang = BoPhanTichCongBo().tong_hop_theo(bang_mau, ["country_code"])

    assert bang["country_code"].tolist() == ["US", "VN"]
    assert bang["so_cong_bo"].tolist() == [3, 1]
    assert bang["so_truy_cap_mo"].tolist() == [2, 0]
    assert bang["ty_le_truy_cap_mo_pct"].tolist() == [66.67, 0.0]
    assert bang["trich_dan_trung_vi"].tolist() == [3.0, 4.0]


def test_tong_hop_theo_xep_on_dinh_khi_bang_so_cong_bo():
    bang_hoa = pd.DataFrame(
        [
            {"country_code": "VN", "work_id": "W1", "is_oa": True, "cited_by_count": 1},
            {"country_code": "US", "work_id": "W2", "is_oa": True, "cited_by_count": 2},
        ]
    )

    bang = BoPhanTichCongBo().tong_hop_theo(bang_hoa, ["country_code"])

    assert bang["country_code"].tolist() == ["US", "VN"]


def test_tong_hop_bao_loi_voi_bang_rong(bang_mau):
    with pytest.raises(DuLieuRongError):
        BoPhanTichCongBo().tong_hop_theo(bang_mau.iloc[:0], ["country_code"])


def test_tong_hop_bao_loi_khi_thieu_cot(bang_mau):
    with pytest.raises(ThieuCotError):
        BoPhanTichCongBo().tong_hop_theo(
            bang_mau.drop(columns="cited_by_count"),
            ["country_code"],
        )


def test_tong_hop_bao_loi_khi_cot_toan_gia_tri_thieu(bang_mau):
    bang_mau["is_oa"] = None

    with pytest.raises(DuLieuRongError):
        BoPhanTichCongBo().tong_hop_theo(bang_mau, ["country_code"])


def test_ty_le_oa_pct_bo_qua_o_thieu():
    bang = pd.DataFrame({"is_oa": [True, None, False, True]})

    assert BoPhanTichCongBo.ty_le_oa_pct(bang) == 66.67


def test_ty_le_oa_pct_bang_rong_tra_ve_none(bang_mau):
    assert BoPhanTichCongBo.ty_le_oa_pct(bang_mau.iloc[:0]) is None


def test_tra_loi_cau_hoi_tong_hop_chi_so(bang_mau):
    ket_qua = BoPhanTichCongBo(nguong_toi_thieu=1, top_n=1).tra_loi(bang_mau)

    assert ket_qua == {
        "tong_so_dong_quoc_gia_cong_bo": 4,
        "so_quoc_gia_duy_nhat": 2,
        "ty_le_truy_cap_mo_chung_pct": 50.0,
        "quoc_gia_nhieu_cong_bo_nhat": "US",
        "so_cong_bo_quoc_gia_dan_dau": 3,
        "ty_trong_top_n_quoc_gia_pct": 75.0,
        "quoc_gia_ty_le_oa_cao_nhat": "US",
        "ty_le_oa_cao_nhat_pct": 66.67,
        "quoc_gia_ty_le_oa_thap_nhat": "VN",
        "ty_le_oa_thap_nhat_pct": 0.0,
        "ty_le_oa_nhom_dan_dau_pct": 66.67,
        "ty_le_oa_cac_nuoc_con_lai_pct": 0.0,
        "chenh_lech_oa_dan_dau_so_voi_con_lai_diem_pct": 66.67,
    }


def test_tra_loi_cau_hoi_khong_con_nuoc_nao_ngoai_nhom_dan_dau(bang_mau):
    ket_qua = BoPhanTichCongBo(nguong_toi_thieu=1, top_n=5).tra_loi(bang_mau)

    assert ket_qua["ty_le_oa_cac_nuoc_con_lai_pct"] is None
    assert ket_qua["chenh_lech_oa_dan_dau_so_voi_con_lai_diem_pct"] is None


def test_tong_hop_ham_cong_khai_theo_quoc_gia(bang_mau):
    bang = tong_hop(bang_mau, ["country_code"])

    assert bang["so_cong_bo"].tolist() == [3, 1]


def test_tong_hop_ham_cong_khai_bang_rong(bang_mau):
    with pytest.raises(DuLieuRongError):
        tong_hop(bang_mau.iloc[:0], ["country_code"])


def test_tra_loi_cau_hoi_ham_cong_khai_truong_hop_thuong(bang_mau):
    ket_qua = tra_loi_cau_hoi(bang_mau)

    assert ket_qua["quoc_gia_nhieu_cong_bo_nhat"] == "US"
    assert ket_qua["tong_so_dong_quoc_gia_cong_bo"] == 4


def test_tra_loi_cau_hoi_ham_cong_khai_bang_rong(bang_mau):
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(bang_mau.iloc[:0])


def test_tao_bo_phan_tich_doc_cau_hinh_du_an():
    bo = _tao_bo_phan_tich()

    assert bo._nguong_toi_thieu == 30
    assert bo._top_n == 10


def test_tao_bo_phan_tich_khong_phu_thuoc_thu_muc_chay(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)

    bo = _tao_bo_phan_tich()

    assert bo._top_n == 10


@pytest.fixture
def bang_gdp() -> pd.DataFrame:
    return pd.DataFrame([
        {"country_code": "US", "publication_year": 2020,
         "gdp_dau_nguoi": 70000, "work_id": "W1", "is_oa": True, "cited_by_count": 10},
        {"country_code": "US", "publication_year": 2021,
         "gdp_dau_nguoi": 71000, "work_id": "W2", "is_oa": True, "cited_by_count": 12},
        {"country_code": "CN", "publication_year": 2020,
         "gdp_dau_nguoi": 12000, "work_id": "W3", "is_oa": False, "cited_by_count": 8},
        {"country_code": "IN", "publication_year": 2020,
         "gdp_dau_nguoi": 2200, "work_id": "W4", "is_oa": False, "cited_by_count": 2},
        {"country_code": "VN", "publication_year": 2020,
         "gdp_dau_nguoi": 3500, "work_id": "W5", "is_oa": True, "cited_by_count": 4},
    ])


def test_phan_nhom_gdp_tao_bon_nhom_va_thong_ke(bang_gdp):
    _, bang_nhom = BoPhanTichCongBo().tong_hop_theo_nhom_gdp(bang_gdp)

    assert bang_nhom["nhom_gdp"].tolist() == ["Cuc thap", "Thap", "Trung binh", "Cao"]
    assert bang_nhom["so_quoc_gia"].sum() == 4
    assert bang_nhom["so_cong_bo"].sum() == 5


def test_phan_tich_gdp_co_tuong_quan_va_bang_nhom(bang_gdp):
    ket_qua = BoPhanTichCongBo().phan_tich_gdp(bang_gdp)

    assert ket_qua["so_nhom_gdp"] == 4
    assert len(ket_qua["bang_nhom_gdp"]) == 4
    assert "tuong_quan_spearman_gdp_so_cong_bo" in ket_qua
    assert "tuong_quan_spearman_gdp_ty_le_oa" in ket_qua