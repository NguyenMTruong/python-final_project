"""Diem vao duy nhat cua chuong trinh."""

from __future__ import annotations

import argparse
import json
import logging
import os
import platform
import sys
import time
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import pandas as pd

    from openalex_analysis.cau_hinh import CauHinhDuAn

THU_TU = ["nap", "lam-sach", "phan-tich", "bieu-do"]
LOG = logging.getLogger("chay")

KHOA_DUONG_DAN = ("thu_muc_raw", "thu_muc_external", "thu_muc_interim",
                  "thu_muc_processed", "thu_muc_hinh", "thu_muc_bang",
                  "interim_merged", "processed", "thong_ke_lam_sach", "nhat_ky", "tom_tat")
THU_MUC_DAU_RA = ("thu_muc_raw", "thu_muc_external", "thu_muc_interim",
                  "thu_muc_processed", "thu_muc_hinh", "thu_muc_bang")

# cac khoa cap ngoai cung cua tom_tat.json, dung thu tu muc 5.4 de bai
KHOA_TOM_TAT = ("nhom", "thanh_vien", "cau_hoi", "nguon_du_lieu", "so_dong_tho",
                "so_dong_sach", "thong_ke_lam_sach", "ket_qua", "hinh", "bang", "seed",
                "phien_ban_python", "thoi_gian_chay_giay")
# phan tich GDP: chi dua cac con so vao ket_qua, bang chi tiet nam trong tong_hop_nhom_gdp.csv
KHOA_GDP_TRONG_KET_QUA = ("tuong_quan_spearman_gdp_so_cong_bo",
                          "tuong_quan_spearman_gdp_ty_le_oa",
                          "chenh_lech_ty_le_oa_cao_thap_pct")

def doc_tham_so(argv: list[str] | None = None) -> argparse.Namespace:
    """Doc tham so dong lenh.

    Tham so:
        argv: danh sach tham so, mac dinh lay tu sys.argv.

    Tra ve:
        Doi tuong chua giai_doan va cau_hinh.
    """
    parser = argparse.ArgumentParser(description="Chay chuong trinh phan tich cong bo.")
    parser.add_argument("--giai-doan", required=True, choices=[*THU_TU, "tat-ca"])
    parser.add_argument("--cau-hinh", default="cau_hinh.yaml",
                        help="duong dan toi cau_hinh.yaml, tinh tu thu muc goc kho ma")
    return parser.parse_args(argv)


def cai_nhat_ky(tep_log: Path, ghi_de: bool) -> None:
    """Cau hinh logging ghi vao tep nhat ky.

    Tham so:
        tep_log: duong dan tep nhat ky.
        ghi_de: True de xoa nhat ky cu (chay tat-ca), False de ghi noi tiep.
    """
    tep_log.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(filename=tep_log, filemode="w" if ghi_de else "a",
                        level=logging.INFO, encoding="utf-8",
                        format="%(asctime)s %(levelname)s %(name)s: %(message)s")

def kiem_tra_duong_dan(cau_hinh: CauHinhDuAn) -> None:
    """Kiem tra nhom duong_dan co du cac khoa can dung.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc.

    Ngoai le:
        LoiCauHinhError: khi nhom duong_dan thieu khoa, kem ten cac khoa thieu.
    """
    from openalex_analysis.lop_co_so import LoiCauHinhError

    thieu = [k for k in KHOA_DUONG_DAN if k not in cau_hinh.lay("duong_dan")]
    if thieu:
        raise LoiCauHinhError(f"cau_hinh.yaml, nhom duong_dan thieu khoa: {', '.join(thieu)}")

def tao_thu_muc_dau_ra(cau_hinh: CauHinhDuAn) -> None:
    """Tao cac thu muc du lieu va ket qua neu chua co.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc.
    """
    duong_dan = cau_hinh.lay("duong_dan")
    for ten in THU_MUC_DAU_RA:
        Path(duong_dan[ten]).mkdir(parents=True, exist_ok=True)


