from __future__ import annotations

import logging
from pathlib import Path

import numpy as np
import pandas as pd
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from .cau_hinh import CauHinhDuAn
from .lop_co_so import DuLieuRongError, LoiCauHinhError, ThieuCotError
from .nap import TEP_CAU_HINH_MAC_DINH
from .phan_tich import BoPhanTichCongBo

LOG = logging.getLogger(__name__)


class BoVeBieuDo:
    """Ve cac bieu do cong bo, truy cap mo va GDP ra tep PNG."""

    COT_BAT_BUOC = ("work_id", "publication_year", "country_code", "is_oa", "cited_by_count")
    TEN_TEP = ("h1_so_cong_bo_theo_quoc_gia.png", "h2_so_cong_bo_theo_nam.png",
               "h3_ty_le_oa_theo_quoc_gia.png", "h4_ty_le_oa_dan_dau_va_con_lai.png",
               "h5_cong_bo_va_oa_theo_nhom_gdp.png")
    DPI_TOI_THIEU = 150

    def __init__(self, bo_phan_tich: BoPhanTichCongBo, top_n: int,
                 so_quoc_gia_duong: int, dpi: int) -> None:
        """Khoi tao bo ve bieu do.

        Tham so:
            bo_phan_tich: bo phan tich dung de tong hop so lieu truoc khi ve.
            top_n: so quoc gia dan dau tren bieu do cot va trong nhom dan dau.
            so_quoc_gia_duong: so quoc gia dan dau ve tren bieu do duong theo nam.
            dpi: do phan giai tep PNG.

        Ngoai le:
            LoiCauHinhError: khi top_n hoac so_quoc_gia_duong nho hon 1, hoac dpi duoi 150.
        """
        if top_n < 1 or so_quoc_gia_duong < 1:
            raise LoiCauHinhError("top_n va so_quoc_gia_duong phai tu 1 tro len")
        if dpi < self.DPI_TOI_THIEU:
            raise LoiCauHinhError(f"dpi phai tu {self.DPI_TOI_THIEU} tro len, nhan duoc {dpi}")
        self._bo_phan_tich = bo_phan_tich
        self._top_n = top_n
        self._so_quoc_gia_duong = so_quoc_gia_duong
        self._dpi = dpi

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinhDuAn) -> BoVeBieuDo:
        """Dung bo ve bieu do tu nhom phan_tich va bieu_do cua cau hinh.
        Tham so:
            cau_hinh: doi tuong cau hinh da doc.
        Tra ve:
            Bo ve bieu do.
        Ngoai le:
            LoiCauHinhError: khi thieu nhom hoac khoa can dung.
        """
        cfg_phan_tich = cau_hinh.lay("phan_tich")
        cfg_bieu_do = cau_hinh.lay("bieu_do")
        try:
            top_n = int(cfg_phan_tich["top_n_quoc_gia"])
            bo_phan_tich = BoPhanTichCongBo(int(cfg_phan_tich["nguong_cong_bo_toi_thieu"]), top_n)
            return cls(bo_phan_tich, top_n,
                       int(cfg_bieu_do["so_quoc_gia_duong"]), int(cfg_bieu_do["dpi"]))
        except KeyError as loi:
            raise LoiCauHinhError(f"cau_hinh.yaml thieu khoa {loi} cho bieu do") from loi

    @property
    def dpi(self) -> int:
        """Do phan giai cua cac tep PNG xuat ra."""
        return self._dpi

    @staticmethod
    def nhan_quoc_gia(df: pd.DataFrame) -> dict[str, str]:
        """Lap bang ma quoc gia -> ten quoc gia (theo World Bank) de ghi nhan tren bieu do.
        Tham so:
            df: bang da lam sach; cot ten_quoc_gia co the thieu hoac khong co.
        Tra ve:
            Tu dien ma ISO2 -> ten. Ma khong co ten thi khong co trong tu dien.
        """
        if "ten_quoc_gia" not in df.columns:
            return {}
        cap = df.dropna(subset=["country_code", "ten_quoc_gia"])
        cap = cap.drop_duplicates("country_code")
        return dict(zip(cap["country_code"], cap["ten_quoc_gia"]))

    def kiem_tra(self, df: pd.DataFrame) -> None:
        """Kiem tra bang dau vao truoc khi ve.
        Tham so:
            df: bang da lam sach.
        Ngoai le:
            DuLieuRongError: khi bang rong hoac mot cot bat buoc toan gia tri thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        if df.empty:
            raise DuLieuRongError("Bang dau vao cua ve_bieu_do khong co dong nao")
        thieu = [c for c in self.COT_BAT_BUOC if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Bang dau vao cua ve_bieu_do thieu cot: {', '.join(thieu)}")
        rong = [c for c in self.COT_BAT_BUOC if df[c].isna().all()]
        if rong:
            raise DuLieuRongError(f"Cot toan gia tri thieu: {', '.join(rong)}")

    def xep_hang_quoc_gia(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tong hop theo quoc gia, sap giam dan theo so cong bo.
        Tham so:
            df: bang da lam sach.
        Tra ve:
            Bang moi dong mot quoc gia, cot nhu BoPhanTichCongBo.tong_hop_theo.
        Ngoai le:
            DuLieuRongError: khi bang rong hoac cot bat buoc toan gia tri thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        self.kiem_tra(df)
        return self._bo_phan_tich.tong_hop_theo(df, ["country_code"])

    def so_cong_bo_theo_nam(self, df: pd.DataFrame) -> pd.DataFrame:
        """Dem so cong bo moi nam cua cac quoc gia dan dau (so_quoc_gia_duong nuoc).
        Tham so:
            df: bang da lam sach.
        Tra ve:
            Bang chi so la nam, moi cot mot ma quoc gia theo thu tu xep hang;
            nam quoc gia khong co cong bo nao ghi 0.
        Ngoai le:
            DuLieuRongError: khi bang rong hoac cot bat buoc toan gia tri thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        dan_dau = self.xep_hang_quoc_gia(df).head(self._so_quoc_gia_duong)["country_code"]
        co_nam = df.dropna(subset=["publication_year"])
        cac_nam = sorted(co_nam["publication_year"].astype(int).unique())
        bang = self._bo_phan_tich.tong_hop_theo(
            co_nam[co_nam["country_code"].isin(dan_dau)], ["publication_year", "country_code"])
        bang["publication_year"] = bang["publication_year"].astype(int)
        return (bang.pivot(index="publication_year", columns="country_code", values="so_cong_bo")
                .reindex(index=cac_nam, columns=dan_dau.tolist(), fill_value=0)
                .fillna(0).astype(int))

    def ty_le_oa_theo_nhom(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tinh ty le truy cap mo moi nam cua nhom top_n quoc gia va nhom con lai.
        Tham so:
            df: bang da lam sach.
        Tra ve:
            Bang chi so la nam, mot hoac hai cot (nhom dan dau, nhom con lai), don vi %;
            nam nhom khong co cong bo nao ghi NaN.
        Ngoai le:
            DuLieuRongError: khi bang rong hoac cot bat buoc toan gia tri thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        dan_dau = self.xep_hang_quoc_gia(df).head(self._top_n)["country_code"]
        ten_dan_dau, ten_con_lai = self._ten_nhom()
        co_nam = df.dropna(subset=["publication_year"])
        nhom = np.where(co_nam["country_code"].isin(dan_dau), ten_dan_dau, ten_con_lai)
        bang = self._bo_phan_tich.tong_hop_theo(co_nam.assign(nhom=nhom),
                                                ["publication_year", "nhom"])
        bang["publication_year"] = bang["publication_year"].astype(int)
        bang = bang.pivot(index="publication_year", columns="nhom",
                          values="ty_le_truy_cap_mo_pct").sort_index()
        return bang[[c for c in (ten_dan_dau, ten_con_lai) if c in bang.columns]]

    def ve(self, df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
        """Ve cac bieu do va luu vao thu_muc_ra; tao thu muc neu chua co.
        Tham so:
            df: bang da lam sach (khong bi sua).
            thu_muc_ra: thu muc chua cac tep PNG.
        Tra ve:
            Danh sach duong dan tep PNG, theo thu tu h1 den h5.
        Ngoai le:
            DuLieuRongError: khi bang rong hoac cot bat buoc toan gia tri thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        bang_qg = self.xep_hang_quoc_gia(df)
        top = bang_qg.head(self._top_n)
        nhan = self.nhan_quoc_gia(df)
        ty_le_chung = float(self._bo_phan_tich.tra_loi(df)["ty_le_truy_cap_mo_chung_pct"])

        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        h1, h2, h3, h4, h5 = (thu_muc / ten for ten in self.TEN_TEP)
        cac_tep = [
            self._ve_so_cong_bo_theo_quoc_gia(top, nhan, h1),
            self._ve_so_cong_bo_theo_nam(self.so_cong_bo_theo_nam(df), nhan, h2),
            self._ve_ty_le_oa_theo_quoc_gia(top, nhan, ty_le_chung, h3),
            self._ve_ty_le_oa_theo_nhom(self.ty_le_oa_theo_nhom(df), ty_le_chung, h4),
        ]
        if "gdp_dau_nguoi" in df.columns:
            cac_tep.append(self._ve_nhom_gdp(df, h5))
        LOG.info("Ve bieu do: %d dong vao, %d tep PNG trong %s", len(df), len(cac_tep), thu_muc)
        return cac_tep

    def _ten_nhom(self) -> tuple[str, str]:
        """Ten hien thi cua nhom dan dau va nhom con lai."""
        return f"Top {self._top_n} quốc gia", "Các quốc gia còn lại"

    def _luu(self, hinh: Figure, tep: Path) -> Path:
        """Ghi hinh ra tep PNG voi do phan giai da cau hinh."""
        hinh.savefig(tep, dpi=self.dpi)
        LOG.info("Da luu %s", tep)
        return tep

    def _ve_nhom_gdp(self, df: pd.DataFrame, tep: Path) -> Path:
        """Ve so cong bo va ty le truy cap mo theo nhom GDP."""
        _, bang_nhom = self._bo_phan_tich.tong_hop_theo_nhom_gdp(df)
        thu_tu = ["Cuc thap", "Thap", "Trung binh", "Cao"]
        bang_nhom = (
            bang_nhom.set_index("nhom_gdp")
            .reindex([ten for ten in thu_tu if ten in bang_nhom["nhom_gdp"].values])
            .reset_index()
        )

        hinh = Figure(figsize=(10, 6), layout="constrained")
        truc = hinh.add_subplot()
        vi_tri = np.arange(len(bang_nhom))
        rong = 0.38
        truc.bar(
            vi_tri - rong / 2,
            bang_nhom["so_cong_bo"],
            width=rong,
            color="#3b6ea8",
            label="Số công bố",
        )
        truc2 = truc.twinx()
        truc2.plot(
            vi_tri,
            bang_nhom["ty_le_truy_cap_mo_pct"],
            color="#c0392b",
            marker="o",
            linewidth=2,
            label="Tỷ lệ truy cập mở",
        )
        truc.set_xticks(vi_tri, bang_nhom["nhom_gdp"])
        truc.set_xlabel("Nhóm GDP bình quân đầu người")
        truc.set_ylabel("Số công bố")
        truc2.set_ylabel("Tỷ lệ truy cập mở (%)")
        truc2.set_ylim(0, 100)
        truc.set_title("Số công bố và tỷ lệ truy cập mở theo nhóm GDP")

        for vi_tri_so, gia_tri in zip(
            vi_tri - rong / 2,
            bang_nhom["so_cong_bo"],
        ):
            truc.text(vi_tri_so, gia_tri, f"{int(gia_tri)}",
                      ha="center", va="bottom", fontsize=9)
        for vi_tri_oa, gia_tri in zip(
            vi_tri,
            bang_nhom["ty_le_truy_cap_mo_pct"],
        ):
            truc2.text(vi_tri_oa, gia_tri + 2, f"{gia_tri:.1f}%",
                       ha="center", va="bottom", color="#c0392b", fontsize=9)

        truc.legend(
            [
                Patch(facecolor="#3b6ea8", label="Số công bố"),
                Line2D([0], [0], color="#c0392b", marker="o",
                       linewidth=2, label="Tỷ lệ truy cập mở"),
            ],
            ["Số công bố", "Tỷ lệ truy cập mở"],
            loc="upper left",
        )
        return self._luu(hinh, tep)

    def _ve_so_cong_bo_theo_quoc_gia(self, top: pd.DataFrame, nhan: dict[str, str],
                                     tep: Path) -> Path:
        """Bieu do cot ngang: so cong bo cua top_n quoc gia."""
        hinh = Figure(figsize=(9, 6), layout="constrained")
        truc = hinh.add_subplot()
        vi_tri = np.arange(len(top))
        cot = truc.barh(vi_tri, top["so_cong_bo"], color="#3b6ea8",
                        label="Số công bố có ít nhất một tác giả thuộc quốc gia")
        truc.bar_label(cot, padding=3)
        truc.set_yticks(vi_tri, [nhan.get(ma, ma) for ma in top["country_code"]])
        truc.invert_yaxis()
        truc.set_xlim(0, float(top["so_cong_bo"].max()) * 1.12)   # chua cho cho nhan so
        truc.set_xlabel("Số công bố (bài)")
        truc.set_ylabel("Quốc gia")
        truc.set_title(f"{len(top)} quốc gia có nhiều công bố nhất")
        truc.legend(loc="lower right")
        return self._luu(hinh, tep)

    def _ve_so_cong_bo_theo_nam(self, bang: pd.DataFrame, nhan: dict[str, str],
                                tep: Path) -> Path:
        """Bieu do duong: so cong bo moi nam cua cac quoc gia dan dau."""
        hinh = Figure(figsize=(9, 6), layout="constrained")
        truc = hinh.add_subplot()
        for ma in bang.columns:
            truc.plot(bang.index, bang[ma], marker="o", label=nhan.get(ma, ma))
        truc.set_xticks(bang.index)
        truc.set_ylim(bottom=0)
        truc.set_xlabel("Năm xuất bản")
        truc.set_ylabel("Số công bố (bài)")
        truc.set_title(f"Số công bố theo năm của {len(bang.columns)} quốc gia dẫn đầu")
        truc.legend(title="Quốc gia")
        return self._luu(hinh, tep)

    def _ve_ty_le_oa_theo_quoc_gia(self, top: pd.DataFrame, nhan: dict[str, str],
                                   ty_le_chung: float, tep: Path) -> Path:
        """Bieu do cot ngang: ty le truy cap mo cua top_n quoc gia, kem duong muc chung."""
        hinh = Figure(figsize=(9, 6), layout="constrained")
        truc = hinh.add_subplot()
        vi_tri = np.arange(len(top))
        cot = truc.barh(vi_tri, top["ty_le_truy_cap_mo_pct"], color="#4f9a6b",
                        label="Tỷ lệ truy cập mở của quốc gia")
        truc.bar_label(cot, fmt="%.1f", padding=3)
        truc.axvline(ty_le_chung, color="#c0392b", linestyle="--",
                     label=f"Toàn bộ mẫu: {ty_le_chung:.1f}%")
        truc.set_yticks(vi_tri, [nhan.get(ma, ma) for ma in top["country_code"]])
        truc.invert_yaxis()
        truc.set_xlim(0, 110)
        truc.set_xticks(range(0, 101, 20))
        truc.set_xlabel("Tỷ lệ công bố truy cập mở (%)")
        truc.set_ylabel("Quốc gia")
        truc.set_title(f"Tỷ lệ truy cập mở của {len(top)} quốc gia có nhiều công bố nhất")
        # cot nao cung dai gan 100%, dat chu giai duoi truc de khong che cot
        truc.legend(loc="upper center", bbox_to_anchor=(0.5, -0.1), ncols=2)
        return self._luu(hinh, tep)

    def _ve_ty_le_oa_theo_nhom(self, bang: pd.DataFrame, ty_le_chung: float,
                               tep: Path) -> Path:
        """Bieu do duong: ty le truy cap mo theo nam cua nhom dan dau va nhom con lai."""
        hinh = Figure(figsize=(9, 6), layout="constrained")
        truc = hinh.add_subplot()
        for nhom in bang.columns:
            truc.plot(bang.index, bang[nhom], marker="o", label=nhom)
        truc.axhline(ty_le_chung, color="#7f7f7f", linestyle="--",
                     label=f"Toàn bộ mẫu: {ty_le_chung:.1f}%")
        truc.set_xticks(bang.index)
        truc.set_ylim(0, 100)
        truc.set_xlabel("Năm xuất bản")
        truc.set_ylabel("Tỷ lệ công bố truy cập mở (%)")
        truc.set_title("Tỷ lệ truy cập mở theo năm: nhóm dẫn đầu và các quốc gia còn lại")
        truc.legend(loc="lower left")
        return self._luu(hinh, tep)


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do tra loi cau hoi phan tich va luu ra tep PNG.
    Tham so:
        df: bang du lieu da lam sach, khong bi sua.
        thu_muc_ra: thu muc chua cac tep PNG; chi ghi vao thu muc nay.
    Tra ve:
        Danh sach duong dan cac tep PNG da ghi.
    Ngoai le:
        DuLieuRongError: khi df rong hoac cot bat buoc toan gia tri thieu.
        ThieuCotError: khi df thieu cot bat buoc.
    """
    cau_hinh = CauHinhDuAn(TEP_CAU_HINH_MAC_DINH)   # 1. doc cau_hinh.yaml
    bo_ve = BoVeBieuDo.tu_cau_hinh(cau_hinh)        # 2. tao bo ve tu cau hinh
    return bo_ve.ve(df, thu_muc_ra)                 # 3. ve va luu cac tep PNG
