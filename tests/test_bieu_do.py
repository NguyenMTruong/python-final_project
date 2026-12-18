"""Kiem thu khau ve bieu do.

Bang mau 7 dong (moi dong mot cap cong bo - quoc gia), dap so tinh tay:
    - xep hang: US 4 cong bo, VN 2, JP 1
    - so cong bo theo nam (2 nuoc dau): US 2020 = 3, 2021 = 1; VN 2020 = 1, 2021 = 1
    - ty le truy cap mo, nhom top 2 (US, VN):
        2020: W1 co, W2 khong, W4 co, W5 khong -> 2/4 = 50%
        2021: W3 co, W6 co                     -> 2/2 = 100%
    - nhom con lai (JP): 2020: W1 co -> 100%; 2021: khong co cong bo -> NaN
"""

from pathlib import Path

import pandas as pd
import pytest
from PIL import Image

from openalex_analysis.bieu_do import BoVeBieuDo, ve_bieu_do
from openalex_analysis.lop_co_so import DuLieuRongError, LoiCauHinhError, ThieuCotError
from openalex_analysis.phan_tich import BoPhanTichCongBo

TEN_TEP = list(BoVeBieuDo.TEN_TEP)


@pytest.fixture
def bang_mau() -> pd.DataFrame:
    """Bang da lam sach nho, du cac cot bat buoc va cot ten_quoc_gia."""
    cot = ["work_id", "publication_year", "country_code", "is_oa", "cited_by_count",
           "ten_quoc_gia", "gdp_dau_nguoi"]
    dong = [
        ("W1", 2020, "US", True, 5, "United States", 70000),
        ("W2", 2020, "US", False, 1, "United States", 70000),
        ("W3", 2021, "US", True, 2, "United States", 71000),
        ("W4", 2020, "US", True, 0, "United States", 70000),
        ("W5", 2020, "VN", False, 3, "Viet Nam", 3500),
        ("W6", 2021, "VN", True, 4, "Viet Nam", 3500),
        ("W1", 2020, "JP", True, 5, None, 40000),
    ]
    return pd.DataFrame(dong, columns=cot)


@pytest.fixture
def bo_ve() -> BoVeBieuDo:
    """Bo ve voi top 2 quoc gia, de kiem so lieu tinh tay o dau tep."""
    return BoVeBieuDo(BoPhanTichCongBo(nguong_toi_thieu=1, top_n=2),
                      top_n=2, so_quoc_gia_duong=2, dpi=150)


def test_ve_bieu_do_truong_hop_thuong(bang_mau, tmp_path):
    cac_tep = ve_bieu_do(bang_mau, tmp_path)

    assert [t.name for t in cac_tep] == TEN_TEP
    assert all(isinstance(t, Path) and t.is_file() and t.stat().st_size > 0 for t in cac_tep)


def test_ve_bieu_do_chi_ghi_vao_thu_muc_ra(bang_mau, tmp_path):
    thu_muc_ra = tmp_path / "hinh"

    ve_bieu_do(bang_mau, thu_muc_ra)

    assert sorted(p.name for p in tmp_path.iterdir()) == ["hinh"]
    assert sorted(p.name for p in thu_muc_ra.iterdir()) == sorted(TEN_TEP)


def test_ve_bieu_do_tao_thu_muc_chua_co(bang_mau, tmp_path):
    thu_muc_ra = tmp_path / "a" / "b"

    cac_tep = ve_bieu_do(bang_mau, str(thu_muc_ra))

    assert all(t.parent == thu_muc_ra for t in cac_tep)


def test_ve_bieu_do_do_phan_giai_tu_150(bang_mau, tmp_path):
    for tep in ve_bieu_do(bang_mau, tmp_path):
        with Image.open(tep) as anh:
            assert anh.format == "PNG"
            assert min(anh.info["dpi"]) >= 149.9


def test_ve_bieu_do_khong_sua_dau_vao(bang_mau, tmp_path):
    ban_sao = bang_mau.copy()

    ve_bieu_do(bang_mau, tmp_path)

    assert bang_mau.equals(ban_sao)


def test_ve_bieu_do_mot_quoc_gia(bang_mau, tmp_path):
    chi_us = bang_mau[bang_mau["country_code"] == "US"]

    cac_tep = ve_bieu_do(chi_us, tmp_path)

    assert [t.name for t in cac_tep] == TEN_TEP


def test_ve_bieu_do_bang_rong(bang_mau, tmp_path):
    thu_muc_ra = tmp_path / "hinh"

    with pytest.raises(DuLieuRongError):
        ve_bieu_do(bang_mau.iloc[0:0], thu_muc_ra)
    assert not thu_muc_ra.exists()


def test_ve_bieu_do_thieu_cot(bang_mau, tmp_path):
    with pytest.raises(ThieuCotError):
        ve_bieu_do(bang_mau.drop(columns="is_oa"), tmp_path)


def test_ve_bieu_do_cot_toan_gia_tri_thieu(bang_mau, tmp_path):
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(bang_mau.assign(country_code=None), tmp_path)


def test_so_cong_bo_theo_nam_tinh_tay(bang_mau, bo_ve):
    bang = bo_ve.so_cong_bo_theo_nam(bang_mau)

    assert bang.index.tolist() == [2020, 2021]
    assert bang.columns.tolist() == ["US", "VN"]
    assert bang["US"].tolist() == [3, 1]
    assert bang["VN"].tolist() == [1, 1]


def test_so_cong_bo_theo_nam_nam_khong_co_cong_bo_ghi_0(bang_mau, bo_ve):
    them_2022 = pd.concat([bang_mau, pd.DataFrame([{
        "work_id": "W9", "publication_year": 2022, "country_code": "KR",
        "is_oa": False, "cited_by_count": 0, "ten_quoc_gia": None}])], ignore_index=True)

    bang = bo_ve.so_cong_bo_theo_nam(them_2022)

    assert bang.loc[2022].tolist() == [0, 0]


def test_ty_le_oa_theo_nhom_tinh_tay(bang_mau, bo_ve):
    bang = bo_ve.ty_le_oa_theo_nhom(bang_mau)

    assert bang.columns.tolist() == ["Top 2 quốc gia", "Các quốc gia còn lại"]
    assert bang["Top 2 quốc gia"].tolist() == [50.0, 100.0]
    assert bang.loc[2020, "Các quốc gia còn lại"] == 100.0
    assert pd.isna(bang.loc[2021, "Các quốc gia còn lại"])


def test_ty_le_oa_theo_nhom_khong_co_nhom_con_lai(bang_mau, bo_ve):
    bang = bo_ve.ty_le_oa_theo_nhom(bang_mau[bang_mau["country_code"] != "JP"])

    assert bang.columns.tolist() == ["Top 2 quốc gia"]


def test_nhan_quoc_gia_bo_qua_ma_khong_co_ten(bang_mau):
    assert BoVeBieuDo.nhan_quoc_gia(bang_mau) == {"US": "United States", "VN": "Viet Nam"}


def test_ve_nhom_gdp_tao_png(bang_mau, tmp_path, bo_ve):
    tep = tmp_path / "h5_cong_bo_va_oa_theo_nhom_gdp.png"

    ket_qua = bo_ve._ve_nhom_gdp(bang_mau, tep)

    assert ket_qua == tep
    assert tep.is_file()
    assert tep.stat().st_size > 0


def test_bo_ve_bieu_do_dpi_duoi_150():
    with pytest.raises(LoiCauHinhError):
        BoVeBieuDo(BoPhanTichCongBo(), top_n=10, so_quoc_gia_duong=5, dpi=100)