def giai_doan_nap(cau_hinh: CauHinhDuAn) -> None:
    """Thu thap du lieu con thieu vao data/raw, nap, ghep va luu bang hop nhat vao interim.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc.
    """
    from openalex_analysis import nap_du_lieu
    from openalex_analysis.nap import ThuThapOpenAlex, ThuThapWorldBank

    tao_thu_muc_dau_ra(cau_hinh)
    duong_dan = cau_hinh.lay("duong_dan")
    ThuThapOpenAlex(cau_hinh).thu_thap()
    ThuThapWorldBank(cau_hinh).thu_thap()
    bang = nap_du_lieu(duong_dan["thu_muc_raw"])
    bang.to_csv(duong_dan["interim_merged"], index=False, encoding="utf-8")
    LOG.info("Nap xong: %d dong, %d cot, da luu %s",
             len(bang), bang.shape[1], duong_dan["interim_merged"])

def giai_doan_lam_sach(cau_hinh: CauHinhDuAn) -> None:
    """Doc bang hop nhat trong interim, lam sach va luu bang sach vao processed.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc.

    Ngoai le:
        LoiDuLieuError: khi chua co bang hop nhat (chua chay giai doan nap).
    """
    import pandas as pd

    from openalex_analysis import lam_sach, thong_ke_lam_sach
    from openalex_analysis.lop_co_so import LoiDuLieuError

    duong_dan = cau_hinh.lay("duong_dan")
    tep_vao = Path(duong_dan["interim_merged"])
    if not tep_vao.exists():
        raise LoiDuLieuError(f"Khong co tep {tep_vao}: hay chay --giai-doan nap truoc")

    # keep_default_na=False: giu ma "NA" (Namibia), chi coi o rong la gia tri thieu
    truoc = pd.read_csv(tep_vao, keep_default_na=False, na_values=[""])
    sau = lam_sach(truoc)
    thong_ke = thong_ke_lam_sach(truoc, sau)

    tao_thu_muc_dau_ra(cau_hinh)
    sau.to_csv(duong_dan["processed"], index=False, encoding="utf-8")
    Path(duong_dan["thong_ke_lam_sach"]).write_text(
        json.dumps({"so_dong_tho": len(truoc), "so_dong_sach": len(sau),
                    "thong_ke_lam_sach": thong_ke}, ensure_ascii=False, indent=2),
        encoding="utf-8")
    LOG.info("Lam sach xong: vao %d dong, ra %d dong, bo %d dong, da luu %s",
             len(truoc), len(sau), len(truoc) - len(sau), duong_dan["processed"])
    LOG.info("Thong ke lam sach: %s, da luu %s", thong_ke, duong_dan["thong_ke_lam_sach"])


def _doc_du_lieu_sach(cau_hinh: CauHinhDuAn) -> pd.DataFrame:
    """Doc bang da lam sach, bao loi ro rang neu chua chay giai doan lam sach."""
    import pandas as pd

    from openalex_analysis.lop_co_so import LoiDuLieuError

    tep = Path(cau_hinh.lay("duong_dan")["processed"])
    if not tep.exists():
        raise LoiDuLieuError(f"Khong co tep {tep}: hay chay --giai-doan lam-sach truoc")
    return pd.read_csv(tep, keep_default_na=False, na_values=[""])


def ghi_tom_tat(cau_hinh: CauHinhDuAn, cap_nhat: dict[str, object]) -> Path:
    """Cap nhat mot so khoa cua tom_tat.json, giu nguyen cac khoa con lai.

    Tep luon co du va dung thu tu cac khoa trong KHOA_TOM_TAT; khoa chua co gia tri
    ghi null, khoa ngoai danh sach (vi du tu khuon cu) bi bo.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc.
        cap_nhat: cac khoa va gia tri moi.

    Tra ve:
        Duong dan tep tom_tat.json.
    """
    tep = Path(cau_hinh.lay("duong_dan")["tom_tat"])
    cu = json.loads(tep.read_text(encoding="utf-8")) if tep.exists() else {}
    moi = {**cu, **cap_nhat}
    tep.parent.mkdir(parents=True, exist_ok=True)
    tep.write_text(json.dumps({k: moi.get(k) for k in KHOA_TOM_TAT},
                              ensure_ascii=False, indent=2), encoding="utf-8")
    return tep


