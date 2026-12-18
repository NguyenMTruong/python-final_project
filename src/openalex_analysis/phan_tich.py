"""Lop va ham tong hop, phan tich so lieu cong bo khoa hoc."""

import numpy as np
import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import DuLieuRongError, ThieuCotError


class BoPhanTichCongBo:
    """Tong hop va tinh cac chi so tra loi cau hoi phan tich."""

    def __init__(self, nguong_toi_thieu: int = 30, top_n: int = 10) -> None:
        """Khoi tao bo phan tich voi nguong loc va so quoc gia dan dau.

        Tham so:
            nguong_toi_thieu: so cong bo toi thieu de xep hang ty le OA.
            top_n: so luong quoc gia trong nhom dan dau.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        self._nguong_toi_thieu = nguong_toi_thieu
        self._top_n = top_n

    def tong_hop_theo(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tong hop so luong cong bo, ty le truy cap mo va trich dan theo nhom.

        Tham so:
            df: DataFrame da lam sach.
            theo: danh sach ten cot dung de nhom.

        Tra ve:
            DataFrame tong hop moi dong la mot nhom.

        Ngoai le:
            DuLieuRongError: khi df rong.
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
        nhom["ty_le_truy_cap_mo_pct"] = np.round(
            (nhom["so_truy_cap_mo"].to_numpy(dtype=float) / nhom["so_cong_bo"].to_numpy(dtype=float)) * 100.0,
            2,
        )
        nhom["trich_dan_trung_binh"] = np.round(nhom["trich_dan_trung_binh"].to_numpy(dtype=float), 2)
        nhom = nhom.sort_values(by="so_cong_bo", ascending=False).reset_index(drop=True)
        return nhom

    def tra_loi(self, df: pd.DataFrame) -> dict[str, object]:
        """Tinh cac chi so chinh tra loi cau hoi phan tich cho tom_tat.json.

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
        ty_le_oa_chung = float(np.round(np.mean(df["is_oa"].to_numpy(dtype=float)) * 100.0, 2))

        qg_dan_dau = str(bang_qg.iloc[0]["country_code"])
        so_cong_bo_dan_dau = int(bang_qg.iloc[0]["so_cong_bo"])

        top_n_tong = int(bang_qg.head(self._top_n)["so_cong_bo"].sum())
        ty_trong_top_n = float(np.round((top_n_tong / tong_dong) * 100.0, 2))

        bang_du_nguong = bang_qg[bang_qg["so_cong_bo"] >= self._nguong_toi_thieu]
        if bang_du_nguong.empty:
            bang_du_nguong = bang_qg
        idx_oa_max = int(bang_du_nguong["ty_le_truy_cap_mo_pct"].idxmax())
        idx_oa_min = int(bang_du_nguong["ty_le_truy_cap_mo_pct"].idxmin())

        ket_qua: dict[str, object] = {
            "tong_so_dong_quoc_gia_cong_bo": tong_dong,
            "so_quoc_gia_duy_nhat": int(df["country_code"].nunique()),
            "ty_le_truy_cap_mo_chung_pct": ty_le_oa_chung,
            "quoc_gia_nhieu_cong_bo_nhat": qg_dan_dau,
            "so_cong_bo_quoc_gia_dan_dau": so_cong_bo_dan_dau,
            "ty_trong_top_n_quoc_gia_pct": ty_trong_top_n,
            "quoc_gia_ty_le_oa_cao_nhat": str(bang_du_nguong.loc[idx_oa_max, "country_code"]),
            "ty_le_oa_cao_nhat_pct": float(bang_du_nguong.loc[idx_oa_max, "ty_le_truy_cap_mo_pct"]),
            "quoc_gia_ty_le_oa_thap_nhat": str(bang_du_nguong.loc[idx_oa_min, "country_code"]),
            "ty_le_oa_thap_nhat_pct": float(bang_du_nguong.loc[idx_oa_min, "ty_le_truy_cap_mo_pct"]),
        }
        if "gdp_dau_nguoi" in df.columns:
            ket_qua["phan_tich_gdp"] = self.phan_tich_gdp(df)
        return ket_qua

    def tong_hop_theo_nhom_gdp(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Chia cac quoc gia thanh 4 nhom theo GDP va tong hop cong bo/OA."""
        if df.empty:
            raise DuLieuRongError("Khong the phan nhom GDP tren bang du lieu rong.")
        thieu = [c for c in ("country_code", "publication_year", "gdp_dau_nguoi",
                             "work_id", "is_oa") if c not in df.columns]
        if thieu:
            raise ThieuCotError(f"Thieu cot de phan tich GDP: {thieu}")

        cap_quoc_gia_nam = (
            df.dropna(subset=["country_code", "gdp_dau_nguoi"])
            .drop_duplicates(["country_code", "publication_year"])
        )
        if cap_quoc_gia_nam.empty:
            raise DuLieuRongError("Khong co du lieu GDP dau nguoi de phan nhom quoc gia.")

        bang_gdp = (
            cap_quoc_gia_nam.groupby("country_code", as_index=False)["gdp_dau_nguoi"]
            .mean()
            .rename(columns={"gdp_dau_nguoi": "gdp_trung_binh"})
        )
        ten_nhom = ["Cuc thap", "Thap", "Trung binh", "Cao"]
        thu_tu_gdp = bang_gdp["gdp_trung_binh"].rank(method="average")
        try:
            bang_gdp["nhom_gdp"] = pd.qcut(
                thu_tu_gdp,
                q=4,
                labels=ten_nhom,
                duplicates="drop",
            )
        except ValueError:
            bang_gdp["nhom_gdp"] = pd.Categorical(
                ["Thap"] * len(bang_gdp),
                categories=ten_nhom,
                ordered=True,
            )

        df_nhom = df.merge(
            bang_gdp[["country_code", "nhom_gdp", "gdp_trung_binh"]],
            on="country_code",
            how="inner",
        )
        if df_nhom.empty:
            raise DuLieuRongError("Khong co dong cong bo nao co du lieu GDP.")

        bang_nhom = (
            df_nhom.groupby("nhom_gdp", observed=False)
            .agg(
                so_quoc_gia=("country_code", "nunique"),
                so_cong_bo=("work_id", "count"),
                so_truy_cap_mo=("is_oa", "sum"),
                gdp_trung_binh=("gdp_trung_binh", "mean"),
            )
            .reset_index()
        )
        mau_so_cong_bo = bang_nhom["so_cong_bo"].to_numpy(dtype=float)
        mau_truy_cap_mo = bang_nhom["so_truy_cap_mo"].to_numpy(dtype=float)
        bang_nhom["ty_le_truy_cap_mo_pct"] = np.round(
            np.divide(
                mau_truy_cap_mo,
                mau_so_cong_bo,
                out=np.zeros_like(mau_so_cong_bo),
                where=mau_so_cong_bo > 0,
            ) * 100.0,
            2,
        )
        bang_nhom["gdp_trung_binh"] = np.round(
            bang_nhom["gdp_trung_binh"].to_numpy(dtype=float), 2
        )
        return bang_gdp, bang_nhom

    def phan_tich_gdp(self, df: pd.DataFrame) -> dict[str, object]:
        """Tong hop va do tuong quan giua GDP, so cong bo va ty le truy cap mo."""
        bang_gdp, bang_nhom = self.tong_hop_theo_nhom_gdp(df)

        bang_quoc_gia = (
            df.groupby("country_code", as_index=False)
            .agg(
                so_cong_bo=("work_id", "count"),
                ty_le_truy_cap_mo_pct=("is_oa", "mean"),
            )
        )
        bang_quoc_gia["ty_le_truy_cap_mo_pct"] = np.round(
            bang_quoc_gia["ty_le_truy_cap_mo_pct"].to_numpy(dtype=float) * 100.0,
            2,
        )
        bang_quoc_gia = bang_quoc_gia.merge(
            bang_gdp[["country_code", "gdp_trung_binh"]],
            on="country_code",
            how="inner",
        )

        tuong_quan_cong_bo = (
            bang_quoc_gia["gdp_trung_binh"].rank().corr(
                bang_quoc_gia["so_cong_bo"].rank()
            )
            if (bang_quoc_gia["gdp_trung_binh"].nunique() > 1
                and bang_quoc_gia["so_cong_bo"].nunique() > 1)
            else None
        )
        tuong_quan_oa = (
            bang_quoc_gia["gdp_trung_binh"].rank().corr(
                bang_quoc_gia["ty_le_truy_cap_mo_pct"].rank()
            )
            if (bang_quoc_gia["gdp_trung_binh"].nunique() > 1
                and bang_quoc_gia["ty_le_truy_cap_mo_pct"].nunique() > 1)
            else None
        )

        co_du_nhom = bang_nhom["so_quoc_gia"] > 0
        bang_co_du_nhom = bang_nhom[co_du_nhom]
        ty_le_cao_nhat = float(bang_co_du_nhom["ty_le_truy_cap_mo_pct"].max())
        ty_le_thap_nhat = float(bang_co_du_nhom["ty_le_truy_cap_mo_pct"].min())

        return {
            "so_nhom_gdp": 4,
            "bang_nhom_gdp": [
                {str(k): (None if pd.isna(v) else v.item() if hasattr(v, "item") else v)
                 for k, v in dong.items()}
                for dong in bang_nhom.to_dict("records")
            ],
            "tuong_quan_spearman_gdp_so_cong_bo": (
                None if tuong_quan_cong_bo is None
                else round(float(tuong_quan_cong_bo), 4)
            ),
            "tuong_quan_spearman_gdp_ty_le_oa": (
                None if tuong_quan_oa is None
                else round(float(tuong_quan_oa), 4)
            ),
            "chenh_lech_ty_le_oa_cao_thap_pct": round(
                ty_le_cao_nhat - ty_le_thap_nhat, 2
            ),
            "chu_thich": (
                "GDP phan nhom theo bo tu phan vi GDP trung binh cua tung quoc gia; "
                "he so tuong quan la Spearman rank va khong dong nghia voi quan he nhan qua."
            ),
        }


def _tao_bo_phan_tich() -> BoPhanTichCongBo:
    """Khoi tao BoPhanTichCongBo theo cau_hinh.yaml."""
    cfg = CauHinhDuAn("cau_hinh.yaml").lay("phan_tich")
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
