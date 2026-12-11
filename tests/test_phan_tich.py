"""Kiem thu khau phan tich.

Bang mau trong bang_mau() co 9 dong, 7 cong bo, 4 quoc gia (A, B, C, D), dap so tinh tay:

    cong bo  nam   trich dan  OA     quoc gia
    W1       2020  10         True   A, A (hai tac gia cung nuoc), B
    W2       2020  4          False  A
    W3       2021  6          True   A
    W4       2021  2          False  B
    W5       2020  8          True   C
    W6       2021  0          False  C
    W7       2020  5          True   D

    Theo quoc gia (moi cong bo dem mot lan): A 3 cong bo (2 OA), B 2 (1 OA), C 2 (1 OA), D 1 (1 OA).
    Cau hinh thu: nhom dan dau = 2 nuoc, toi thieu 2 cong bo de duoc xep hang, lam tron 4 so.
    Nhom dan dau = A, B (B truoc C vi hoa 2 cong bo thi xep theo ma). Con lai = C, D.
    - dan dau: 5 cong bo, 3 OA -> 0.6; con lai: 3 cong bo, 2 OA -> 0.6667; ty trong 5/8 = 0.625
    - trung vi so cong bo moi nuoc: dan dau 2.5, con lai 1.5 -> ty so 1.6667
    - OA cao nhat trong nuoc du mau (A, B, C): A 0.6667; thap nhat: B va C cung 0.5, lay B
    - nam 2020: dan dau 2/3, con lai 2/2 -> -33.3333 diem; nam 2021: dan dau 1/2, con lai 0/1 -> 50
"""

import json

import numpy as np
import pandas as pd
import pytest
import yaml

from openalex_analysis import phan_tich, tong_hop, tra_loi_cau_hoi
from openalex_analysis.cau_hinh import CauHinhDuAn
from openalex_analysis.lop_co_so import (DuLieuRongError, LoiCauHinhError, LoiDuLieuError,
                                         ThieuCotError)
from openalex_analysis.phan_tich import (PhanNhomQuocGia, PhanTichCauHoi, SoSanhNhom,
                                         ThamSoPhanTich, TongHopCongBo)

KHOA_CAU_HINH = {"du_an": {"seed": 1}, "duong_dan": {}, "nguon_api": {}, "nap": {},
                 "lam_sach": {}}


def ghi_cau_hinh(thu_muc, phan_tich_cfg):
    """Ghi mot cau_hinh.yaml nho vao thu_muc va tra ve duong dan."""
    noi_dung = dict(KHOA_CAU_HINH)
    if phan_tich_cfg is not None:
        noi_dung["phan_tich"] = phan_tich_cfg
    tep = thu_muc / "cau_hinh_thu.yaml"
    tep.write_text(yaml.safe_dump(noi_dung), encoding="utf-8")
    return tep


@pytest.fixture(autouse=True)
def cau_hinh_nho(tmp_path, monkeypatch):
    """Dung cau hinh nho de ket qua khong phu thuoc gia tri trong cau_hinh.yaml that."""
    tep = ghi_cau_hinh(tmp_path, {"so_nhom_dan_dau": 2, "so_cong_bo_toi_thieu": 2,
                                  "lam_tron": 4})
    monkeypatch.setattr(phan_tich, "TEP_CAU_HINH_MAC_DINH", tep)


@pytest.fixture
def bang_mau() -> pd.DataFrame:
    """Bang sach mau 9 dong, dap so tinh tay o dau tep."""
    dong = [("W1", 2020, 10, True, "A"), ("W1", 2020, 10, True, "A"),
            ("W1", 2020, 10, True, "B"), ("W2", 2020, 4, False, "A"),
            ("W3", 2021, 6, True, "A"), ("W4", 2021, 2, False, "B"),
            ("W5", 2020, 8, True, "C"), ("W6", 2021, 0, False, "C"),
            ("W7", 2020, 5, True, "D")]
    return pd.DataFrame(dong, columns=["work_id", "publication_year", "cited_by_count",
                                       "is_oa", "country_code"])