def liet_ke_nguon_du_lieu(cau_hinh: CauHinhDuAn) -> list[dict[str, str]]:
    """Lap danh sach nguon du lieu cho tom_tat.json tu nhom nguon_api cua cau hinh.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc.

    Tra ve:
        Moi nguon mot tu dien co khoa ten, loai, duong_dan (duong dan tuong doi).
    """
    raw = Path(cau_hinh.lay("duong_dan")["thu_muc_raw"])
    nguon: list[dict[str, str]] = []
    for ten, cfg in cau_hinh.lay("nguon_api").items():
        nguon.append({"ten": ten, "loai": "rest api json, phan trang",
                      "duong_dan": (raw / cfg["thu_muc_con"]).as_posix()})
        if "tep_quoc_gia" in cfg:
            nguon.append({"ten": f"{ten} danh sach quoc gia", "loai": "json",
                          "duong_dan": Path(cfg["tep_quoc_gia"]).as_posix()})
    return nguon


def giai_doan_phan_tich(cau_hinh: CauHinhDuAn) -> None:
    """Tong hop du lieu da lam sach, ghi cac bang ket qua va tom_tat.json theo muc 5.4.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc.

    Ngoai le:
        LoiDuLieuError: khi chua co bang sach hoac tep thong ke lam sach
            (chua chay giai doan lam-sach).
    """
    from openalex_analysis.lop_co_so import LoiDuLieuError
    from openalex_analysis.phan_tich import BoPhanTichCongBo

    tao_thu_muc_dau_ra(cau_hinh)
    df = _doc_du_lieu_sach(cau_hinh)
    duong_dan = cau_hinh.lay("duong_dan")
    tep_thong_ke = Path(duong_dan["thong_ke_lam_sach"])
    if not tep_thong_ke.exists():
        raise LoiDuLieuError(f"Khong co tep {tep_thong_ke}: hay chay --giai-doan lam-sach truoc")
    lam_sach_info = json.loads(tep_thong_ke.read_text(encoding="utf-8"))

    cfg = cau_hinh.lay("phan_tich")
    bo = BoPhanTichCongBo(
        nguong_toi_thieu=int(cfg.get("nguong_cong_bo_toi_thieu", 30)),
        top_n=int(cfg.get("top_n_quoc_gia", 10)),
    )
    tra_loi = bo.tra_loi(df)
    # ket_qua chi chua so hoac chuoi (muc 5.4); bang nhom GDP day du nam trong tep csv
    ket_qua = {k: v for k, v in tra_loi.items() if not isinstance(v, (dict, list))}
    gdp = tra_loi.get("phan_tich_gdp") or {}
    ket_qua.update({k: gdp[k] for k in KHOA_GDP_TRONG_KET_QUA if k in gdp})

    bang_quoc_gia = bo.tong_hop_theo(df, ["country_code"])
    tep_bang = Path(duong_dan["thu_muc_bang"]) / "tong_hop_quoc_gia.csv"
    bang_quoc_gia.to_csv(tep_bang, index=False, encoding="utf-8")
    cac_bang = [tep_bang]
    if "gdp_dau_nguoi" in df.columns:
        _, bang_nhom_gdp = bo.tong_hop_theo_nhom_gdp(df)
        tep_nhom_gdp = Path(duong_dan["thu_muc_bang"]) / "tong_hop_nhom_gdp.csv"
        bang_nhom_gdp.to_csv(tep_nhom_gdp, index=False, encoding="utf-8")
        cac_bang.append(tep_nhom_gdp)
        LOG.info("Phan tich GDP xong: da luu %s", tep_nhom_gdp)

    du_an = cau_hinh.lay("du_an")
    tep_tom_tat = ghi_tom_tat(cau_hinh, {
        "nhom": str(du_an["nhom"]),
        "thanh_vien": [str(ma) for ma in du_an["thanh_vien"]],
        "cau_hoi": str(du_an["cau_hoi"]).strip(),
        "nguon_du_lieu": liet_ke_nguon_du_lieu(cau_hinh),
        "so_dong_tho": int(lam_sach_info["so_dong_tho"]),
        "so_dong_sach": len(df),
        "thong_ke_lam_sach": lam_sach_info["thong_ke_lam_sach"],
        "ket_qua": ket_qua,
        # giai doan bieu-do se ghi lai danh sach nay sau khi ve
        "hinh": sorted(tep.as_posix() for tep in Path(duong_dan["thu_muc_hinh"]).glob("*.png")),
        "bang": [tep.as_posix() for tep in cac_bang],
        "seed": int(du_an["seed"]),
        "phien_ban_python": platform.python_version(),
    })
    LOG.info("Phan tich xong: %d dong, %d quoc gia, da luu %s va %d bang",
             len(df), len(bang_quoc_gia), tep_tom_tat, len(cac_bang))


