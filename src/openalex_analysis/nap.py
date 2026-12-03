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
