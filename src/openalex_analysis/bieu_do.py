"""Ve cac bieu do tra loi cau hoi phan tich va luu thanh tep png."""

from __future__ import annotations

import logging
from pathlib import Path

import pandas as pd
from matplotlib.figure import Figure
from matplotlib.patches import Patch

from .cau_hinh import CauHinhDuAn
from .nap import TEP_CAU_HINH_MAC_DINH
from .phan_tich import BoPhanTich

LOG = logging.getLogger(__name__)


class BoVeBieuDo:
    """Ve bon bieu do tu ket qua cua mot BoPhanTich va ghi vao mot thu muc.

    Dung Figure cua matplotlib truc tiep (khong qua pyplot) nen khong can man hinh
    va khong de lai hinh nao trong bo nho sau khi luu.
    """

    def __init__(self, bo_phan_tich: BoPhanTich, dpi: int, kich_thuoc: tuple[float, float],
                 so_duong_toi_da: int) -> None:
        """Khoi tao bo ve.

        Tham so:
            bo_phan_tich: bo phan tich cung cap so lieu cho moi bieu do.
            dpi: do phan giai tep png, tu 150 tro len.
            kich_thuoc: (rong, cao) cua hinh, don vi inch.
            so_duong_toi_da: so quoc gia toi da tren bieu do duong, de hinh doc duoc.
        """
        self._phan_tich = bo_phan_tich
        self._dpi = int(dpi)
        self._kich_thuoc = (float(kich_thuoc[0]), float(kich_thuoc[1]))
        self._so_duong = int(so_duong_toi_da)
        self._ten = bo_phan_tich.ten_quoc_gia()

    @classmethod
    def tu_cau_hinh(cls, bo_phan_tich: BoPhanTich, cau_hinh: CauHinhDuAn) -> BoVeBieuDo:
        """Dung bo ve tu khoa bieu_do cua cau hinh.

        Tham so:
            bo_phan_tich: bo phan tich da dung tu bang sach.
            cau_hinh: doi tuong cau hinh da doc.

        Tra ve:
            Bo ve bieu do.
        """
        cfg = cau_hinh.lay("bieu_do")
        return cls(bo_phan_tich, cfg["dpi"], tuple(cfg["kich_thuoc"]), cfg["so_duong_toi_da"])

    def __repr__(self) -> str:
        """Chuoi mo ta bo ve, dung khi ghi nhat ky."""
        return (f"BoVeBieuDo(dpi={self._dpi}, kich_thuoc={self._kich_thuoc}, "
                f"so_duong_toi_da={self._so_duong})")

    def _hinh_moi(self) -> Figure:
        """Tao mot Figure trong voi kich thuoc da cau hinh."""
        return Figure(figsize=self._kich_thuoc, layout="constrained")

    def _luu(self, hinh: Figure, tep: Path) -> Path:
        """Luu hinh ra tep png voi do phan giai da cau hinh.

        Tham so:
            hinh: hinh can luu.
            tep: duong dan tep dich.

        Tra ve:
            Duong dan tep da luu.
        """
        hinh.savefig(tep, dpi=self._dpi)
        LOG.info("Da luu bieu do %s", tep)
        return tep

    def ve_so_cong_bo_dan_dau(self, tep: Path) -> Path:
        """Cot ngang: so cong bo cua cac quoc gia trong nhom dan dau.

        Tham so:
            tep: duong dan tep png dich.

        Tra ve:
            Duong dan tep da luu.
        """
        theo_nuoc = self._phan_tich.tong_hop(["country_code"]).set_index("country_code")
        dan_dau = self._phan_tich.nhom_dan_dau
        so_cong_bo = theo_nuoc.loc[dan_dau, "so_cong_bo"][::-1]   # nuoc nhieu nhat o tren cung

        hinh = self._hinh_moi()
        truc = hinh.subplots()
        truc.barh([self._ten[ma] for ma in so_cong_bo.index], so_cong_bo.to_numpy(),
                  color="#3b6ea5", label="So cong bo (dem day du)")
        for vi_tri, gia_tri in enumerate(so_cong_bo.to_numpy()):
            truc.annotate(f"{gia_tri:,}", (gia_tri, vi_tri), xytext=(3, 0),
                          textcoords="offset points", va="center", fontsize=8)
        truc.set_xlim(left=0)
        truc.set_xlabel("So cong bo (bai)")
        truc.set_ylabel("Quoc gia")
        truc.set_title(f"{len(dan_dau)} quoc gia co nhieu cong bo nhat")
        truc.legend(loc="lower right")
        return self._luu(hinh, tep)

    def ve_ty_trong_theo_nam(self, tep: Path) -> Path:
        """Duong: phan tram cong bo moi nam co tac gia thuoc tung quoc gia dan dau.

        Tham so:
            tep: duong dan tep png dich.

        Tra ve:
            Duong dan tep da luu.
        """
        chon = self._phan_tich.nhom_dan_dau[:self._so_duong]
        ty_trong = self._phan_tich.ty_trong_theo_nam(chon)

        hinh = self._hinh_moi()
        truc = hinh.subplots()
        for ma in chon:
            truc.plot(ty_trong.index, ty_trong[ma], marker="o", label=self._ten[ma])
        truc.set_ylim(bottom=0)
        truc.set_xticks(ty_trong.index)
        truc.set_xlabel("Nam cong bo")
        truc.set_ylabel("Ty trong cong bo trong nam (%)")
        truc.set_title("Ty trong cong bo theo nam cua cac quoc gia dan dau")
        truc.legend(title="Quoc gia")
        truc.grid(alpha=0.3)
        return self._luu(hinh, tep)

    def ve_ty_le_oa(self, tep: Path) -> Path:
        """Cot ngang: ty le truy cap mo cua tung nuoc dan dau, nhom dan dau va nhom con lai.

        Tham so:
            tep: duong dan tep png dich.

        Tra ve:
            Duong dan tep da luu.
        """
        theo_nuoc = self._phan_tich.tong_hop(["country_code"]).set_index("country_code")
        dan_dau = self._phan_tich.nhom_dan_dau
        oa_dan_dau, oa_con_lai = self._phan_tich.ty_le_oa_hai_nhom()

        nhan = [self._ten[ma] for ma in dan_dau] + ["Ca nhom dan dau"]
        gia_tri = [*theo_nuoc.loc[dan_dau, "ty_le_oa_pct"].tolist(), oa_dan_dau]
        mau = ["#3b6ea5"] * len(dan_dau) + ["#1f3b5c"]
        if oa_con_lai is not None:
            nhan.append("Cac nuoc con lai")
            gia_tri.append(oa_con_lai)
            mau.append("#d1793a")

        hinh = self._hinh_moi()
        truc = hinh.subplots()
        truc.barh(nhan[::-1], gia_tri[::-1], color=mau[::-1])
        for vi_tri, ty_le in enumerate(gia_tri[::-1]):
            truc.annotate(f"{ty_le:.1f}%", (ty_le, vi_tri), xytext=(3, 0),
                          textcoords="offset points", va="center", fontsize=8)
        truc.set_xlim(0, 100)
        truc.set_xlabel("Ty le cong bo truy cap mo (%)")
        truc.set_ylabel("Quoc gia / nhom")
        truc.set_title("Ty le truy cap mo: nhom dan dau so voi cac nuoc con lai")
        chu_giai = [Patch(color="#3b6ea5", label="Tung nuoc dan dau"),
                    Patch(color="#1f3b5c", label="Ca nhom dan dau")]
        if oa_con_lai is not None:
            chu_giai.append(Patch(color="#d1793a", label="Cac nuoc con lai"))
        truc.legend(handles=chu_giai, loc="upper left", bbox_to_anchor=(1.01, 1))
        return self._luu(hinh, tep)

    def ve_cong_bo_theo_gdp(self, tep: Path) -> Path:
        """Phan tan: GDP dau nguoi so voi so cong bo tren mot trieu dan, truc log.

        Tham so:
            tep: duong dan tep png dich.

        Tra ve:
            Duong dan tep da luu.
        """
        bang = self._phan_tich.cuong_do_theo_dan_so()
        bang = bang[bang["gdp_dau_nguoi"] > 0]
        la_dan_dau = bang["country_code"].isin(self._phan_tich.nhom_dan_dau)

        hinh = self._hinh_moi()
        truc = hinh.subplots()
        truc.scatter(bang.loc[~la_dan_dau, "gdp_dau_nguoi"],
                     bang.loc[~la_dan_dau, "cong_bo_tren_trieu_dan"],
                     s=18, alpha=0.6, color="#9aa5b1", label="Cac nuoc con lai")
        truc.scatter(bang.loc[la_dan_dau, "gdp_dau_nguoi"],
                     bang.loc[la_dan_dau, "cong_bo_tren_trieu_dan"],
                     s=36, color="#d1793a", label="Nhom dan dau")
        for _, dong in bang[la_dan_dau].iterrows():
            truc.annotate(dong["country_code"],
                          (dong["gdp_dau_nguoi"], dong["cong_bo_tren_trieu_dan"]),
                          xytext=(4, 2), textcoords="offset points", fontsize=8)
        truc.set_xscale("log")
        truc.set_yscale("log")
        truc.set_xlabel("GDP dau nguoi, trung binh cac nam (USD, thang log)")
        truc.set_ylabel("So cong bo tren 1 trieu dan (bai, thang log)")
        truc.set_title("Muc do cong bo theo dan so so voi GDP dau nguoi")
        truc.legend()
        truc.grid(alpha=0.3, which="both")
        return self._luu(hinh, tep)

    def ve_tat_ca(self, thu_muc_ra: str | Path) -> list[Path]:
        """Ve moi bieu do vao thu muc dich, tao thu muc neu chua co.

        Tham so:
            thu_muc_ra: thu muc ghi tep png.

        Tra ve:
            Danh sach duong dan cac tep da ghi, theo thu tu h1 -> h4.
        """
        thu_muc = Path(thu_muc_ra)
        thu_muc.mkdir(parents=True, exist_ok=True)
        LOG.info("Ve bieu do bang %r vao %s", self, thu_muc)
        return [
            self.ve_so_cong_bo_dan_dau(thu_muc / "h1_so_cong_bo_dan_dau.png"),
            self.ve_ty_trong_theo_nam(thu_muc / "h2_ty_trong_theo_nam.png"),
            self.ve_ty_le_oa(thu_muc / "h3_ty_le_truy_cap_mo.png"),
            self.ve_cong_bo_theo_gdp(thu_muc / "h4_cong_bo_theo_gdp.png"),
        ]


def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    """Ve cac bieu do tra loi cau hoi va luu thanh png.

    Tham so:
        df: bang du lieu da lam sach.
        thu_muc_ra: thu muc ghi tep png, chi ghi vao day.

    Tra ve:
        Danh sach duong dan cac tep png da ghi.

    Ngoai le:
        ThieuCotError: khi df thieu cot bat buoc.
        DuLieuRongError: khi df rong hoac cot bat buoc toan gia tri thieu.
    """
    cau_hinh = CauHinhDuAn(TEP_CAU_HINH_MAC_DINH)              # 1. doc cau_hinh.yaml
    bo_phan_tich = BoPhanTich.tu_cau_hinh(df, cau_hinh)       # 2. tao bo phan tich
    bo_ve = BoVeBieuDo.tu_cau_hinh(bo_phan_tich, cau_hinh)    # 3. bo ve chua bo phan tich
    return bo_ve.ve_tat_ca(thu_muc_ra)                        # 4. ve va luu
