"""Lam sach bang hop nhat OpenAlex + World Bank: suy quoc gia, bo trung, xu ly thieu."""

from __future__ import annotations

import logging
import re

import pandas as pd


from .cau_hinh import CauHinhDuAn
from .lop_co_so import DuLieuRongError, LoiCauHinhError, ThieuCotError
from .nap import TEP_CAU_HINH_MAC_DINH

LOG = logging.getLogger(__name__)


class ChuanHoaQuocGia:
    """Doi chuoi dia chi tu do (vi du "MIT, Cambridge, USA") thanh ma quoc gia ISO2."""

    def __init__(self, bang_tra: dict[str, str]) -> None:
        """Khoi tao bo chuan hoa tu bang tra ten -> ma.

        Tham so:
            bang_tra: tu dien ten quoc gia (moi cach viet) -> ma ISO2.
        """
        self._bang_tra = {self.chuan_hoa_chuoi(ten): ma for ten, ma in bang_tra.items()}

    @classmethod
    def tu_du_lieu(cls, df: pd.DataFrame, bi_danh: dict[str, str]) -> ChuanHoaQuocGia:
        """Dung bang tra tu cap (ten_quoc_gia, country_code) co san trong bang va bi danh.

        Tham so:
            df: bang hop nhat, co cot country_code va ten_quoc_gia.
            bi_danh: cac cach viet khac ten chinh thuc, lay tu cau_hinh.yaml.

        Tra ve:
            Bo chuan hoa quoc gia.
        """
        cap = df.dropna(subset=["country_code", "ten_quoc_gia"])
        bang_tra = dict(zip(cap["ten_quoc_gia"], cap["country_code"]))
        bang_tra.update(bi_danh)
        return cls(bang_tra)

    @staticmethod
    def chuan_hoa_chuoi(chuoi: str) -> str:
        """Dua chuoi ve dang so sanh duoc: chu thuong, bo chu so, bo dau cham va khoang trang thua.

        Tham so:
            chuoi: chuoi can chuan hoa, vi du " U.S.A. 02139".

        Tra ve:
            Chuoi da chuan hoa, vi du "u.s.a".
        """
        chuoi = chuoi.lower()
        chuoi = re.sub(r"\d+", " ", chuoi)
        chuoi = re.sub(r"\s+", " ", chuoi)
        chuoi = chuoi.strip(" .")
        return chuoi

    def suy_ma(self, chuoi_dia_chi: str) -> str | None:
        """Suy ma quoc gia tu cac doan (tach bang dau phay) cua moi dia chi.

        Xet tung doan tu phai sang trai vi ten nuoc thuong dung cuoi, nhung co the
        bi ma buu chinh hay ten thanh pho dung sau (vi du "..., Beijing, China, 100084").
        Moi doan phai khop nguyen ven mot ten trong bang tra, khong tim chuoi con,
        de "Indiana" khong bi nham thanh "India".

        Tham so:
            chuoi_dia_chi: mot hoac nhieu dia chi noi bang " | ".

        Tra ve:
            Ma ISO2 cua dia chi dau tien suy duoc, hoac None neu khong suy duoc.
        """
        for dia_chi in chuoi_dia_chi.split(" | "):
            for doan in reversed(dia_chi.split(",")):
                ten_chuan_hoa = self.chuan_hoa_chuoi(doan)
                if ten_chuan_hoa in self._bang_tra:
                    return self._bang_tra[ten_chuan_hoa]
        return None

    def __len__(self) -> int:
        """So cach viet trong bang tra, dung khi ghi nhat ky."""
        return len(self._bang_tra)