def giai_doan_bieu_do(cau_hinh: CauHinhDuAn) -> None:
    """Ve cac bieu do tu bang da lam sach; neu da co tom_tat.json thi cap nhat khoa hinh.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc.
    """
    from openalex_analysis.bieu_do import BoVeBieuDo

    tao_thu_muc_dau_ra(cau_hinh)
    df = _doc_du_lieu_sach(cau_hinh)
    bo_ve = BoVeBieuDo.tu_cau_hinh(cau_hinh)
    tep_bieu_do = bo_ve.ve(df, cau_hinh.lay("duong_dan")["thu_muc_hinh"])
    if Path(cau_hinh.lay("duong_dan")["tom_tat"]).exists():
        ghi_tom_tat(cau_hinh, {"hinh": [Path(tep).as_posix() for tep in tep_bieu_do]})
    LOG.info("Ve xong %d bieu do: %s", len(tep_bieu_do),
             ", ".join(str(tep) for tep in tep_bieu_do))


CAC_GIAI_DOAN = {
    "nap": giai_doan_nap,
    "lam-sach": giai_doan_lam_sach,
    "phan-tich": giai_doan_phan_tich,
    "bieu-do": giai_doan_bieu_do,
}

def main(argv: list[str] | None = None) -> int:
    """Chay cac giai doan duoc chon.

    Tham so:
        argv: danh sach tham so, mac dinh lay tu sys.argv.

    Tra ve:
        Ma thoat: 0 neu thanh cong, 1 neu co loi.
    """
    args = doc_tham_so(argv)
    goc = Path(__file__).resolve().parent
    sys.path.insert(0, str(goc / "src"))
    from openalex_analysis.cau_hinh import CauHinhDuAn
    from openalex_analysis.lop_co_so import LoiDuLieuError

    try:
        cau_hinh = CauHinhDuAn(goc / args.cau_hinh)
        os.chdir(goc)   # moi duong dan trong cau_hinh.yaml tinh tu thu muc goc kho
        kiem_tra_duong_dan(cau_hinh)
        cai_nhat_ky(Path(cau_hinh.lay("duong_dan")["nhat_ky"]),
                    ghi_de=args.giai_doan == "tat-ca")
        cac_giai_doan = THU_TU if args.giai_doan == "tat-ca" else [args.giai_doan]
        bat_dau_tong = time.perf_counter()
        for ten in cac_giai_doan:
            if ten not in CAC_GIAI_DOAN:
                raise LoiDuLieuError(f"Giai doan '{ten}' chua duoc cai dat")
            bat_dau = time.perf_counter()
            LOG.info("Bat dau giai doan %s", ten)
            CAC_GIAI_DOAN[ten](cau_hinh)
            LOG.info("Xong giai doan %s sau %.1f giay", ten, time.perf_counter() - bat_dau)
            print(f"[xong] {ten}")
        # thoi gian chi ghi khi lan chay nay co tao hoac sua tom_tat.json
        if ({"phan-tich", "bieu-do"} & set(cac_giai_doan)
                and Path(cau_hinh.lay("duong_dan")["tom_tat"]).exists()):
            ghi_tom_tat(cau_hinh, {"thoi_gian_chay_giay":
                                   round(time.perf_counter() - bat_dau_tong, 1)})
    except LoiDuLieuError as loi:
        LOG.error("%s", loi)
        print(f"[loi] {loi}", file=sys.stderr)
        return 1
    except Exception as loi:
        logging.exception("Loi khong du kien")
        print(f"[loi] Loi khong du kien ({type(loi).__name__}): {loi}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
    