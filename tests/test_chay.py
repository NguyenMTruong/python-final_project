import json
from pathlib import Path

import pandas as pd

import chay
from openalex_analysis.bieu_do import BoVeBieuDo


class CauHinhThu:
    def __init__(self, duong_dan, phan_tich=None, bieu_do=None):
        self._du_lieu = {
            "duong_dan": duong_dan,
            "phan_tich": phan_tich or {},
            "bieu_do": bieu_do or {},
        }

    def lay(self, khoa):
        return self._du_lieu[khoa]


def _duong_dan(tmp_path):
    return {
        "thu_muc_raw": str(tmp_path / "raw"),
        "thu_muc_external": str(tmp_path / "external"),
        "thu_muc_interim": str(tmp_path / "interim"),
        "thu_muc_processed": str(tmp_path / "processed"),
        "thu_muc_hinh": str(tmp_path / "hinh"),
        "thu_muc_bang": str(tmp_path / "bang"),
        "interim_merged": str(tmp_path / "interim" / "merged.csv"),
        "processed": str(tmp_path / "processed" / "clean.csv"),
        "nhat_ky": str(tmp_path / "nhat_ky.log"),
        "tom_tat": str(tmp_path / "tom_tat.json"),
    }


def _tao_bang_sach(tep):
    tep.parent.mkdir(parents=True, exist_ok=True)
    pd.DataFrame(
        [
            ("W1", 2020, "US", True, 5, 70000),
            ("W2", 2020, "US", False, 1, 70000),
            ("W3", 2021, "VN", True, 2, 3500),
            ("W4", 2021, "VN", False, 4, 3500),
        ],
        columns=["work_id", "publication_year", "country_code", "is_oa",
                 "cited_by_count", "gdp_dau_nguoi"],
    ).to_csv(tep, index=False)


def test_giai_doan_phan_tich_tao_tom_tat_va_bang_quoc_gia(tmp_path):
    duong_dan = _duong_dan(tmp_path)
    _tao_bang_sach(Path(duong_dan["processed"]))
    cau_hinh = CauHinhThu(
        duong_dan,
        phan_tich={"top_n_quoc_gia": 1, "nguong_cong_bo_toi_thieu": 1},
    )

    chay.giai_doan_phan_tich(cau_hinh)

    tom_tat = json.loads(Path(duong_dan["tom_tat"]).read_text(encoding="utf-8"))
    bang = pd.read_csv(Path(duong_dan["thu_muc_bang"]) / "tong_hop_quoc_gia.csv")
    bang_gdp = pd.read_csv(
        Path(duong_dan["thu_muc_bang"]) / "tong_hop_nhom_gdp.csv"
    )
    assert tom_tat["tong_so_dong_quoc_gia_cong_bo"] == 4
    assert tom_tat["quoc_gia_nhieu_cong_bo_nhat"] == "US"
    assert bang["country_code"].tolist() == ["US", "VN"]
    assert bang["so_cong_bo"].tolist() == [2, 2]
    assert "phan_tich_gdp" in tom_tat
    assert bang_gdp["so_quoc_gia"].sum() == 2


def test_giai_doan_bieu_do_tao_bon_png(tmp_path):
    duong_dan = _duong_dan(tmp_path)
    _tao_bang_sach(Path(duong_dan["processed"]))
    cau_hinh = CauHinhThu(
        duong_dan,
        phan_tich={"top_n_quoc_gia": 2, "nguong_cong_bo_toi_thieu": 1},
        bieu_do={"so_quoc_gia_duong": 2, "dpi": 150},
    )

    chay.giai_doan_bieu_do(cau_hinh)

    tep_anh = sorted(Path(duong_dan["thu_muc_hinh"]).glob("*.png"))
    assert [tep.name for tep in tep_anh] == sorted(BoVeBieuDo.TEN_TEP)
    assert all(tep.stat().st_size > 0 for tep in tep_anh)


def test_lenh_tat_ca_goi_cac_giai_doan_theo_dung_thu_tu(tmp_path, monkeypatch, capsys):
    assert set(chay.CAC_GIAI_DOAN) == set(chay.THU_TU)

    duong_dan = _duong_dan(tmp_path)
    du_lieu_cau_hinh = {
        "du_an": {"seed": 1},
        "duong_dan": duong_dan,
        "nguon_api": {},
        "nap": {},
        "lam_sach": {},
    }
    tep_cau_hinh = tmp_path / "cau_hinh.json"
    tep_cau_hinh.write_text(json.dumps(du_lieu_cau_hinh), encoding="utf-8")
    da_chay = []
    monkeypatch.setattr(
        chay,
        "CAC_GIAI_DOAN",
        {ten: lambda cau_hinh, ten=ten: da_chay.append(ten) for ten in chay.THU_TU},
    )
    monkeypatch.chdir(tmp_path)

    assert chay.main(["--giai-doan", "tat-ca", "--cau-hinh", str(tep_cau_hinh)]) == 0

    assert da_chay == chay.THU_TU
    assert capsys.readouterr().out.splitlines() == [f"[xong] {ten}" for ten in chay.THU_TU]