class BoLamSach:
    """Chay cac buoc lam sach theo thu tu co dinh tren mot ban sao cua bang."""

    def __init__(self, bi_danh: dict[str, str], khoa_ghep: list[str],
                 cot_world_bank: list[str], cot_bat_buoc: list[str],
                 cot_khong_duoc_rong: list[str], khoa_trung: list[str],
                 ngay_khong_chinh_xac: str | None = None) -> None:
        """Khoi tao bo lam sach.

        Tham so:
            bi_danh: bang bi danh quoc gia (cach viet -> ma ISO2).
            khoa_ghep: khoa (quoc gia, nam) da dung de ghep World Bank.
            cot_world_bank: cac cot lay tu World Bank can dien lai sau khi suy quoc gia.
            cot_bat_buoc: cac cot bang dau vao phai co.
            cot_khong_duoc_rong: cac cot khong duoc toan gia tri thieu.
            khoa_trung: cac cot xac dinh ban ghi trung.
            ngay_khong_chinh_xac: dang "MM-DD" cua ngay gia (nguon chi biet nam), vi du
                "01-01"; ngay co dang nay bi coi la khong xac dinh. None de bo qua buoc nay.

        Ngoai le:
            LoiCauHinhError: khi ngay_khong_chinh_xac khong dung dang "MM-DD".
        """
        if ngay_khong_chinh_xac is not None and not re.fullmatch(r"\d{2}-\d{2}",
                                                                 ngay_khong_chinh_xac):
            raise LoiCauHinhError(
                f"lam_sach.ngay_khong_chinh_xac phai co dang MM-DD, nhan duoc "
                f"{ngay_khong_chinh_xac!r}")
        self._bi_danh = dict(bi_danh)
        self._khoa_ghep = list(khoa_ghep)
        self._cot_world_bank = list(cot_world_bank)
        self._cot_bat_buoc = list(cot_bat_buoc)
        self._cot_khong_duoc_rong = list(cot_khong_duoc_rong)
        self._khoa_trung = list(khoa_trung)
        self._ngay_khong_chinh_xac = ngay_khong_chinh_xac

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinhDuAn) -> BoLamSach:
        """Dung bo lam sach tu cac khoa lam_sach, nap va nguon_api cua cau hinh.

        Tham so:
            cau_hinh: doi tuong cau hinh da doc.

        Tra ve:
            Bo lam sach.
        """
        cfg = cau_hinh.lay("lam_sach")
        chi_so = list(cau_hinh.lay("nguon_api")["worldbank"]["chi_so"])
        return cls(cfg["bi_danh_quoc_gia"],
                   cau_hinh.lay("nap")["khoa_ghep"],
                   ["ten_quoc_gia", *chi_so],
                   cfg["cot_bat_buoc"],
                   cfg["cot_khong_duoc_rong"],
                   cfg["khoa_trung"],
                   cfg.get("ngay_khong_chinh_xac"))

    @property
    def khoa_trung(self) -> list[str]:
        """Khoa xac dinh ban ghi trung: mot cong bo chi tinh mot lan cho moi quoc gia."""
        return list(self._khoa_trung)

    def kiem_tra(self, df: pd.DataFrame) -> None:
        """Kiem tra bang dau vao truoc khi lam sach.

        Tham so:
            df: bang hop nhat tu nap_du_lieu.

        Ngoai le:
            DuLieuRongError: khi bang rong hoac mot cot khong duoc rong lai toan gia tri thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        if df.empty:
            raise DuLieuRongError("Bang dau vao cua lam_sach khong co dong nao")
        thieu = [c for c in self._cot_bat_buoc + self._cot_world_bank if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Bang dau vao cua lam_sach thieu cot: {', '.join(thieu)}")
        rong = [c for c in self._cot_khong_duoc_rong if df[c].isna().all()]
        if rong:
            raise DuLieuRongError(f"Cot toan gia tri thieu: {', '.join(rong)}")

    def suy_quoc_gia(self, df: pd.DataFrame) -> pd.Series:
        """Tra ve cot country_code moi: giu ma co san, dong thieu ma thi suy tu chuoi dia chi.

        Tham so:
            df: bang hop nhat (khong bi sua).

        Tra ve:
            Cot country_code sau khi suy, cung index voi df.
        """
        chuan_hoa = ChuanHoaQuocGia.tu_du_lieu(df, self._bi_danh)
        ma_co_san = df["country_code"]
        dia_chi = df["chuoi_dia_chi"]

        # Buoc 1: chon nhung dong thieu ma nhung co dia chi
        dong_can_suy = ma_co_san.isna() & dia_chi.notna()
        # Buoc 2: suy ma cho rieng cac dong do
        ma_suy_duoc = dia_chi[dong_can_suy].map(chuan_hoa.suy_ma)

        LOG.info("Suy quoc gia: bang tra %d cach viet, %d/%d dong suy duoc",
                 len(chuan_hoa), ma_suy_duoc.notna().sum(), int(dong_can_suy.sum()))

        # Buoc 3: lap cho trong (fillna tu khop theo index)
        return ma_co_san.fillna(ma_suy_duoc)

    def lam_sach(self, df: pd.DataFrame) -> pd.DataFrame:
        """Lam sach bang theo 5 buoc, khong sua bang dau vao va giu nguyen index.

        1. Danh muc: suy country_code tu chuoi_dia_chi cho dong thieu ma.
        2. Dien lai cac cot World Bank cho dong vua co ma, lay tu dong khac cung (quoc gia, nam).
        3. Gia tri thieu: bo dong van khong co country_code (khong dong gop vao so sanh quoc gia).
        4. Ban ghi trung: bo trung theo (work_id, country_code), giu dong dau.
        5. Kieu du lieu: publication_date chuyen sang kieu ngay; ngay hong, va ngay gia
           (dang ngay_khong_chinh_xac, vi du YYYY-01-01 khi nguon chi biet nam), thanh NaT.

        Tham so:
            df: bang hop nhat tu nap_du_lieu.

        Tra ve:
            Bang moi da lam sach.

        Ngoai le:
            DuLieuRongError: khi bang rong hoac cot bat buoc toan gia tri thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        self.kiem_tra(df)
        bang = df.copy()
        so_dong_vao = len(bang)

        bang["country_code"] = self.suy_quoc_gia(bang)

        for cot in self._cot_world_bank:
            bang[cot] = bang[cot].fillna(bang.groupby(self._khoa_ghep)[cot].transform("first"))

        khong_ma = bang["country_code"].isna()
        bang = bang[~khong_ma]
        LOG.info("Gia tri thieu: bo %d dong khong co country_code", int(khong_ma.sum()))

        trung = bang.duplicated(self.khoa_trung)
        LOG.info("Ban ghi trung: bo %d dong trung theo %s, thuoc %d cong bo "
                 "(khau nap tach moi tac gia mot dong)", int(trung.sum()), self.khoa_trung,
                 bang.loc[trung, "work_id"].nunique())
        bang = bang[~trung]

        ngay = pd.to_datetime(bang["publication_date"], errors="coerce")
        hong = ngay.isna() & bang["publication_date"].notna()
        ngay_gia = pd.Series(False, index=bang.index)
        if self._ngay_khong_chinh_xac is not None:
            ngay_gia = ngay.dt.strftime("%m-%d") == self._ngay_khong_chinh_xac
        bang["publication_date"] = ngay.mask(ngay_gia)
        LOG.info("Kieu du lieu: %d ngay khong doc duoc, %d ngay gia dang %s chuyen thanh NaT",
                 int(hong.sum()), int(ngay_gia.sum()), self._ngay_khong_chinh_xac)

        LOG.info("Lam sach: vao %d dong, ra %d dong, bo %d dong",
                 so_dong_vao, len(bang), so_dong_vao - len(bang))
        return bang

    def thong_ke(self, truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
        """Dem so dong/o da xu ly o tung khuyet tat.

        Tham so:
            truoc: bang truoc khi lam sach.
            sau: bang tra ve tu lam_sach(truoc).

        Tra ve:
            Tu dien bon khoa gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.
        """
        ma_moi = self.suy_quoc_gia(truoc)
        gia_tri_thieu = int(ma_moi.isna().sum()) #số dòng country_code vẫn thiếu SAU khi suy mã
        # suy_quoc_gia chi lap cho trong (fillna), nen so dong duoc lap = so NaN truoc - so NaN sau
        so_dong_duoc_dien = int(truoc["country_code"].isna().sum()) - gia_tri_thieu
        # kieu_sai: o publication_date thanh NaT sau lam sach (ngay hong + ngay gia)
        ngay_hong = (sau["publication_date"].isna().sum()
                     - truoc.loc[sau.index, "publication_date"].isna().sum())
        return {
            "gia_tri_thieu": gia_tri_thieu,   #của cột country_code sau khi 
            "ban_ghi_trung": len(truoc) - gia_tri_thieu - len(sau),
            "kieu_sai": int(ngay_hong),
            "danh_muc_chuan_hoa": so_dong_duoc_dien,
        }


def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    """Lam sach bang hop nhat tu nap_du_lieu.

    Tham so:
        df: bang hop nhat, khong bi sua.

    Tra ve:
        Bang moi da lam sach, giu index cua df.

    Ngoai le:
        DuLieuRongError: khi bang rong hoac cot bat buoc toan gia tri thieu.
        ThieuCotError: khi thieu cot bat buoc.
    """
    cau_hinh = CauHinhDuAn(TEP_CAU_HINH_MAC_DINH)  # 1. doc cau_hinh.yaml
    bo_lam_sach = BoLamSach.tu_cau_hinh(cau_hinh)  # 2. tao bo lam sach tu cau hinh
    return bo_lam_sach.lam_sach(df)                # 3. chay 5 buoc lam sach


def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    """Dem so dong/o da xu ly o moi khuyet tat.

    Tham so:
        truoc: bang truoc khi lam sach.
        sau: bang tra ve tu lam_sach(truoc).

    Tra ve:
        Tu dien bon khoa gia_tri_thieu, ban_ghi_trung, kieu_sai, danh_muc_chuan_hoa.
    """
    cau_hinh = CauHinhDuAn(TEP_CAU_HINH_MAC_DINH)  # 1. doc cau_hinh.yaml
    bo_lam_sach = BoLamSach.tu_cau_hinh(cau_hinh)  # 2. tao bo lam sach tu cau hinh
    return bo_lam_sach.thong_ke(truoc, sau)        # 3. dem so dong/o da xu ly
