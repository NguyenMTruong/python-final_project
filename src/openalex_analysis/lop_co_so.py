"""Cac lop ngoai le rieng va lop truu tuong co so cho du an."""

from abc import ABC, abstractmethod
from pathlib import Path
import pandas as pd


class LoiDuLieuError(Exception):
    """Ngoai le co so cho moi loi du lieu do chuong trinh phat ra."""


class ThieuCotError(LoiDuLieuError):
    """Phat ra khi DataFrame thieu cot bat buoc."""


class DuLieuRongError(LoiDuLieuError):
    """Phat ra khi du lieu dau vao rong hoac cot toan gia tri thieu."""


class LoiCauHinhError(LoiDuLieuError):
    """Phat ra khi tep cau hinh khong ton tai hoac thieu khoa bat buoc."""


class LoiKetNoiApiError(LoiDuLieuError):
    """Phat ra khi goi REST API that bai va khong co bo dem."""


class BoNapDuLieu(ABC):
    """Lop truu tuong dinh nghia giao dien nap du lieu tu mot nguon."""

    def __init__(self, duong_dan_cache: str | Path) -> None:
        """Khoi tao bo nap voi duong dan tep bo dem.

        Tham so:
            duong_dan_cache: duong dan tep luu bo dem trong data/raw/.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        self._duong_dan_cache = Path(duong_dan_cache)

    @property
    def duong_dan_cache(self) -> Path:
        """Tra ve duong dan tep bo dem.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong Path tro toi tep bo dem.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        return self._duong_dan_cache

    @abstractmethod
    def tai(self) -> pd.DataFrame:
        """Tai du lieu tu bo dem hoac nguon goc va tra ve DataFrame.

        Tham so:
            Khong co.

        Tra ve:
            DataFrame chua du lieu tho cua nguon.

        Ngoai le:
            LoiKetNoiApiError: khi khong the tai du lieu tu API.
            LoiDuLieuError: khi tep du lieu loi hoac khong doc duoc.
        """

    def __repr__(self) -> str:
        """Tra ve chuoi mo ta doi tuong bo nap."""
        return f"{self.__class__.__name__}(cache='{self._duong_dan_cache}')"