def bo_phan_tich(so_nhom_dan_dau=2, so_cong_bo_toi_thieu=2):
    """Dung PhanTichCauHoi voi tham so tuy chon, khong doc cau_hinh.yaml."""
    tham_so = ThamSoPhanTich(so_nhom_dan_dau, so_cong_bo_toi_thieu, 4)
    return PhanTichCauHoi(SoSanhNhom(TongHopCongBo(tham_so), PhanNhomQuocGia(tham_so)), tham_so)


# ---------------------------------------------------------------- tong_hop


def test_tong_hop_theo_quoc_gia_truong_hop_thuong(bang_mau):
    ket_qua = tong_hop(bang_mau, ["country_code"]).set_index("country_code")

    assert ket_qua.index.tolist() == ["A", "B", "C", "D"]
    assert ket_qua["so_cong_bo"].tolist() == [3, 2, 2, 1]
    assert ket_qua["so_cong_bo_oa"].tolist() == [2, 1, 1, 1]
    assert ket_qua.loc["A", "ty_le_oa"] == pytest.approx(2 / 3)
    assert ket_qua.loc["A", "trung_vi_trich_dan"] == 6
    assert ket_qua["du_mau"].tolist() == [True, True, True, False]


def test_tong_hop_khong_dem_hai_lan_tac_gia_cung_quoc_gia(bang_mau):
    ket_qua = tong_hop(bang_mau, ["country_code"]).set_index("country_code")

    assert len(bang_mau[bang_mau["country_code"] == "A"]) == 4   # 4 dong cua A
    assert ket_qua.loc["A", "so_cong_bo"] == 3                   # nhung chi 3 cong bo


def test_tong_hop_theo_nam_va_quoc_gia(bang_mau):
    ket_qua = tong_hop(bang_mau, ["publication_year", "country_code"])

    assert len(ket_qua) == 7
    nam_2020_a = ket_qua[(ket_qua["publication_year"] == 2020) & (ket_qua["country_code"] == "A")]
    assert nam_2020_a["so_cong_bo"].iloc[0] == 2
    assert nam_2020_a["so_cong_bo_oa"].iloc[0] == 1


def test_tong_hop_khong_sua_dau_vao_va_lap_lai_giong_nhau(bang_mau):
    ban_sao = bang_mau.copy()

    lan_1 = tong_hop(bang_mau, ["country_code"])
    lan_2 = tong_hop(bang_mau, ["country_code"])

    assert bang_mau.equals(ban_sao)
    assert lan_1.equals(lan_2)


def test_tong_hop_bang_rong(bang_mau):
    with pytest.raises(DuLieuRongError):
        tong_hop(bang_mau.iloc[0:0], ["country_code"])


def test_tong_hop_thieu_cot_trong_theo(bang_mau):
    with pytest.raises(ThieuCotError, match="khong_co"):
        tong_hop(bang_mau, ["khong_co"])


def test_tong_hop_thieu_cot_bat_buoc(bang_mau):
    with pytest.raises(ThieuCotError, match="cited_by_count"):
        tong_hop(bang_mau.drop(columns="cited_by_count"), ["country_code"])


def test_tong_hop_cot_toan_gia_tri_thieu(bang_mau):
    with pytest.raises(DuLieuRongError, match="country_code"):
        tong_hop(bang_mau.assign(country_code=np.nan), ["country_code"])


def test_tong_hop_theo_rong(bang_mau):
    with pytest.raises(LoiDuLieuError):
        tong_hop(bang_mau, [])


def test_tong_hop_is_oa_con_gia_tri_thieu(bang_mau):
    bang = bang_mau.astype({"is_oa": object})
    bang.loc[0, "is_oa"] = None

    with pytest.raises(LoiDuLieuError, match="is_oa"):
        tong_hop(bang, ["country_code"])


# ------------------------------------------------------------ tra_loi_cau_hoi


