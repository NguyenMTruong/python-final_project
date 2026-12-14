
"""Kiem thu khau nap du lieu."""

from pathlib import Path
import json

import pandas as pd
import pytest

from openalex_analysis import nap_du_lieu
from openalex_analysis.cau_hinh import CauHinhDuAn
from openalex_analysis.lop_co_so import LoiDuLieuError, DuLieuRongError, BoNapDuLieu, ThieuCotError, LoiCauHinhError
from openalex_analysis.nap import BoNapOpenAlex, BoNapWorldBank, BoGhepNguon, ThuThapApi, ThuThapOpenAlex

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

    assert bang["country_code"].iloc[:3].tolist() == ["VN", "VN", "US"]
    assert pd.isna(bang["country_code"].iloc[3])
    assert bang["country_code"].iloc[4] == "XK"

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

def test_bo_nap_openalex_lam_phang_giu_tac_gia_khong_quoc_gia():
    cong_bo = {
        "id": "W2",
        "authorships": [
            {"countries": ["VN"], "raw_affiliation_strings": ["HCMUS, Vietnam"]},
            {"countries": [], "raw_affiliation_strings": ["Univ. A, USA", "Lab B"]},
            {"countries": [], "raw_affiliation_strings": []}
        ]
    }

    dong = BoNapOpenAlex.lam_phang(cong_bo)

    assert [d["country_code"] for d in dong] == ["VN", None, None]
    assert [d["chuoi_dia_chi"] for d in dong] == [
        "HCMUS, Vietnam", "Univ. A, USA | Lab B", None
    ]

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

class BoNapGia(BoNapDuLieu):
    """Bo nap gia tra ve cac dong cho truoc, dung de thu BoGhepNguon."""

    def __init__(self, dong, cot):
        super().__init__(MAU)
        self._dong = dong
        self._cot = cot

    def tai(self):
        import pandas as pd

        return pd.DataFrame(self._dong, columns=self._cot)

def test_bo_ghep_nguon_khoa_ben_phai_trung():
    trai = BoNapGia(
        [{"k": 1, "x": 1}],
        ["k", "x"]
    )

    phai = BoNapGia(
        [
            {"k": 1, "y": 1},
            {"k": 1, "y": 2}
        ],
        ["k", "y"]
    )

    with pytest.raises(LoiDuLieuError):
        BoGhepNguon([trai, phai], ["k"]).nap()

def test_bo_ghep_nguon_thieu_cot_khoa():
    trai = BoNapGia(
        [{"k": 1}],
        ["k"]
    )

    phai = BoNapGia(
        [{"z": 1}],
        ["z"]
    )

    with pytest.raises(ThieuCotError):
        BoGhepNguon([trai, phai], ["k"]).nap()

def test_bo_ghep_nguon_it_hon_hai_nguon():
    with pytest.raises(LoiDuLieuError):
        BoGhepNguon(
            [BoNapGia([{"k": 1}], ["k"])],
            ["k"]
        )


def _cau_hinh(
    thu_muc: Path,
    nam_bat_dau: int = 2020,
    nam_ket_thuc: int = 2020
) -> CauHinhDuAn:
    du_lieu = {
        "du_an": {
            "seed": 7
        },
        "duong_dan": {
            "raw": "data/raw",
            "thu_muc_raw": "data/raw"
        },
        "nguon_api": {
            "openalex": {
                "url": "https://api.openalex.org/works",
                "filter": "x",
                "select": "id",
                "per_page": 2,
                "so_trang_toi_da": 1,
                "timeout_giay": 30,
                "mailto": "a@b.c",
                "nam_bat_dau": nam_bat_dau,
                "nam_ket_thuc": nam_ket_thuc,
                "so_cong_bo_moi_nam": 2,
                "so_ban_ghi_moi_trang": 2,
                "nghi_giua_cac_lan_goi_giay": 0,
                "thu_muc_con": "openalex",
                "bo_loc": "x",
                "email_lien_he": "a@b.c",
                "truong_lay_ve": "id"
            }
        },
        "nap": {
            "khoa_ghep": ["country_code", "publication_year"]
        },
        "lam_sach": {
            "khoa_trung": ["work_id", "country_code"]
        }
    }

    tep = thu_muc / "cau_hinh.yaml"

    tep.write_text(
        json.dumps(du_lieu),
        encoding="utf-8"
    )

    return CauHinhDuAn(tep)


def test_thu_thap_openalex_dung_bo_dem_khong_goi_mang(
    tmp_path,
    monkeypatch
):
    monkeypatch.chdir(tmp_path)

    cau_hinh = _cau_hinh(tmp_path)

    thu_muc = tmp_path / "data/raw/openalex"
    thu_muc.mkdir(parents=True)

    (thu_muc / "nam2020_trang001.json").write_text(
        "{}",
        encoding="utf-8"
    )

    def cam_goi(self, url):
        raise AssertionError(
            "khong duoc goi mang khi bo dem da du"
        )

    monkeypatch.setattr(
        ThuThapApi,
        "goi_json",
        cam_goi
    )

    cac_tep = ThuThapOpenAlex(cau_hinh).thu_thap()

    assert [t.name for t in cac_tep] == [
        "nam2020_trang001.json"
    ]


def test_thu_thap_openalex_nam_bat_dau_lon_hon_ket_thuc(
    tmp_path
):
    with pytest.raises(LoiCauHinhError):
        ThuThapOpenAlex(
            _cau_hinh(
                tmp_path,
                nam_bat_dau=2026,
                nam_ket_thuc=2020
            )
        )
