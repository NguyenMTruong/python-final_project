"""Diem vao duy nhat cua chuong trinh."""

from __future__ import annotations

import argparse
import logging
import os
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
                  "interim_merged", "processed", "nhat_ky", "tom_tat")
THU_MUC_DAU_RA = ("thu_muc_raw", "thu_muc_external", "thu_muc_interim",
                  "thu_muc_processed", "thu_muc_hinh", "thu_muc_bang")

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
    LOG.info("Lam sach xong: vao %d dong, ra %d dong, bo %d dong, da luu %s",
             len(truoc), len(sau), len(truoc) - len(sau), duong_dan["processed"])
    LOG.info("Thong ke lam sach: %s", thong_ke)


def doc_bang_sach(cau_hinh: CauHinhDuAn) -> pd.DataFrame:
    """Doc bang da lam sach trong processed.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc.

    Tra ve:
        Bang da lam sach.

    Ngoai le:
        LoiDuLieuError: khi chua co bang sach (chua chay giai doan lam-sach).
    """
    import pandas as pd

    from openalex_analysis.lop_co_so import LoiDuLieuError

    tep_vao = Path(cau_hinh.lay("duong_dan")["processed"])
    if not tep_vao.exists():
        raise LoiDuLieuError(f"Khong co tep {tep_vao}: hay chay --giai-doan lam-sach truoc")
    # giong giai_doan_lam_sach: giu ma "NA" (Namibia), chi coi o rong la gia tri thieu
    bang = pd.read_csv(tep_vao, keep_default_na=False, na_values=[""])
    LOG.info("Doc %s: %d dong, %d cot", tep_vao, len(bang), bang.shape[1])
    return bang


def giai_doan_phan_tich(cau_hinh: CauHinhDuAn) -> None:
    """Tong hop bang sach thanh cac bang ket qua csv va ghi cau tra loi vao nhat ky.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc.
    """
    from openalex_analysis import tong_hop, tra_loi_cau_hoi

    bang = doc_bang_sach(cau_hinh)
    tao_thu_muc_dau_ra(cau_hinh)
    thu_muc_bang = Path(cau_hinh.lay("duong_dan")["thu_muc_bang"])
    for ten, theo in cau_hinh.lay("phan_tich")["bang_tong_hop"].items():
        tep = thu_muc_bang / f"{ten}.csv"
        tong_hop(bang, theo).to_csv(tep, index=False, encoding="utf-8")
        LOG.info("Da luu bang %s", tep)
    LOG.info("Ket qua: %s", tra_loi_cau_hoi(bang))


def giai_doan_bieu_do(cau_hinh: CauHinhDuAn) -> None:
    """Ve cac bieu do tu bang sach vao ket_qua/hinh.

    Tham so:
        cau_hinh: doi tuong cau hinh da doc.
    """
    from openalex_analysis import ve_bieu_do

    bang = doc_bang_sach(cau_hinh)
    cac_hinh = ve_bieu_do(bang, cau_hinh.lay("duong_dan")["thu_muc_hinh"])
    LOG.info("Da ve %d bieu do: %s", len(cac_hinh), [str(h) for h in cac_hinh])


CAC_GIAI_DOAN = {"nap": giai_doan_nap, "lam-sach": giai_doan_lam_sach,
                 "phan-tich": giai_doan_phan_tich, "bieu-do": giai_doan_bieu_do}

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
        for ten in (THU_TU if args.giai_doan == "tat-ca" else [args.giai_doan]):
            if ten not in CAC_GIAI_DOAN:
                raise LoiDuLieuError(f"Giai doan '{ten}' chua duoc cai dat")
            bat_dau = time.perf_counter()
            LOG.info("Bat dau giai doan %s", ten)
            CAC_GIAI_DOAN[ten](cau_hinh)
            LOG.info("Xong giai doan %s sau %.1f giay", ten, time.perf_counter() - bat_dau)
            print(f"[xong] {ten}")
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
    