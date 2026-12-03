"""Thu thap du lieu tu REST API ve bo dem va nap cac nguon thanh mot bang."""

from __future__ import annotations

import json
import logging
import math
import time
import urllib.error
import urllib.parse
import urllib.request
from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

import pandas as pd

from .cau_hinh import CauHinhDuAn
from .lop_co_so import (BoNapDuLieu, DuLieuRongError, LoiCauHinhError,
                        LoiDuLieuError, LoiKetNoiApiError, ThieuCotError)

LOG = logging.getLogger(__name__)
TEP_CAU_HINH_MAC_DINH = Path(__file__).resolve().parents[2] / "cau_hinh.yaml"

class TienIchTepJson:
    """Cac phuong thuc tinh dung chung cho bo nap doc tep JSON trong bo dem."""

    @staticmethod
    def doc_json(tep: Path) -> Any:
        """Doc mot tep JSON ma hoa UTF-8."""
        try:
            with Path(tep).open(encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError) as loi:
            raise LoiDuLieuError(
                f"Khong doc duoc tep JSON {tep}: {loi}"
            ) from loi

    @staticmethod
    def liet_ke_tep(thu_muc: Path, mau: str) -> list[Path]:
        """Liet ke cac tep khop mau trong thu muc, da sap xep."""
        thu_muc = Path(thu_muc)

        if not thu_muc.is_dir():
            raise LoiDuLieuError(
                f"Khong co thu muc bo dem: {thu_muc}"
            )

        cac_tep = sorted(thu_muc.glob(mau))

        if not cac_tep:
            raise LoiDuLieuError(
                f"Khong co tep {mau} trong {thu_muc}"
            )

        return cac_tep

    @staticmethod
    def thanh_bang(
        dong: list[dict[str, Any]],
        cot: list[str],
        ten: str
    ) -> pd.DataFrame:
        """Doi danh sach dong thanh bang theo thu tu cot da khai bao."""
        if not dong:
            raise DuLieuRongError(
                f"Nguon {ten} khong co dong nao"
            )

        return pd.DataFrame(dong, columns=cot)

class ThuThapApi(ABC):
    """Lop co so cho viec thu thap du lieu tu REST API ve bo dem."""

    SO_LAN_THU = 4

    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        self._cau_hinh = cau_hinh

    @abstractmethod
    def thu_thap(self) -> list[Path]:
        """Tai cac trang chua co trong bo dem."""
        raise NotImplementedError

    @staticmethod
    def tao_url(goc: str, tham_so: dict[str, Any]) -> str:
        return f"{goc}?{urllib.parse.urlencode(tham_so, safe=',:')}"

    @staticmethod
    def ghi_json(tep: Path, du_lieu: Any) -> None:
        tep.parent.mkdir(parents=True, exist_ok=True)

        tam = tep.with_suffix(".tmp")
        tam.write_text(
            json.dumps(du_lieu, ensure_ascii=False),
            encoding="utf-8"
        )
        tam.replace(tep)

    def goi_json(self, url: str) -> Any:
        loi_cuoi: Exception | None = None

        for lan in range(self.SO_LAN_THU):
            try:
                yeu_cau = urllib.request.Request(
                    url,
                    headers={
                        "User-Agent": "cong-bo-oa-sinh-vien/1.0"
                    }
                )

                with urllib.request.urlopen(
                    yeu_cau, timeout=60
                ) as phan_hoi:
                    return json.load(phan_hoi)

            except urllib.error.HTTPError as loi:
                if 400 <= loi.code < 500 and loi.code != 429:
                    raise LoiKetNoiApiError(
                        f"API tra ve loi {loi.code}: {url}"
                    ) from loi

                loi_cuoi = loi

            except (
                urllib.error.URLError,
                TimeoutError,
                json.JSONDecodeError
            ) as loi:
                loi_cuoi = loi

            time.sleep(2 ** lan)

        raise LoiKetNoiApiError(
            f"Khong goi duoc API sau {self.SO_LAN_THU} lan: "
            f"{url} ({loi_cuoi})"
        )

