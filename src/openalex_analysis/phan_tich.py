"""Tong hop bang da lam sach va tra loi cau hoi phan tich ve cong bo theo quoc gia."""

from __future__ import annotations

import logging

import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import DuLieuRongError, ThieuCotError
from .nap import TEP_CAU_HINH_MAC_DINH

LOG = logging.getLogger(__name__)


class BoPhanTich:
    """Tinh cac chi so so cong bo, ty le truy cap mo va muc chenh lech giua cac quoc gia.

    Bang dau vao co moi dong la mot cap (cong bo, quoc gia). Mot cong bo co tac gia
    o nhieu nuoc duoc tinh tron mot lan cho moi nuoc (dem day du). Khi tong hop theo
    mot nhom bat ky, cong bo chi duoc dem mot lan trong moi nhom.
    """

    def __init__(self, df: pd.DataFrame, so_quoc_gia_dan_dau: int,
                 cot_bat_buoc: list[str]) -> None:
        """Kiem tra bang va giu mot ban sao de phan tich.

        Tham so:
            df: bang da lam sach (khong bi sua).
            so_quoc_gia_dan_dau: so quoc gia co nhieu cong bo nhat duoc xep vao nhom dan dau.
            cot_bat_buoc: cac cot bang phai co.

        Ngoai le:
            DuLieuRongError: khi bang rong, cot bat buoc toan gia tri thieu,
                hoac so_quoc_gia_dan_dau nho hon 1.
            ThieuCotError: khi thieu cot bat buoc.
        """
        if so_quoc_gia_dan_dau < 1:
            raise DuLieuRongError("so_quoc_gia_dan_dau trong cau_hinh.yaml phai tu 1 tro len")
        self._cot_bat_buoc = list(cot_bat_buoc)
        self.kiem_tra(df)
        self._bang = df.copy()
        self._so_dan_dau = int(so_quoc_gia_dan_dau)

    @classmethod
    def tu_cau_hinh(cls, df: pd.DataFrame, cau_hinh: CauHinhDuAn) -> BoPhanTich:
        """Dung bo phan tich tu khoa phan_tich cua cau hinh.

        Tham so:
            df: bang da lam sach.
            cau_hinh: doi tuong cau hinh da doc.

        Tra ve:
            Bo phan tich.
        """
        cfg = cau_hinh.lay("phan_tich")
        return cls(df, cfg["so_quoc_gia_dan_dau"], cfg["cot_bat_buoc"])

    def kiem_tra(self, df: pd.DataFrame) -> None:
        """Kiem tra bang dau vao truoc khi phan tich.

        Tham so:
            df: bang da lam sach.

        Ngoai le:
            DuLieuRongError: khi bang rong hoac mot cot bat buoc toan gia tri thieu.
            ThieuCotError: khi thieu cot bat buoc.
        """
        if df.empty:
            raise DuLieuRongError("Bang dau vao cua phan tich khong co dong nao")
        thieu = [c for c in self._cot_bat_buoc if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Bang dau vao cua phan tich thieu cot: {', '.join(thieu)}")
        rong = [c for c in self._cot_bat_buoc if df[c].isna().all()]
        if rong:
            raise DuLieuRongError(f"Cot toan gia tri thieu: {', '.join(rong)}")

    def __len__(self) -> int:
        """So cong bo khac nhau trong bang (khong dem lap theo quoc gia)."""
        return int(self._bang["work_id"].nunique())

    @property
    def nhom_dan_dau(self) -> list[str]:
        """Ma cac quoc gia co nhieu cong bo nhat, hoa nhau thi xep theo ma cho co dinh."""
        dem = (self._bang.drop_duplicates(["country_code", "work_id"])
               .groupby("country_code").size()
               .rename("so_cong_bo").reset_index()
               .sort_values(["so_cong_bo", "country_code"], ascending=[False, True]))
        return dem["country_code"].head(self._so_dan_dau).tolist()

    def ten_quoc_gia(self) -> dict[str, str]:
        """Bang tra ma ISO2 -> ten quoc gia; ma khong co ten thi dung chinh ma.

        Tra ve:
            Tu dien ma -> ten, phu moi ma co trong bang.
        """
        ten = self._bang.groupby("country_code")["ten_quoc_gia"].first()  # first bo qua NaN
        return ten.fillna(pd.Series(ten.index, index=ten.index)).to_dict()

    def tong_hop(self, theo: list[str]) -> pd.DataFrame:
        """Tong hop so cong bo, ty le truy cap mo va trich dan theo cac cot duoc chi dinh.

        Moi cong bo chi tinh mot lan trong moi nhom, ke ca khi co nhieu dong cua nhom do.

        Tham so:
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            Bang moi dong la mot nhom, cac cot: theo, so_cong_bo, so_cong_bo_oa,
            ty_le_oa_pct, trich_dan_trung_binh, trich_dan_trung_vi; xep theo cac cot nhom.

        Ngoai le:
            ThieuCotError: khi theo rong hoac mot ten cot trong theo khong co trong bang.
        """
        if not theo:
            raise ThieuCotError("Danh sach cot nhom 'theo' khong duoc rong")
        thieu = [c for c in theo if c not in self._bang.columns]
        if thieu:
            raise ThieuCotError(f"Cot nhom khong co trong bang: {', '.join(thieu)}")

        moi_nhom_mot_lan = self._bang.drop_duplicates([*theo, "work_id"])
        ket_qua = (moi_nhom_mot_lan
                   .groupby(theo)
                   .agg(so_cong_bo=("work_id", "size"),
                        so_cong_bo_oa=("is_oa", "sum"),
                        trich_dan_trung_binh=("cited_by_count", "mean"),
                        trich_dan_trung_vi=("cited_by_count", "median"))
                   .reset_index())
        ket_qua["so_cong_bo_oa"] = ket_qua["so_cong_bo_oa"].astype(int)
        ket_qua.insert(len(theo) + 2, "ty_le_oa_pct",
                       (ket_qua["so_cong_bo_oa"] / ket_qua["so_cong_bo"] * 100).round(2))
        ket_qua["trich_dan_trung_binh"] = ket_qua["trich_dan_trung_binh"].round(2)
        LOG.info("Tong hop theo %s: %d dong vao, %d nhom", theo, len(self._bang), len(ket_qua))
        return ket_qua

    def ty_trong_theo_nam(self, ma_quoc_gia: list[str]) -> pd.DataFrame:
        """Phan tram cong bo moi nam co tac gia thuoc tung quoc gia duoc chon.

        Dung ty trong thay cho so tuyet doi de so sanh duoc giua cac nam co
        so cong bo thu thap khac nhau.

        Tham so:
            ma_quoc_gia: cac ma ISO2 can tinh.

        Tra ve:
            Bang index publication_year, moi quoc gia mot cot, gia tri la phan tram.
        """
        tong_nam = self._bang.drop_duplicates(["publication_year", "work_id"]) \
            .groupby("publication_year").size()
        chon = self._bang[self._bang["country_code"].isin(ma_quoc_gia)]
        dem = (chon.drop_duplicates(["publication_year", "country_code", "work_id"])
               .groupby(["publication_year", "country_code"]).size()
               .unstack(fill_value=0)
               .reindex(index=tong_nam.index, columns=ma_quoc_gia, fill_value=0))
        return dem.div(tong_nam, axis=0).mul(100).round(2)

    def cuong_do_theo_dan_so(self) -> pd.DataFrame:
        """So cong bo tren mot trieu dan cua tung quoc gia, kem GDP dau nguoi.

        Dan so va GDP lay trung binh cac nam; quoc gia thieu dan so hoac GDP bi bo qua.

        Tra ve:
            Bang moi dong mot quoc gia: country_code, so_cong_bo, dan_so,
            gdp_dau_nguoi, cong_bo_tren_trieu_dan.
        """
        chi_so = (self._bang.groupby("country_code")[["dan_so", "gdp_dau_nguoi"]].mean()
                  .dropna())
        so_cong_bo = self.tong_hop(["country_code"]).set_index("country_code")["so_cong_bo"]
        bang = chi_so.join(so_cong_bo, how="inner")
        bang = bang[bang["dan_so"] > 0]
        bang["cong_bo_tren_trieu_dan"] = (bang["so_cong_bo"] / bang["dan_so"] * 1e6).round(3)
        LOG.info("Cuong do theo dan so: %d quoc gia co du dan so va GDP", len(bang))
        return bang.reset_index()[["country_code", "so_cong_bo", "dan_so",
                                   "gdp_dau_nguoi", "cong_bo_tren_trieu_dan"]]

    def ty_le_oa_hai_nhom(self) -> tuple[float, float | None]:
        """Ty le truy cap mo cua cong bo co nhom dan dau va cua cong bo co cac nuoc con lai.

        Tra ve:
            Cap (ty le nhom dan dau, ty le nhom con lai) theo phan tram; nhom con lai
            la None khi moi quoc gia deu nam trong nhom dan dau.
        """
        thuoc_dan_dau = self._bang["country_code"].isin(self.nhom_dan_dau)
        ty_le = []
        for phan in (self._bang[thuoc_dan_dau], self._bang[~thuoc_dan_dau]):
            moi_cong_bo = phan.drop_duplicates("work_id")
            ty_le.append(round(float(moi_cong_bo["is_oa"].mean()) * 100, 2)
                         if len(moi_cong_bo) else None)
        return ty_le[0], ty_le[1]

    def tra_loi_cau_hoi(self) -> dict[str, object]:
        """Tra loi cau hoi phan tich bang cac con so chinh.

        Tra ve:
            Tu dien cac khoa: so_cong_bo, so_quoc_gia, quoc_gia_dan_dau, so_cong_bo_dan_dau,
            nhom_dan_dau, ty_le_cong_bo_co_nhom_dan_dau_pct, ty_le_oa_nhom_dan_dau_pct,
            ty_le_oa_con_lai_pct, chenh_lech_oa_diem_pct, ty_so_dan_dau_tren_trung_vi.
            Cac ty le cua nhom con lai la None khi khong con quoc gia nao ngoai nhom dan dau.
        """
        theo_nuoc = self.tong_hop(["country_code"])
        dan_dau = self.nhom_dan_dau
        so_dan_dau = int(theo_nuoc.set_index("country_code").loc[dan_dau[0], "so_cong_bo"])
        co_dan_dau = self._bang.loc[self._bang["country_code"].isin(dan_dau), "work_id"].nunique()
        oa_dan_dau, oa_con_lai = self.ty_le_oa_hai_nhom()

        ket_qua: dict[str, object] = {
            "so_cong_bo": len(self),
            "so_quoc_gia": len(theo_nuoc),
            "quoc_gia_dan_dau": dan_dau[0],
            "so_cong_bo_dan_dau": so_dan_dau,
            "nhom_dan_dau": ", ".join(dan_dau),
            "ty_le_cong_bo_co_nhom_dan_dau_pct": round(co_dan_dau / len(self) * 100, 2),
            "ty_le_oa_nhom_dan_dau_pct": oa_dan_dau,
            "ty_le_oa_con_lai_pct": oa_con_lai,
            "chenh_lech_oa_diem_pct": (None if oa_con_lai is None
                                       else round(oa_dan_dau - oa_con_lai, 2)),
            "ty_so_dan_dau_tren_trung_vi": round(
                so_dan_dau / float(theo_nuoc["so_cong_bo"].median()), 2),
        }
        LOG.info("Tra loi cau hoi: %s", ket_qua)
        return ket_qua


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
        DuLieuRongError: khi df rong hoac cot bat buoc toan gia tri thieu.
    """
    cau_hinh = CauHinhDuAn(TEP_CAU_HINH_MAC_DINH)            # 1. doc cau_hinh.yaml
    bo_phan_tich = BoPhanTich.tu_cau_hinh(df, cau_hinh)     # 2. tao bo phan tich
    return bo_phan_tich.tong_hop(theo)                      # 3. tong hop theo nhom


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich tu bang da lam sach.

    Tham so:
        df: bang du lieu da lam sach.

    Tra ve:
        Tu dien cac con so tra loi cau hoi (xem BoPhanTich.tra_loi_cau_hoi).

    Ngoai le:
        ThieuCotError: khi df thieu cot bat buoc.
        DuLieuRongError: khi df rong hoac cot bat buoc toan gia tri thieu.
    """
    cau_hinh = CauHinhDuAn(TEP_CAU_HINH_MAC_DINH)            # 1. doc cau_hinh.yaml
    bo_phan_tich = BoPhanTich.tu_cau_hinh(df, cau_hinh)     # 2. tao bo phan tich
    return bo_phan_tich.tra_loi_cau_hoi()                   # 3. tinh cac con so chinh
