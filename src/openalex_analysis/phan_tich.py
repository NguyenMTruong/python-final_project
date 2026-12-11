"""Phan tich bang cong bo da lam sach: tong hop theo nhom va tra loi cau hoi phan tich.

Cau hoi: so cong bo va ty le truy cap mo (OA) phan bo the nao giua cac quoc gia, va nhom
quoc gia dan dau chenh lech ra sao so voi cac quoc gia con lai.

Quy uoc dem: moi dong cua bang sach la mot cap (cong bo, quoc gia). Mot cong bo co tac gia
o hai nuoc duoc tinh cho ca hai nuoc (dem nguyen, khong chia phan), nen tong so cong bo
cua cac quoc gia lon hon so cong bo khong lap.
"""

from __future__ import annotations

import logging
from typing import Any

import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import DuLieuRongError, LoiCauHinhError, LoiDuLieuError, ThieuCotError
from .nap import TEP_CAU_HINH_MAC_DINH

LOG = logging.getLogger(__name__)

COT_CONG_BO = "work_id"
COT_QUOC_GIA = "country_code"
COT_NAM = "publication_year"
COT_OA = "is_oa"
COT_TRICH_DAN = "cited_by_count"
NHOM_DAN_DAU = "dan_dau"
NHOM_CON_LAI = "con_lai"


