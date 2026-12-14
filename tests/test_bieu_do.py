"""Kiem thu khau ve bieu do: tep duoc tao dung cho, dung dinh dang, dung do phan giai."""

from pathlib import Path

import pandas as pd
import pytest
from PIL import Image

from openalex_analysis import ve_bieu_do
from openalex_analysis.lop_co_so import DuLieuRongError, ThieuCotError
from openalex_analysis.phan_tich import BoPhanTich
from openalex_analysis.bieu_do import BoVeBieuDo

MAU = Path(__file__).parent / "du_lieu_mau" / "phan_tich_mau.csv"
DAU_PNG = b"\x89PNG\r\n\x1a\n"


@pytest.fixture
def bang_mau() -> pd.DataFrame:
    """Bang mau nho, doc giong chay.py (giu ma "NA" cua Namibia)."""
    return pd.read_csv(MAU, keep_default_na=False, na_values=[""])


def test_ve_bieu_do_tao_du_tep_png(bang_mau, tmp_path):
    cac_hinh = ve_bieu_do(bang_mau, tmp_path)

    assert [h.name for h in cac_hinh] == ["h1_so_cong_bo_dan_dau.png",
                                          "h2_ty_trong_theo_nam.png",
                                          "h3_ty_le_truy_cap_mo.png",
                                          "h4_cong_bo_theo_gdp.png"]
    for hinh in cac_hinh:
        assert hinh.read_bytes()[:8] == DAU_PNG


def test_ve_bieu_do_chi_ghi_vao_thu_muc_ra(bang_mau, tmp_path):
    thu_muc_ra = tmp_path / "chua_co" / "hinh"

    cac_hinh = ve_bieu_do(bang_mau, thu_muc_ra)

    da_ghi = {p for p in tmp_path.rglob("*") if p.is_file()}
    assert da_ghi == set(cac_hinh)
    assert all(h.parent == thu_muc_ra for h in cac_hinh)


def test_ve_bieu_do_do_phan_giai_tu_150_dpi(bang_mau, tmp_path):
    for hinh in ve_bieu_do(bang_mau, tmp_path):
        with Image.open(hinh) as anh:
            assert round(anh.info["dpi"][0]) >= 150


def test_ve_bieu_do_mot_quoc_gia(bang_mau, tmp_path):
    # ca bien: chi mot nuoc, khong co nhom con lai
    chi_us = bang_mau[bang_mau["country_code"] == "US"]

    cac_hinh = ve_bieu_do(chi_us, tmp_path)

    assert len(cac_hinh) == 4
    assert all(h.exists() for h in cac_hinh)


def test_ve_bieu_do_bang_rong(bang_mau, tmp_path):
    with pytest.raises(DuLieuRongError):
        ve_bieu_do(bang_mau.iloc[0:0], tmp_path)


def test_ve_bieu_do_thieu_cot(bang_mau, tmp_path):
    with pytest.raises(ThieuCotError):
        ve_bieu_do(bang_mau.drop(columns="dan_so"), tmp_path)


def test_ve_bieu_do_loi_khong_ghi_tep(bang_mau, tmp_path):
    with pytest.raises(ThieuCotError):
        ve_bieu_do(bang_mau.drop(columns="is_oa"), tmp_path / "hinh")

    assert not any(tmp_path.iterdir())


def test_bo_ve_bieu_do_repr(bang_mau):
    bo_phan_tich = BoPhanTich(bang_mau, 2, ["work_id", "country_code"])
    bo_ve = BoVeBieuDo(bo_phan_tich, dpi=150, kich_thuoc=(8, 5), so_duong_toi_da=3)

    assert repr(bo_ve) == "BoVeBieuDo(dpi=150, kich_thuoc=(8.0, 5.0), so_duong_toi_da=3)"
