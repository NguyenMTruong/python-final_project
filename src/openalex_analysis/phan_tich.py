import numpy as np
import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import DuLieuRongError, ThieuCotError
from .nap import TEP_CAU_HINH_MAC_DINH

class BoPhanTichCongBo:
    def __init__(self, nguong_toi_thieu: int = 30, top_n: int = 10) -> None:
        self._nguong_toi_thieu = nguong_toi_thieu
        self._top_n = top_n

    def tong_hop_theo(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop so luong cong bo, ty le truy cap mo va trich dan theo nhom.
        Tham so:
            df: DataFrame da lam sach.
            theo: danh sach ten cot dung de nhom.
        Tra ve:
            DataFrame tong hop moi dong la mot nhom, sap giam dan theo so cong bo.
        Ngoai le:
            DuLieuRongError: khi df rong hoac cot work_id, is_oa toan gia tri thieu.
            ThieuCotError: khi thieu cot trong theo hoac cot tinh toan.
        """
        if df.empty:
            raise DuLieuRongError("Khong the tong hop tren bang du lieu rong.")
        if not theo:
            raise ThieuCotError("Danh sach cot nhom 'theo' khong duoc rong.")
        cot_can = set(theo) | {"work_id", "is_oa", "cited_by_count"}
        thieu = [c for c in cot_can if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Thieu cot de tong hop: {thieu}")
        for cot in ("work_id", "is_oa"):
            if df[cot].isna().all():
                raise DuLieuRongError(f"Cot {cot} toan gia tri thieu, khong the tong hop.")

        nhom = (
            df.groupby(theo, dropna=False)
            .agg(
                so_cong_bo=("work_id", "count"),
                so_truy_cap_mo=("is_oa", "sum"),
                trich_dan_trung_binh=("cited_by_count", "mean"),
                trich_dan_trung_vi=("cited_by_count", "median"),
            )
            .reset_index()
        )
        so_oa = nhom["so_truy_cap_mo"].to_numpy(dtype=float)
        so_bai = nhom["so_cong_bo"].to_numpy(dtype=float)
        nhom["ty_le_truy_cap_mo_pct"] = np.round(so_oa / so_bai * 100.0, 2)
        nhom["trich_dan_trung_binh"] = np.round(
            nhom["trich_dan_trung_binh"].to_numpy(dtype=float), 2)
        # them cot nhom vao khoa sap xep de thu tu on dinh khi hai nhom bang so cong bo
        nhom = nhom.sort_values(by=["so_cong_bo", *theo],
                                ascending=[False] + [True] * len(theo)).reset_index(drop=True)
        return nhom

    @staticmethod
    def ty_le_oa_pct(df: pd.DataFrame) -> float | None:
        """Tinh ty le truy cap mo (phan tram), bo qua o thieu.
        Tham so:
            df: bang co cot is_oa.
        Tra ve:
            Ty le lam tron 2 chu so, hoac None khi bang rong.
        """
        if df.empty:
            return None
        return round(float(df["is_oa"].astype(float).mean()) * 100.0, 2)

    def tra_loi(self, df: pd.DataFrame) -> dict[str, object]:
        """Tinh cac chi so chinh tra loi cau hoi phan tich.
        Tham so:
            df: DataFrame da lam sach.
        Tra ve:
            Tu dien cac con so va chuoi tra loi cau hoi phan tich.
        Ngoai le:
            DuLieuRongError: khi df rong.
            ThieuCotError: khi thieu cot bat buoc.
        """
        bang_qg = self.tong_hop_theo(df, ["country_code"])
        tong_dong = int(len(df))
        ty_le_oa_chung = self.ty_le_oa_pct(df)

        qg_dan_dau = str(bang_qg.iloc[0]["country_code"])
        so_cong_bo_dan_dau = int(bang_qg.iloc[0]["so_cong_bo"])

        top_n_tong = int(bang_qg.head(self._top_n)["so_cong_bo"].sum())
        ty_trong_top_n = float(np.round((top_n_tong / tong_dong) * 100.0, 2))

        bang_du_nguong = bang_qg[bang_qg["so_cong_bo"] >= self._nguong_toi_thieu]
        if bang_du_nguong.empty:
            bang_du_nguong = bang_qg
        dong_oa_cao = bang_du_nguong.loc[bang_du_nguong["ty_le_truy_cap_mo_pct"].idxmax()]
        dong_oa_thap = bang_du_nguong.loc[bang_du_nguong["ty_le_truy_cap_mo_pct"].idxmin()]

        la_dan_dau = df["country_code"].isin(bang_qg.head(self._top_n)["country_code"])
        oa_dan_dau = self.ty_le_oa_pct(df[la_dan_dau])
        oa_con_lai = self.ty_le_oa_pct(df[~la_dan_dau])
        chenh_lech = None if oa_con_lai is None else round(oa_dan_dau - oa_con_lai, 2)

        ket_qua: dict[str, object] = {
            "tong_so_dong_quoc_gia_cong_bo": tong_dong,
            "so_quoc_gia_duy_nhat": int(df["country_code"].nunique()),
            "ty_le_truy_cap_mo_chung_pct": ty_le_oa_chung,
            "quoc_gia_nhieu_cong_bo_nhat": qg_dan_dau,
            "so_cong_bo_quoc_gia_dan_dau": so_cong_bo_dan_dau,
            "ty_trong_top_n_quoc_gia_pct": ty_trong_top_n,
            "quoc_gia_ty_le_oa_cao_nhat": str(dong_oa_cao["country_code"]),
            "ty_le_oa_cao_nhat_pct": float(dong_oa_cao["ty_le_truy_cap_mo_pct"]),
            "quoc_gia_ty_le_oa_thap_nhat": str(dong_oa_thap["country_code"]),
            "ty_le_oa_thap_nhat_pct": float(dong_oa_thap["ty_le_truy_cap_mo_pct"]),
            "ty_le_oa_nhom_dan_dau_pct": oa_dan_dau,
            "ty_le_oa_cac_nuoc_con_lai_pct": oa_con_lai,
            "chenh_lech_oa_dan_dau_so_voi_con_lai_diem_pct": chenh_lech,
        }
        return ket_qua

def _tao_bo_phan_tich() -> BoPhanTichCongBo:
    """Khoi tao BoPhanTichCongBo tu cau hinh du an."""
    cfg = CauHinhDuAn(TEP_CAU_HINH_MAC_DINH).lay("phan_tich")
    return BoPhanTichCongBo(
        nguong_toi_thieu=int(cfg.get("nguong_cong_bo_toi_thieu", 30)),
        top_n=int(cfg.get("top_n_quoc_gia", 10)),
    )

def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.
    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.
    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.
    Ngoai le:
        ThieuCotError: khi mot ten cot trong theo khong co trong df.
        DuLieuRongError: khi df rong.
    """
    return _tao_bo_phan_tich().tong_hop_theo(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Tra loi cau hoi phan tich bang cac con so cu the.
    Tham so:
        df: bang du lieu da lam sach.
    Tra ve:
        Tu dien cac chi so chinh phuc vu tom_tat.json va bao cao.
    Ngoai le:
        ThieuCotError: khi df thieu cot bat buoc.
        DuLieuRongError: khi df rong.
    """
    return _tao_bo_phan_tich().tra_loi(df)