def test_tra_loi_cau_hoi_gia_tri_tinh_tay(bang_mau):
    kq = tra_loi_cau_hoi(bang_mau)

    assert kq["nam_bat_dau"] == 2020
    assert kq["nam_ket_thuc"] == 2021
    assert kq["so_cong_bo_khong_lap"] == 7
    assert kq["so_quoc_gia"] == 4
    assert kq["nhom_dan_dau"] == "A, B"
    assert kq["ty_trong_cong_bo_nhom_dan_dau"] == 0.625
    assert kq["ty_le_oa_nhom_dan_dau"] == 0.6
    assert kq["ty_le_oa_nhom_con_lai"] == 0.6667
    assert kq["chenh_lech_oa_diem_phan_tram"] == -6.6667
    assert kq["ty_so_trung_vi_cong_bo_dan_dau_tren_con_lai"] == 1.6667
    assert (kq["quoc_gia_oa_cao_nhat"], kq["ty_le_oa_cao_nhat"]) == ("A", 0.6667)
    assert (kq["quoc_gia_oa_thap_nhat"], kq["ty_le_oa_thap_nhat"]) == ("B", 0.5)
    assert kq["chenh_lech_oa_nam_dau"] == -33.3333
    assert kq["chenh_lech_oa_nam_cuoi"] == 50.0


def test_tra_loi_cau_hoi_dung_kieu_va_ghi_duoc_ra_json(bang_mau):
    kq = tra_loi_cau_hoi(bang_mau)

    assert len(kq) >= 3
    assert all(type(v) in (int, float, str) for v in kq.values())
    assert json.loads(json.dumps(kq, ensure_ascii=False)) == kq


def test_tra_loi_cau_hoi_khong_sua_dau_vao_va_lap_lai_giong_nhau(bang_mau):
    ban_sao = bang_mau.copy()

    lan_1 = tra_loi_cau_hoi(bang_mau)
    lan_2 = tra_loi_cau_hoi(bang_mau)

    assert bang_mau.equals(ban_sao)
    assert lan_1 == lan_2


def test_tra_loi_cau_hoi_bang_rong(bang_mau):
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(bang_mau.iloc[0:0])


def test_tra_loi_cau_hoi_thieu_cot_bat_buoc(bang_mau):
    with pytest.raises(ThieuCotError, match="is_oa"):
        tra_loi_cau_hoi(bang_mau.drop(columns="is_oa"))


def test_tra_loi_cau_hoi_cot_quoc_gia_toan_gia_tri_thieu(bang_mau):
    with pytest.raises(DuLieuRongError):
        tra_loi_cau_hoi(bang_mau.assign(country_code=np.nan))


def test_tra_loi_cau_hoi_so_quoc_gia_khong_lon_hon_nhom_dan_dau(bang_mau):
    with pytest.raises(LoiDuLieuError, match="so_nhom_dan_dau"):
        bo_phan_tich(so_nhom_dan_dau=4).tra_loi(bang_mau)


def test_tra_loi_cau_hoi_khong_quoc_gia_nao_du_mau(bang_mau):
    with pytest.raises(DuLieuRongError, match="so_cong_bo_toi_thieu"):
        bo_phan_tich(so_cong_bo_toi_thieu=100).tra_loi(bang_mau)


# ------------------------------------------------------- lop ho tro, cau hinh


def test_phan_nhom_quoc_gia_hoa_thi_xep_theo_ma(bang_mau):
    theo_quoc_gia = tong_hop(bang_mau, ["country_code"])
    tham_so = ThamSoPhanTich(2, 2, 4)

    assert PhanNhomQuocGia(tham_so).chon_dan_dau(theo_quoc_gia) == ["A", "B"]


@pytest.mark.parametrize("gia_tri", [(0, 2, 4), (2, 0, 4), (2, 2, -1), (2.5, 2, 4)])
def test_tham_so_phan_tich_gia_tri_sai(gia_tri):
    with pytest.raises(LoiCauHinhError):
        ThamSoPhanTich(*gia_tri)


def test_tham_so_phan_tich_thieu_khoa(tmp_path):
    cau_hinh = CauHinhDuAn(ghi_cau_hinh(tmp_path, {"so_nhom_dan_dau": 2}))

    with pytest.raises(LoiCauHinhError, match="so_cong_bo_toi_thieu"):
        ThamSoPhanTich.tu_cau_hinh(cau_hinh)


def test_tham_so_phan_tich_thieu_nhom_phan_tich(tmp_path):
    cau_hinh = CauHinhDuAn(ghi_cau_hinh(tmp_path, None))

    with pytest.raises(LoiCauHinhError, match="phan_tich"):
        ThamSoPhanTich.tu_cau_hinh(cau_hinh)
