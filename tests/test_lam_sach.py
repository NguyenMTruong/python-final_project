"""Kiem thu khau lam sach.

Tep mau lam_sach_mau.csv co 10 dong (index 0-9), dap so tinh tay:
    - dong 2 ("..., Japan"), 3 ("..., U.S.A."), 9 ("..., Vietnam") suy duoc quoc gia -> 3
    - dong 5 ("Rai") va 6 (khong co dia chi) khong co quoc gia -> bi loai -> 2
    - dong 1 va 3 trung (W1, US) voi dong 0 -> bi loai -> 2
    - dong 8 co ngay "khong-phai-ngay" -> 1 o kieu sai
    - con lai 6 dong: 0, 2, 4, 7, 8, 9
"""

from pathlib import Path

import pandas as pd
import pytest

from openalex_analysis import lam_sach, thong_ke_lam_sach
from openalex_analysis.lam_sach import BoLamSach, ChuanHoaQuocGia
from openalex_analysis.lop_co_so import DuLieuRongError, LoiCauHinhError, ThieuCotError

MAU = Path(__file__).parent / "du_lieu_mau" / "lam_sach_mau.csv"


@pytest.fixture
def bang_mau() -> pd.DataFrame:
    """Bang mau nho, doc giong chay.py (giu ma "NA" cua Namibia)."""
    return pd.read_csv(MAU, keep_default_na=False, na_values=[""])


def test_lam_sach_truong_hop_thuong(bang_mau):
    sau = lam_sach(bang_mau)

    assert sau.index.tolist() == [0, 2, 4, 7, 8, 9]
    assert sau["country_code"].tolist() == ["US", "JP", "JP", "VN", "NA", "VN"]
    assert not sau.duplicated(["work_id", "country_code"]).any()


def test_lam_sach_dien_lai_cot_world_bank(bang_mau):
    sau = lam_sach(bang_mau)

    assert sau.loc[2, "ten_quoc_gia"] == "Japan"
    assert sau.loc[2, "dan_so"] == 125
    assert sau.loc[9, "ten_quoc_gia"] == "Viet Nam"
    assert sau.loc[9, "gdp_dau_nguoi"] == 4


def test_lam_sach_chuyen_kieu_ngay(bang_mau):
    sau = lam_sach(bang_mau)

    assert pd.api.types.is_datetime64_any_dtype(sau["publication_date"])
    assert pd.isna(sau.loc[8, "publication_date"])


def test_lam_sach_khong_sua_dau_vao(bang_mau):
    ban_sao = bang_mau.copy()

    lan_1 = lam_sach(bang_mau)
    lan_2 = lam_sach(bang_mau)

    assert bang_mau.equals(ban_sao)
    assert lan_1.equals(lan_2)


def test_lam_sach_bang_rong(bang_mau):
    with pytest.raises(DuLieuRongError):
        lam_sach(bang_mau.iloc[0:0])


def test_lam_sach_thieu_cot(bang_mau):
    with pytest.raises(ThieuCotError):
        lam_sach(bang_mau.drop(columns="chuoi_dia_chi"))


def test_lam_sach_cot_toan_gia_tri_thieu(bang_mau):
    with pytest.raises(DuLieuRongError):
        lam_sach(bang_mau.assign(work_id=None))


def test_thong_ke_lam_sach_bat_bien(bang_mau):
    sau = lam_sach(bang_mau)

    assert thong_ke_lam_sach(bang_mau, sau) == {
        "gia_tri_thieu": 2,
        "ban_ghi_trung": 2,
        "kieu_sai": 1,
        "danh_muc_chuan_hoa": 3,
    }


def test_thong_ke_lam_sach_bang_da_sach(bang_mau):
    da_sach = lam_sach(bang_mau)

    thong_ke = thong_ke_lam_sach(da_sach, lam_sach(da_sach))

    assert thong_ke == {"gia_tri_thieu": 0, "ban_ghi_trung": 0,
                        "kieu_sai": 0, "danh_muc_chuan_hoa": 0}


def test_thong_ke_lam_sach_kieu_gia_tri(bang_mau):
    thong_ke = thong_ke_lam_sach(bang_mau, lam_sach(bang_mau))

    assert all(type(gia_tri) is int for gia_tri in thong_ke.values())


@pytest.mark.parametrize("chuoi", ["MIT, Cambridge, USA", "Lab, U.S.A.",
                                   "Dept, United States of America", "A | B, usa 02139"])
def test_chuan_hoa_quoc_gia_nhieu_cach_viet(chuoi):
    chuan_hoa = ChuanHoaQuocGia({"usa": "US", "u.s.a": "US", "united states of america": "US"})

    assert chuan_hoa.suy_ma(chuoi) == "US"


@pytest.mark.parametrize("chuoi, ma", [
    ("Tsinghua University, Beijing, China, 100084", "CN"),   # ma buu chinh dung sau ten nuoc
    ("Georgia Tech, Atlanta, Georgia, USA", "US"),           # doan cuoi duoc xet truoc
    ("Rai | Dept of CS, Hanoi, Vietnam, Room 2", "VN"),      # dia chi dau la rac, dung dia chi sau
])
def test_chuan_hoa_quoc_gia_quet_moi_doan(chuoi, ma):
    chuan_hoa = ChuanHoaQuocGia({"china": "CN", "usa": "US", "georgia": "GE", "vietnam": "VN"})

    assert chuan_hoa.suy_ma(chuoi) == ma


def test_chuan_hoa_quoc_gia_khong_khop_chuoi_con():
    chuan_hoa = ChuanHoaQuocGia({"india": "IN"})

    assert chuan_hoa.suy_ma("Purdue University, Indiana") is None


def test_lam_sach_ngay_gia_thanh_nat(bang_mau):
    """Dong 4 (W2, JP) duoc giu sau lam sach; doi ngay thanh 01-01 thi phai thanh NaT."""
    bang = bang_mau.copy()
    bang.loc[4, "publication_date"] = "2021-01-01"

    sau = lam_sach(bang)

    assert pd.isna(sau.loc[4, "publication_date"])
    assert sau.loc[7, "publication_date"] == pd.Timestamp("2022-01-10")   # thang 1 nhung khong phai ngay 1
    assert thong_ke_lam_sach(bang, sau)["kieu_sai"] == 2                   # 1 ngay hong + 1 ngay gia


@pytest.mark.parametrize("gia_tri", ["1-1", "2021-01-01", "ngay"])
def test_bo_lam_sach_ngay_khong_chinh_xac_sai_dang(gia_tri):
    with pytest.raises(LoiCauHinhError):
        BoLamSach({}, [], [], [], [], [], ngay_khong_chinh_xac=gia_tri)


@pytest.mark.parametrize("chuoi", ["Rai", "", "refer to the report for detailed contributions"])
def test_chuan_hoa_quoc_gia_khong_suy_duoc(chuoi):
    chuan_hoa = ChuanHoaQuocGia({"usa": "US"})

    assert chuan_hoa.suy_ma(chuoi) is None