class ThuThapWorldBank(ThuThapApi):
    """Thu thap cac chi so quoc gia va bang danh sach quoc gia."""

    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        super().__init__(cau_hinh)
        self._cfg = cau_hinh.lay("nguon_api")["worldbank"]

    @property
    def thu_muc_dem(self) -> Path:
        raw = Path(self._cau_hinh.lay("duong_dan")["raw"])
        return raw / self._cfg["thu_muc_con"]

    def _url_chi_so(
        self,
        ma_chi_so: str,
        khoang_nam: str,
        trang: int
    ) -> str:
        tham_so = {
            "format": "json",
            "date": khoang_nam,
            "per_page": self._cfg["so_ban_ghi_moi_trang"],
            "page": trang,
        }

        return self.tao_url(
            f"{self._cfg['url']}/{ma_chi_so}",
            tham_so
        )

    @staticmethod
    def so_trang(du_lieu: Any, nguon: str) -> int:
        if (
            not isinstance(du_lieu, list)
            or len(du_lieu) < 2
            or "pages" not in du_lieu[0]
        ):
            raise LoiDuLieuError(
                f"Phan hoi World Bank khong dung khuon: {nguon}"
            )

        return int(du_lieu[0]["pages"])

    def _tai_quoc_gia(self) -> Path:
        tep = Path(self._cfg["tep_quoc_gia"])

        if not tep.exists():
            url = self.tao_url(
                self._cfg["url_quoc_gia"],
                {"format": "json", "per_page": 400}
            )

            self.ghi_json(tep, self.goi_json(url))

            LOG.info("Da tai bang quoc gia World Bank")

        return tep

    def thu_thap(self) -> list[Path]:
        oa = self._cau_hinh.lay("nguon_api")["openalex"]

        khoang_nam = (
            f"{oa['nam_bat_dau']}:{oa['nam_ket_thuc']}"
        )

        cac_tep: list[Path] = []

        for ten_chi_so, ma in self._cfg["chi_so"].items():
            trang, tong_trang = 1, 1

            while trang <= tong_trang:
                tep = (
                    self.thu_muc_dem
                    / f"{ten_chi_so}_trang{trang:03d}.json"
                )

                if tep.exists():
                    du_lieu = TienIchTepJson.doc_json(tep)
                else:
                    du_lieu = self.goi_json(
                        self._url_chi_so(
                            ma, khoang_nam, trang
                        )
                    )

                    self.ghi_json(tep, du_lieu)

                    LOG.info("Da tai %s", tep.name)

                    time.sleep(
                        self._cfg["nghi_giua_cac_lan_goi_giay"]
                    )

                tong_trang = self.so_trang(
                    du_lieu, tep.name
                )

                cac_tep.append(tep)
                trang += 1

        self._tai_quoc_gia()

        LOG.info(
            "World Bank: %d tep bo dem",
            len(cac_tep)
        )

        return cac_tep

class BoNapOpenAlex(TienIchTepJson, BoNapDuLieu):
    """Doc cac trang JSON OpenAlex trong bo dem va tach moi cong bo."""

    COT = [
        "work_id",
        "publication_year",
        "publication_date",
        "cited_by_count",
        "is_oa",
        "oa_status",
        "country_code",
    ]

    @staticmethod
    def lam_phang(
        cong_bo: dict[str, Any]
    ) -> list[dict[str, Any]]:
        """Tach mot cong bo thanh cac dong theo quoc gia tac gia."""

        mo = cong_bo.get("open_access") or {}

        goc = {
            "work_id": cong_bo.get("id"),
            "publication_year": cong_bo.get("publication_year"),
            "publication_date": cong_bo.get("publication_date"),
            "cited_by_count": cong_bo.get("cited_by_count"),
            "is_oa": mo.get("is_oa"),
            "oa_status": mo.get("oa_status"),
        }

        ma_quoc_gia: list[str | None] = []

        for tac_gia in cong_bo.get("authorships") or []:
            ma_quoc_gia.extend(
                tac_gia.get("countries") or []
            )

        if not ma_quoc_gia:
            ma_quoc_gia = [None]

        return [
            {**goc, "country_code": ma}
            for ma in ma_quoc_gia
        ]

    def tai(self) -> pd.DataFrame:
        """Doc cac trang OpenAlex va noi thanh mot bang."""

        dong: list[dict[str, Any]] = []
        so_cong_bo = 0

        cac_tep = self.liet_ke_tep(
            self.duong_dan_cache,
            "nam*_trang*.json"
        )

        for tep in cac_tep:
            noi_dung = self.doc_json(tep)

            ket_qua = (
                noi_dung.get("results")
                if isinstance(noi_dung, dict)
                else None
            )

            if ket_qua is None:
                raise LoiDuLieuError(
                    f"Tep {tep.name} khong co khoa results"
                )

            for cong_bo in ket_qua:
                dong.extend(self.lam_phang(cong_bo))

            so_cong_bo += len(ket_qua)

        LOG.info(
            "OpenAlex: %d tep, %d cong bo, "
            "%d dong sau khi tach quoc gia",
            len(cac_tep),
            so_cong_bo,
            len(dong)
        )

        return self.thanh_bang(
            dong,
            self.COT,
            "openalex"
        )

