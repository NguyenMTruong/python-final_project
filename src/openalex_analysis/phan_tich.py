"""Phân tích dữ liệu công bố khoa học và mức độ truy cập mở."""

import numpy as np
import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import DuLieuRongError, ThieuCotError
from .nap import TEP_CAU_HINH_MAC_DINH


class BoPhanTichCongBo:
    """Tổng hợp chỉ số công bố, truy cập mở và phân tích theo GDP."""

    def __init__(self, nguong_toi_thieu: int = 30, top_n: int = 10) -> None:
        """Khởi tạo bộ phân tích.

        Args:
            nguong_toi_thieu: Số công bố tối thiểu để một quốc gia được xét
                khi tìm tỷ lệ truy cập mở cao nhất và thấp nhất.
            top_n: Số quốc gia có lượng công bố cao nhất dùng trong các chỉ số
                nhóm dẫn đầu.
        """
        self._nguong_toi_thieu = nguong_toi_thieu
        self._top_n = top_n

    def tong_hop_theo(self, df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
        """Tổng hợp số công bố, tỷ lệ truy cập mở và trích dẫn theo nhóm.

        Args:
            df: DataFrame đã làm sạch, gồm các cột `work_id`, `is_oa`,
                `cited_by_count` và các cột nhóm.
            theo: Danh sách tên cột dùng để nhóm dữ liệu.

        Returns:
            DataFrame mỗi dòng là một nhóm, sắp xếp giảm dần theo số công bố.
            Các chỉ số gồm số công bố, số và tỷ lệ truy cập mở, cùng số trích
            dẫn trung bình và trung vị.

        Raises:
            DuLieuRongError: Nếu DataFrame rỗng hoặc `work_id`/`is_oa` chỉ có
                giá trị thiếu.
            ThieuCotError: Nếu danh sách nhóm rỗng hoặc thiếu cột cần thiết.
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
        """Tính tỷ lệ truy cập mở theo phần trăm, bỏ qua giá trị thiếu.

        Args:
            df: DataFrame có cột `is_oa`.

        Returns:
            Tỷ lệ phần trăm được làm tròn đến hai chữ số thập phân; `None`
            nếu DataFrame rỗng.
        """
        if df.empty:
            return None
        return round(float(df["is_oa"].astype(float).mean()) * 100.0, 2)

    def tra_loi(self, df: pd.DataFrame) -> dict[str, object]:
        """Tính các chỉ số chính để trả lời câu hỏi phân tích.

        Args:
            df: DataFrame đã làm sạch, có các cột cần thiết để tổng hợp theo
                quốc gia. Nếu có `gdp_dau_nguoi`, kết quả cũng bao gồm phân
                tích GDP.

        Returns:
            Từ điển chứa tổng số công bố, số quốc gia, tỷ lệ truy cập mở,
            các chỉ số về nhóm quốc gia dẫn đầu và, nếu có dữ liệu GDP,
            kết quả phân tích GDP.

        Raises:
            DuLieuRongError: Nếu DataFrame rỗng hoặc dữ liệu bắt buộc không
                có giá trị để tổng hợp.
            ThieuCotError: Nếu thiếu cột bắt buộc để tổng hợp.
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
        if "gdp_dau_nguoi" in df.columns:
            ket_qua["phan_tich_gdp"] = self.phan_tich_gdp(df)
        return ket_qua

    def tong_hop_theo_nhom_gdp(self, df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
        """Chia quốc gia thành các nhóm GDP và tổng hợp công bố, truy cập mở.

        Mỗi quốc gia được xếp nhóm theo GDP bình quân đầu người qua các năm
        có dữ liệu; các ngưỡng nhóm được xác định bằng tứ phân vị.

        Args:
            df: DataFrame có các cột `country_code`, `publication_year`,
                `gdp_dau_nguoi`, `work_id` và `is_oa`.

        Returns:
            Cặp DataFrame gồm (1) GDP bình quân và nhóm của từng quốc gia,
            (2) số quốc gia, số công bố, số công bố truy cập mở, tỷ lệ truy
            cập mở và GDP bình quân của từng nhóm.

        Raises:
            DuLieuRongError: Nếu DataFrame rỗng, không có GDP hợp lệ hoặc
                không có công bố ghép được với dữ liệu GDP.
            ThieuCotError: Nếu thiếu một trong các cột bắt buộc.
        """
        if df.empty:
            raise DuLieuRongError("Khong the phan nhom GDP tren bang du lieu rong.")
        cot_can = ("country_code", "publication_year", "gdp_dau_nguoi",
                    "work_id", "is_oa")
        thieu = [c for c in cot_can if c not in df.columns]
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
                thu_tu_gdp, q=4, labels=ten_nhom, duplicates="drop")
        except ValueError:
            bang_gdp["nhom_gdp"] = pd.Categorical(
                ["Thap"] * len(bang_gdp), categories=ten_nhom, ordered=True)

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
        so_bai = bang_nhom["so_cong_bo"].to_numpy(dtype=float)
        so_oa = bang_nhom["so_truy_cap_mo"].to_numpy(dtype=float)
        bang_nhom["ty_le_truy_cap_mo_pct"] = np.round(
            np.divide(so_oa, so_bai,
                      out=np.zeros_like(so_bai),
                      where=so_bai > 0) * 100.0,
            2,
        )
        bang_nhom["gdp_trung_binh"] = np.round(
            bang_nhom["gdp_trung_binh"].to_numpy(dtype=float), 2)
        return bang_gdp, bang_nhom

    def phan_tich_gdp(self, df: pd.DataFrame) -> dict[str, object]:
        """Phân tích mối liên hệ giữa GDP, số công bố và tỷ lệ truy cập mở.

        Tính tương quan Spearman giữa GDP bình quân đầu người và các chỉ số
        theo quốc gia, đồng thời so sánh tỷ lệ truy cập mở giữa các nhóm GDP.
        Các tương quan mô tả mức độ liên hệ, không chứng minh quan hệ nhân quả.

        Args:
            df: DataFrame có dữ liệu công bố và các cột GDP cần thiết.

        Returns:
            Từ điển gồm bảng tổng hợp theo nhóm GDP, các hệ số tương quan
            Spearman, độ chênh tỷ lệ truy cập mở giữa nhóm cao nhất và thấp
            nhất, cùng chú thích phương pháp.

        Raises:
            DuLieuRongError: Nếu không có dữ liệu phù hợp để phân tích GDP.
            ThieuCotError: Nếu thiếu cột bắt buộc.
        """
        bang_gdp, bang_nhom = self.tong_hop_theo_nhom_gdp(df)
        bang_qg = (
            df.groupby("country_code", as_index=False)
            .agg(
                so_cong_bo=("work_id", "count"),
                ty_le_truy_cap_mo_pct=("is_oa", "mean"),
            )
        )
        bang_qg["ty_le_truy_cap_mo_pct"] = np.round(
            bang_qg["ty_le_truy_cap_mo_pct"].to_numpy(dtype=float) * 100.0, 2)
        bang_qg = bang_qg.merge(
            bang_gdp[["country_code", "gdp_trung_binh"]],
            on="country_code",
            how="inner",
        )

        tuong_quan_cong_bo = (
            bang_qg["gdp_trung_binh"].rank().corr(
                bang_qg["so_cong_bo"].rank())
            if bang_qg["gdp_trung_binh"].nunique() > 1
            and bang_qg["so_cong_bo"].nunique() > 1
            else None
        )
        tuong_quan_oa = (
            bang_qg["gdp_trung_binh"].rank().corr(
                bang_qg["ty_le_truy_cap_mo_pct"].rank())
            if bang_qg["gdp_trung_binh"].nunique() > 1
            and bang_qg["ty_le_truy_cap_mo_pct"].nunique() > 1
            else None
        )
        bang_co_du_nhom = bang_nhom[bang_nhom["so_quoc_gia"] > 0]
        return {
            "so_nhom_gdp": 4,
            "bang_nhom_gdp": [
                {str(k): (None if pd.isna(v)
                          else v.item() if hasattr(v, "item") else v)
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
                float(bang_co_du_nhom["ty_le_truy_cap_mo_pct"].max()
                      - bang_co_du_nhom["ty_le_truy_cap_mo_pct"].min()), 2),
            "chu_thich": (
                "GDP phan nhom theo quartile GDP trung binh cua tung quoc gia; "
                "he so tuong quan la Spearman rank va khong dong nghia voi quan he nhan qua."
            ),
        }


def _tao_bo_phan_tich() -> BoPhanTichCongBo:
    """Tạo bộ phân tích với ngưỡng và số nhóm đọc từ cấu hình dự án.

    Returns:
        Bộ phân tích được cấu hình theo mục `phan_tich`.
    """
    cfg = CauHinhDuAn(TEP_CAU_HINH_MAC_DINH).lay("phan_tich")
    return BoPhanTichCongBo(
        nguong_toi_thieu=int(cfg.get("nguong_cong_bo_toi_thieu", 30)),
        top_n=int(cfg.get("top_n_quoc_gia", 10)),
    )


def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Hàm tiện ích tổng hợp dữ liệu theo các cột được chỉ định.

    Args:
        df: DataFrame đã làm sạch.
        theo: Danh sách tên cột dùng để nhóm dữ liệu.

    Returns:
        DataFrame thống kê theo nhóm; xem
        :meth:`BoPhanTichCongBo.tong_hop_theo` để biết các cột kết quả.

    Raises:
        DuLieuRongError: Nếu DataFrame rỗng hoặc dữ liệu bắt buộc không hợp lệ.
        ThieuCotError: Nếu danh sách nhóm rỗng hoặc thiếu cột cần thiết.
    """
    return _tao_bo_phan_tich().tong_hop_theo(df, theo)


def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    """Hàm tiện ích tính các chỉ số trả lời câu hỏi phân tích.

    Args:
        df: DataFrame đã làm sạch.

    Returns:
        Từ điển các chỉ số chính dùng cho `tom_tat.json` và báo cáo; xem
        :meth:`BoPhanTichCongBo.tra_loi` để biết chi tiết.

    Raises:
        DuLieuRongError: Nếu DataFrame rỗng hoặc dữ liệu bắt buộc không hợp lệ.
        ThieuCotError: Nếu thiếu cột cần thiết để tính các chỉ số.
    """
    return _tao_bo_phan_tich().tra_loi(df)
