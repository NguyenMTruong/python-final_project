""" Các cấu hình của project """

from pathlib import Path
from typing import Any
import yaml
from .lop_co_so import LoiCauHinhError

class CauHinhDuAn:
    """Quản lý tham số cấu hình đọc từ cau_hinh.yaml."""
    """Bổ sung các khóa khác khi cần thiết, ví dụ "du_an", "duong_dan", "nguon_api", "lam_sach", "phan_tich", "bieu_do", sẽ được thêm vào KHOA_BAT_BUOC khi cần thiết."""
    KHOA_BAT_BUOC = (
        "du_an", 
        "duong_dan", 
        "nguon_api",
        "nap",
        "lam_sach",
        "phan_tich",
        "bieu_do",
        )

    def __init__(self, duong_dan: str | Path = "cau_hinh.yaml") -> None:
        """Đọc tệp YAML và kiểm tra các khóa cấp ngoài cùng.

        Tham số:
            duong_dan: đường dẫn tới tệp cau_hinh.yaml.

        Trả về:
            None.

        Ngoại lệ:
            LoiCauHinhError: khi tệp không tồn tại hoặc thiếu khóa bắt buộc.
        """
        self._duong_dan = Path(duong_dan)
        if not self._duong_dan.exists():
            raise LoiCauHinhError(f"Không tìm thấy tệp cấu hình: {self._duong_dan}")
        
        with self._duong_dan.open("r", encoding="utf-8") as f:
            du_lieu = yaml.safe_load(f)

        if not isinstance(du_lieu, dict):
            raise LoiCauHinhError("Nội dung tệp cấu hình phải là ánh xạ YAML hợp lệ.")
        
        thieu = [k for k in self.KHOA_BAT_BUOC if k not in du_lieu]

        if thieu:
            raise LoiCauHinhError(f"Tệp cấu hình thiếu khóa bắt buộc: {thieu}")
        
        self._du_lieu: dict[str, Any] = du_lieu

    @property
    def seed(self) -> int:
        """Trả về giá trị seed cố định của dự án.

        Tham số:
            Không có.

        Trả về:
            Số nguyên seed.

        Ngoại lệ:
            Không phát ra ngoại lệ.
        """
        return int(self._du_lieu["du_an"]["seed"])

    def lay(self, khoa: str) -> Any:
        """Lấy giá trị theo khóa cấp ngoài cùng.

        Tham số:
            khoa: tên khóa trong cau_hinh.yaml.

        Trả về:
            Giá trị tương ứng với khóa.
        Ngoại lệ:
            Không phát ra ngoại lệ.
        """
        if khoa not in self._du_lieu:
            raise LoiCauHinhError(f"Khong tim thay khoa '{khoa}' trong cau hinh.")
        return self._du_lieu[khoa]
    