class BoNapWorldBank(TienIchTepJson, BoNapDuLieu):
    """Doc cac trang chi so World Bank va gop thanh mot bang."""

    def __init__(
        self,
        duong_dan_cache: str | Path,
        chi_so: list[str]
    ) -> None:
        super().__init__(duong_dan_cache)
        self._chi_so = list(chi_so)

    def tai(self) -> pd.DataFrame:
        """Doc cac chi so trong bo dem va gop theo quoc gia, nam."""

        gop: dict[
            tuple[str | None, int],
            dict[str, Any]
        ] = {}

        for ten in self._chi_so:
            cac_tep = self.liet_ke_tep(
                self.duong_dan_cache,
                f"{ten}_trang*.json"
            )

            for tep in cac_tep:
                noi_dung = self.doc_json(tep)

                if (
                    not isinstance(noi_dung, list)
                    or len(noi_dung) < 2
                ):
                    raise LoiDuLieuError(
                        f"Tep {tep.name} khong dung khuon World Bank"
                    )

                for muc in noi_dung[1] or []:
                    quoc_gia = muc.get("country") or {}
                    ma = quoc_gia.get("id")

                    try:
                        nam = int(muc.get("date"))
                    except (TypeError, ValueError) as loi:
                        raise LoiDuLieuError(
                            f"Nam khong hop le trong {tep.name}: "
                            f"{muc.get('date')!r}"
                        ) from loi

                    dong = gop.setdefault(
                        (ma, nam),
                        {
                            "country_code": ma,
                            "publication_year": nam,
                            "ten_quoc_gia": quoc_gia.get("value"),
                        }
                    )

                    dong[ten] = muc.get("value")

        LOG.info(
            "World Bank: %d cap (quoc gia, nam)",
            len(gop)
        )

        cot = [
            "country_code",
            "publication_year",
            "ten_quoc_gia",
            *self._chi_so
        ]

        return self.thanh_bang(
            list(gop.values()),
            cot,
            "worldbank"
        )

class BoGhepNguon:
    """Chua nhieu bo nap va ghep du lieu theo khoa chung."""

    def __init__(
        self,
        nguon: list[BoNapDuLieu],
        khoa_ghep: list[str]
    ) -> None:
        if len(nguon) < 2:
            raise LoiDuLieuError(
                "Can it nhat hai nguon de ghep thanh mot bang"
            )

        self._nguon = list(nguon)
        self._khoa = list(khoa_ghep)

    @classmethod
    def tu_cau_hinh(
        cls,
        cau_hinh: CauHinhDuAn,
        thu_muc_raw: str | Path
    ) -> BoGhepNguon:
        """Dung bo ghep OpenAlex va World Bank tu cau hinh."""

        goc = Path(thu_muc_raw)

        nguon_api = cau_hinh.lay("nguon_api")
        oa = nguon_api["openalex"]
        wb = nguon_api["worldbank"]

        nguon: list[BoNapDuLieu] = [
            BoNapOpenAlex(
                goc / oa["thu_muc_con"]
            ),
            BoNapWorldBank(
                goc / wb["thu_muc_con"],
                list(wb["chi_so"])
            ),
        ]

        return cls(
            nguon,
            list(cau_hinh.lay("nap")["khoa_ghep"])
        )

    @property
    def khoa_ghep(self) -> list[str]:
        return list(self._khoa)

    def __len__(self) -> int:
        return len(self._nguon)

    def __getitem__(self, vi_tri: int) -> BoNapDuLieu:
        return self._nguon[vi_tri]

    def nap(self) -> pd.DataFrame:
        """Nap moi nguon va ghep lan luot vao bang nguon dau."""

        bang = self._nguon[0].tai()

        for nguon in self._nguon[1:]:
            bang = self._ghep(
                bang,
                nguon.tai(),
                type(nguon).__name__
            )

        return bang

    def _ghep(
        self,
        trai: pd.DataFrame,
        phai: pd.DataFrame,
        ten_phai: str
    ) -> pd.DataFrame:
        """Ghep trai voi phai bang khoa va kiem tra tinh duy nhat."""

        thieu = [
            k for k in self._khoa
            if k not in trai.columns or k not in phai.columns
        ]

        if thieu:
            raise ThieuCotError(
                f"Thieu cot khoa ghep: {', '.join(thieu)}"
            )

        try:
            ket_qua = trai.merge(
                phai,
                on=self._khoa,
                how="left",
                validate="many_to_one",
                indicator=True
            )

        except pd.errors.MergeError as loi:
            raise LoiDuLieuError(
                f"Khoa ghep {self._khoa} khong duy nhat "
                f"o nguon {ten_phai}: {loi}"
            ) from loi

        khong_khop = ket_qua["_merge"] == "left_only"

        khong_co_ma = int(
            trai[self._khoa[0]].isna().sum()
        )

        ma_la = (
            ket_qua.loc[khong_khop, self._khoa[0]]
            .dropna()
            .unique()
        )

        LOG.info(
            "Ghep %s: trai %d dong, phai %d dong, ket qua %d dong",
            ten_phai,
            len(trai),
            len(phai),
            len(ket_qua)
        )

        LOG.info(
            "Ghep %s: %d dong khong khop, trong do %d dong "
            "khong co %s; %d ma khong khop, vi du %s",
            ten_phai,
            int(khong_khop.sum()),
            khong_co_ma,
            self._khoa[0],
            len(ma_la),
            list(ma_la[:10])
        )

        return ket_qua.drop(columns="_merge")

TEP_CAU_HINH_MAC_DINH = (
    Path(__file__).resolve().parents[2] / "cau_hinh.yaml"
)


def nap_du_lieu(
    duong_dan: str | Path
) -> pd.DataFrame:
    """Nap cac nguon trong thu muc du lieu thanh mot bang da ghep."""

    cau_hinh = CauHinhDuAn(
        TEP_CAU_HINH_MAC_DINH
    )

    return BoGhepNguon.tu_cau_hinh(
        cau_hinh,
        duong_dan
    ).nap()