class ThamSoPhanTich:
    """Giu cac tham so cua nhom `phan_tich` trong cau_hinh.yaml."""

    KHOA_BAT_BUOC = ("so_nhom_dan_dau", "so_cong_bo_toi_thieu", "lam_tron")

    def __init__(self, so_nhom_dan_dau: int, so_cong_bo_toi_thieu: int, lam_tron: int) -> None:
        """Kiem tra va luu tham so.

        Tham so:
            so_nhom_dan_dau: so quoc gia thuoc nhom dan dau (xep theo so cong bo).
            so_cong_bo_toi_thieu: so cong bo toi thieu de ty le OA cua mot nuoc dang tin.
            lam_tron: so chu so thap phan khi bao cao ket qua.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi mot tham so khong phai so nguyen hop le.
        """
        for ten, gia_tri, nho_nhat in (("so_nhom_dan_dau", so_nhom_dan_dau, 1),
                                       ("so_cong_bo_toi_thieu", so_cong_bo_toi_thieu, 1),
                                       ("lam_tron", lam_tron, 0)):
            if not isinstance(gia_tri, int) or isinstance(gia_tri, bool) or gia_tri < nho_nhat:
                raise LoiCauHinhError(
                    f"cau_hinh.yaml, phan_tich.{ten} phai la so nguyen >= {nho_nhat}")
        self._so_nhom_dan_dau = so_nhom_dan_dau
        self._so_cong_bo_toi_thieu = so_cong_bo_toi_thieu
        self._lam_tron = lam_tron

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinhDuAn) -> ThamSoPhanTich:
        """Dung tham so tu nhom `phan_tich` cua cau hinh.

        Tham so:
            cau_hinh: doi tuong cau hinh da doc.

        Tra ve:
            Doi tuong ThamSoPhanTich.

        Ngoai le:
            LoiCauHinhError: khi thieu nhom phan_tich, thieu khoa hoac gia tri sai.
        """
        nhom = cau_hinh.lay("phan_tich")
        thieu = [k for k in cls.KHOA_BAT_BUOC if k not in nhom]
        if thieu:
            raise LoiCauHinhError(f"cau_hinh.yaml, nhom phan_tich thieu khoa: {', '.join(thieu)}")
        return cls(nhom["so_nhom_dan_dau"], nhom["so_cong_bo_toi_thieu"], nhom["lam_tron"])

    @property
    def so_nhom_dan_dau(self) -> int:
        """So quoc gia thuoc nhom dan dau."""
        return self._so_nhom_dan_dau

    @property
    def so_cong_bo_toi_thieu(self) -> int:
        """So cong bo toi thieu de ty le OA cua mot quoc gia duoc xep hang."""
        return self._so_cong_bo_toi_thieu

    @property
    def lam_tron(self) -> int:
        """So chu so thap phan khi bao cao ket qua."""
        return self._lam_tron

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta cac tham so."""
        return (f"ThamSoPhanTich(so_nhom_dan_dau={self._so_nhom_dan_dau}, "
                f"so_cong_bo_toi_thieu={self._so_cong_bo_toi_thieu}, "
                f"lam_tron={self._lam_tron})")


class TongHopCongBo:
    """Tong hop so cong bo, so cong bo OA, ty le OA va trich dan trung vi theo cot chi dinh."""

    COT_CAN_CO = (COT_CONG_BO, COT_OA, COT_TRICH_DAN)

    def __init__(self, tham_so: ThamSoPhanTich) -> None:
        """Khoi tao bo tong hop.

        Tham so:
            tham_so: tham so phan tich (dung so_cong_bo_toi_thieu de danh dau du mau).

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        self._tham_so = tham_so

    def kiem_tra(self, df: pd.DataFrame, theo: list[str]) -> None:
        """Kiem tra bang va danh sach cot nhom truoc khi tong hop.

        Tham so:
            df: bang can kiem tra.
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            None.

        Ngoai le:
            DuLieuRongError: khi bang rong hoac mot cot nhom toan gia tri thieu.
            LoiDuLieuError: khi `theo` rong hoac cot is_oa co gia tri thieu.
            ThieuCotError: khi thieu mot cot can co hoac mot cot trong `theo`.
        """
        if df.empty:
            raise DuLieuRongError("Bang dau vao cua tong_hop khong co dong nao")
        if not theo:
            raise LoiDuLieuError("Danh sach cot nhom `theo` khong duoc rong")
        thieu = [c for c in [*self.COT_CAN_CO, *theo] if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Bang thieu cot: {', '.join(dict.fromkeys(thieu))}")
        rong = [c for c in theo if df[c].isna().all()]
        if rong:
            raise DuLieuRongError(f"Cot nhom toan gia tri thieu: {', '.join(rong)}")
        if df[COT_OA].isna().any():
            raise LoiDuLieuError(f"Cot {COT_OA} con gia tri thieu, hay lam sach truoc")

    def tong_hop(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop theo cac cot `theo`, moi cong bo chi tinh mot lan trong moi nhom.

        Tham so:
            df: bang du lieu da lam sach.
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi, moi dong la mot nhom, cac cot: `theo`, so_cong_bo, so_cong_bo_oa,
            ty_le_oa, trung_vi_trich_dan, du_mau; xep giam dan theo so_cong_bo.

        Ngoai le:
            Nhu kiem_tra.
        """
        self.kiem_tra(df, theo)
        goc = df.drop_duplicates(subset=list(dict.fromkeys([COT_CONG_BO, *theo])))
        goc = goc.assign(_la_oa=goc[COT_OA].astype(bool))
        bang = goc.groupby(theo).agg(so_cong_bo=(COT_CONG_BO, "size"),
                                     so_cong_bo_oa=("_la_oa", "sum"),
                                     trung_vi_trich_dan=(COT_TRICH_DAN, "median"))
        bang["ty_le_oa"] = bang["so_cong_bo_oa"] / bang["so_cong_bo"]
        bang["du_mau"] = bang["so_cong_bo"] >= self._tham_so.so_cong_bo_toi_thieu
        bang = bang[["so_cong_bo", "so_cong_bo_oa", "ty_le_oa", "trung_vi_trich_dan", "du_mau"]]
        bang = bang.reset_index()
        return bang.sort_values(["so_cong_bo", *theo], ascending=[False] + [True] * len(theo),
                                kind="stable").reset_index(drop=True)

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta bo tong hop."""
        return f"TongHopCongBo(so_cong_bo_toi_thieu={self._tham_so.so_cong_bo_toi_thieu})"


class PhanNhomQuocGia:
    """Chia quoc gia thanh nhom dan dau (nhieu cong bo nhat) va nhom con lai."""

    def __init__(self, tham_so: ThamSoPhanTich) -> None:
        """Khoi tao bo phan nhom.

        Tham so:
            tham_so: tham so phan tich (dung so_nhom_dan_dau).

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        self._tham_so = tham_so

    def chon_dan_dau(self, theo_quoc_gia: pd.DataFrame) -> list[str]:
        """Chon cac quoc gia dan dau theo so cong bo, hoa thi xep theo ma quoc gia.

        Tham so:
            theo_quoc_gia: bang tong hop theo country_code (ket qua TongHopCongBo).

        Tra ve:
            Danh sach ma quoc gia thuoc nhom dan dau, theo thu tu giam dan.

        Ngoai le:
            LoiDuLieuError: khi so quoc gia khong lon hon so_nhom_dan_dau, vi khi do khong
                con nhom con lai de so sanh.
        """
        n = self._tham_so.so_nhom_dan_dau
        if len(theo_quoc_gia) <= n:
            raise LoiDuLieuError(
                f"Chi co {len(theo_quoc_gia)} quoc gia, can nhieu hon so_nhom_dan_dau={n} "
                "de co nhom con lai")
        xep = theo_quoc_gia.sort_values(["so_cong_bo", COT_QUOC_GIA], ascending=[False, True],
                                        kind="stable")
        return xep[COT_QUOC_GIA].head(n).tolist()

    def gan_nhom(self, theo_quoc_gia: pd.DataFrame) -> pd.Series:
        """Gan nhan nhom cho tung quoc gia.

        Tham so:
            theo_quoc_gia: bang tong hop theo country_code.

        Tra ve:
            Cot nhan "dan_dau" hoac "con_lai", cung index voi bang dau vao.

        Ngoai le:
            LoiDuLieuError: nhu chon_dan_dau.
        """
        dan_dau = self.chon_dan_dau(theo_quoc_gia)
        la_dan_dau = theo_quoc_gia[COT_QUOC_GIA].isin(dan_dau)
        return la_dan_dau.map({True: NHOM_DAN_DAU, False: NHOM_CON_LAI})

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta bo phan nhom."""
        return f"PhanNhomQuocGia(so_nhom_dan_dau={self._tham_so.so_nhom_dan_dau})"


class SoSanhNhom:
    """So sanh nhom quoc gia dan dau voi nhom con lai, tong the va theo nam."""

    def __init__(self, tong_hop: TongHopCongBo, phan_nhom: PhanNhomQuocGia) -> None:
        """Khoi tao bo so sanh.

        Tham so:
            tong_hop: bo tong hop dung de tinh so cong bo, ty le OA.
            phan_nhom: bo chia nhom quoc gia.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        self._tong_hop = tong_hop
        self._phan_nhom = phan_nhom

    @staticmethod
    def _them_ty_le(bang: pd.DataFrame) -> pd.DataFrame:
        """Them cot ty_le_oa = so_cong_bo_oa / so_cong_bo vao bang da cong don."""
        bang = bang.copy()
        bang["ty_le_oa"] = bang["so_cong_bo_oa"] / bang["so_cong_bo"]
        return bang

    def bang_quoc_gia(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tong hop theo quoc gia kem nhan nhom.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Bang tong hop theo country_code, them cot `nhom`.

        Ngoai le:
            DuLieuRongError, ThieuCotError, LoiDuLieuError: nhu TongHopCongBo va PhanNhomQuocGia.
        """
        theo_quoc_gia = self._tong_hop.tong_hop(df, [COT_QUOC_GIA])
        theo_quoc_gia["nhom"] = self._phan_nhom.gan_nhom(theo_quoc_gia)
        return theo_quoc_gia

    def bang_hai_nhom(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh so quoc gia, so cong bo, ty trong va ty le OA gop cua hai nhom.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Bang hai dong (dan_dau, con_lai), cac cot: nhom, so_quoc_gia, so_cong_bo,
            so_cong_bo_oa, trung_vi_so_cong_bo, ty_trong_cong_bo, ty_le_oa.

        Ngoai le:
            Nhu bang_quoc_gia.
        """
        theo_quoc_gia = self.bang_quoc_gia(df)
        gop = theo_quoc_gia.groupby("nhom").agg(
            so_quoc_gia=(COT_QUOC_GIA, "size"), so_cong_bo=("so_cong_bo", "sum"),
            so_cong_bo_oa=("so_cong_bo_oa", "sum"),
            trung_vi_so_cong_bo=("so_cong_bo", "median"))
        gop = gop.reindex([NHOM_DAN_DAU, NHOM_CON_LAI])
        gop["ty_trong_cong_bo"] = gop["so_cong_bo"] / gop["so_cong_bo"].sum()
        return self._them_ty_le(gop).reset_index()

    def chenh_lech_theo_nam(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh ty le OA gop cua hai nhom theo tung nam, nhom co dinh theo ca giai doan.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Bang moi dong la mot nam, cot: publication_year, ty_le_oa_dan_dau,
            ty_le_oa_con_lai, chenh_lech_diem_phan_tram (dan_dau tru con_lai, don vi %).

        Ngoai le:
            Nhu bang_quoc_gia.
        """
        nhom_cua = self.bang_quoc_gia(df).set_index(COT_QUOC_GIA)["nhom"]
        theo_nam = self._tong_hop.tong_hop(df, [COT_NAM, COT_QUOC_GIA])
        theo_nam["nhom"] = theo_nam[COT_QUOC_GIA].map(nhom_cua)
        gop = theo_nam.groupby([COT_NAM, "nhom"])[["so_cong_bo", "so_cong_bo_oa"]].sum()
        ty_le = self._them_ty_le(gop)["ty_le_oa"].unstack("nhom")
        ty_le = ty_le.reindex(columns=[NHOM_DAN_DAU, NHOM_CON_LAI])
        ty_le.columns = ["ty_le_oa_dan_dau", "ty_le_oa_con_lai"]
        ty_le["chenh_lech_diem_phan_tram"] = (
            ty_le["ty_le_oa_dan_dau"] - ty_le["ty_le_oa_con_lai"]) * 100
        return ty_le.reset_index()

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta bo so sanh."""
        return f"SoSanhNhom({self._tong_hop!r}, {self._phan_nhom!r})"


class PhanTichCauHoi:
    """Tra loi cau hoi phan tich bang mot tu dien cac con so va chuoi."""

    def __init__(self, so_sanh: SoSanhNhom, tham_so: ThamSoPhanTich) -> None:
        """Khoi tao bo tra loi.

        Tham so:
            so_sanh: bo so sanh nhom dan dau voi nhom con lai.
            tham_so: tham so phan tich (dung lam_tron va so_cong_bo_toi_thieu).

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        self._so_sanh = so_sanh
        self._tham_so = tham_so

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinhDuAn) -> PhanTichCauHoi:
        """Dung bo tra loi day du tu cau hinh.

        Tham so:
            cau_hinh: doi tuong cau hinh da doc.

        Tra ve:
            Doi tuong PhanTichCauHoi.

        Ngoai le:
            LoiCauHinhError: khi nhom phan_tich thieu hoac sai.
        """
        tham_so = ThamSoPhanTich.tu_cau_hinh(cau_hinh)
        so_sanh = SoSanhNhom(TongHopCongBo(tham_so), PhanNhomQuocGia(tham_so))
        return cls(so_sanh, tham_so)

    def tra_loi(self, df: pd.DataFrame) -> dict[str, object]:
        """Tinh cac con so tra loi cau hoi phan tich.

        Tham so:
            df: bang du lieu da lam sach.

        Tra ve:
            Tu dien khoa -> so hoac chuoi, dung lam khoa "ket_qua" cua tom_tat.json.
            Ty le la so tu 0 den 1, chenh lech OA tinh theo diem phan tram.

        Ngoai le:
            DuLieuRongError: khi bang rong, cot nhom toan thieu hoac khong quoc gia nao
                dat so_cong_bo_toi_thieu.
            ThieuCotError: khi bang thieu cot can co.
            LoiDuLieuError: khi so quoc gia khong lon hon so_nhom_dan_dau.
        """
        n = self._tham_so.lam_tron
        theo_quoc_gia = self._so_sanh.bang_quoc_gia(df)
        hai_nhom = self._so_sanh.bang_hai_nhom(df).set_index("nhom")
        theo_nam = self._so_sanh.chenh_lech_theo_nam(df)
        du_mau = theo_quoc_gia[theo_quoc_gia["du_mau"]]
        if du_mau.empty:
            raise DuLieuRongError(
                "Khong quoc gia nao dat so_cong_bo_toi_thieu="
                f"{self._tham_so.so_cong_bo_toi_thieu}")
        cao = du_mau.loc[du_mau["ty_le_oa"].idxmax()]
        thap = du_mau.loc[du_mau["ty_le_oa"].idxmin()]
        dau, cuoi = theo_nam.iloc[0], theo_nam.iloc[-1]
        dan_dau, con_lai = hai_nhom.loc[NHOM_DAN_DAU], hai_nhom.loc[NHOM_CON_LAI]
        ket_qua: dict[str, Any] = {
            "nam_bat_dau": int(theo_nam[COT_NAM].min()),
            "nam_ket_thuc": int(theo_nam[COT_NAM].max()),
            "so_cong_bo_khong_lap": int(df[COT_CONG_BO].nunique()),
            "so_quoc_gia": int(len(theo_quoc_gia)),
            "nhom_dan_dau": ", ".join(
                theo_quoc_gia.loc[theo_quoc_gia["nhom"] == NHOM_DAN_DAU, COT_QUOC_GIA]),
            "ty_trong_cong_bo_nhom_dan_dau": round(float(dan_dau["ty_trong_cong_bo"]), n),
            "ty_le_oa_nhom_dan_dau": round(float(dan_dau["ty_le_oa"]), n),
            "ty_le_oa_nhom_con_lai": round(float(con_lai["ty_le_oa"]), n),
            "chenh_lech_oa_diem_phan_tram": round(
                float(dan_dau["ty_le_oa"] - con_lai["ty_le_oa"]) * 100, n),
            "ty_so_trung_vi_cong_bo_dan_dau_tren_con_lai": round(
                float(dan_dau["trung_vi_so_cong_bo"] / con_lai["trung_vi_so_cong_bo"]), n),
            "quoc_gia_oa_cao_nhat": str(cao[COT_QUOC_GIA]),
            "ty_le_oa_cao_nhat": round(float(cao["ty_le_oa"]), n),
            "quoc_gia_oa_thap_nhat": str(thap[COT_QUOC_GIA]),
            "ty_le_oa_thap_nhat": round(float(thap["ty_le_oa"]), n),
            "chenh_lech_oa_nam_dau": round(float(dau["chenh_lech_diem_phan_tram"]), n),
            "chenh_lech_oa_nam_cuoi": round(float(cuoi["chenh_lech_diem_phan_tram"]), n),
        }
        LOG.info("Phan tich: %d quoc gia, nhom dan dau %s", ket_qua["so_quoc_gia"],
                 ket_qua["nhom_dan_dau"])
        return ket_qua

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta bo tra loi."""
        return f"PhanTichCauHoi({self._so_sanh!r})"


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem so_cong_bo, so_cong_bo_oa, ty_le_oa,
        trung_vi_trich_dan va du_mau.

    Ngoai le:
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
        DuLieuRongError: khi bang rong hoac mot cot trong `theo` toan gia tri thieu.
        LoiDuLieuError: khi `theo` rong.
        LoiCauHinhError: khi nhom phan_tich trong cau_hinh.yaml thieu hoac sai.
    """
    tham_so = ThamSoPhanTich.tu_cau_hinh(CauHinhDuAn(TEP_CAU_HINH_MAC_DINH))
    return TongHopCongBo(tham_so).tong_hop(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich bang cac con so cu the.

    Tham so:
        df: bang du lieu da lam sach.

    Tra ve:
        Tu dien khoa -> so hoac chuoi: nam, so cong bo, nhom dan dau, ty trong cong bo,
        ty le OA hai nhom, chenh lech theo diem phan tram va theo nam.

    Ngoai le:
        DuLieuRongError: khi bang rong hoac khong quoc gia nao du so cong bo toi thieu.
        ThieuCotError: khi bang thieu cot can co.
        LoiDuLieuError: khi so quoc gia khong lon hon so_nhom_dan_dau.
        LoiCauHinhError: khi nhom phan_tich trong cau_hinh.yaml thieu hoac sai.
    """
    return PhanTichCauHoi.tu_cau_hinh(CauHinhDuAn(TEP_CAU_HINH_MAC_DINH)).tra_loi(df)
