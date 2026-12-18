"""Thu thap du lieu tu REST API ve bo dem va nap cac nguon thanh mot bang."""

from __future__ import annotations

import json
import logging
import os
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
        """Doc mot tep JSON ma hoa UTF-8.

        Tham so:
            tep: duong dan toi tep JSON.

        Tra ve:
            Noi dung JSON da parse.

        Ngoai le:
            LoiDuLieuError: khi khong mo duoc tep hoac JSON hong.
        """
        try:
            with Path(tep).open(encoding="utf-8") as f:
                return json.load(f)
        except (OSError, json.JSONDecodeError) as loi:
            raise LoiDuLieuError(f"Khong doc duoc tep JSON {tep}: {loi}") from loi

    @staticmethod
    def liet_ke_tep(thu_muc: Path, mau: str) -> list[Path]:
        """Liet ke cac tep khop mau trong thu muc, da sap xep.

        Tham so:
            thu_muc: thu muc bo dem.
            mau: mau ten tep, vi du "*trang*.json".

        Tra ve:
            Danh sach tep theo thu tu ten.

        Ngoai le:
            LoiDuLieuError: khi thu muc khong ton tai hoac khong co tep nao.
        """
        thu_muc = Path(thu_muc)
        if not thu_muc.is_dir():
            raise LoiDuLieuError(f"Khong co thu muc bo dem: {thu_muc}")
        cac_tep = sorted(thu_muc.glob(mau))
        if not cac_tep:
            raise LoiDuLieuError(f"Khong co tep {mau} trong {thu_muc}")
        return cac_tep

    @staticmethod
    def thanh_bang(dong: list[dict[str, Any]], cot: list[str], ten: str) -> pd.DataFrame:
        """Doi danh sach dong thanh bang theo thu tu cot da khai bao.

        Tham so:
            dong: danh sach dong, moi dong la mot tu dien.
            cot: ten cac cot cua bang dau ra.
            ten: ten nguon, dung trong thong bao loi.

        Tra ve:
            Bang du lieu.

        Ngoai le:
            DuLieuRongError: khi khong co dong nao.
        """
        if not dong:
            raise DuLieuRongError(f"Nguon {ten} khong co dong nao")
        return pd.DataFrame(dong, columns=cot)


class ThuThapApi(ABC):
    """Lop co so cho viec thu thap du lieu tu REST API ve bo dem trong data/raw."""

    SO_LAN_THU = 4
    KHOA_BAT_BUOC: tuple[str, ...] = ()
    TEN_NGUON = ""

    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        """Khoi tao bo thu thap va kiem tra cac khoa cau hinh can dung.

        Tham so:
            cau_hinh: doi tuong cau hinh da doc.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi thieu nhom nguon_api hoac khoa cua nguon.
        """
        self._cau_hinh = cau_hinh
        nguon_api = cau_hinh.lay("nguon_api")
        if self.TEN_NGUON not in nguon_api:
            raise LoiCauHinhError(f"cau_hinh.yaml thieu nguon_api.{self.TEN_NGUON}")
        self._cfg: dict[str, Any] = nguon_api[self.TEN_NGUON]
        thieu = [k for k in self.KHOA_BAT_BUOC if k not in self._cfg]
        if thieu:
            raise LoiCauHinhError(
                f"cau_hinh.yaml, nguon_api.{self.TEN_NGUON} thieu khoa: {', '.join(thieu)}")

    @property
    def thu_muc_dem(self) -> Path:
        """Thu muc bo dem cua nguon, nam trong data/raw.

        Tham so:
            Khong co.

        Tra ve:
            Doi tuong Path tro toi thu muc bo dem cua nguon.

        Ngoai le:
            LoiCauHinhError: khi cau_hinh.yaml thieu nhom duong_dan.
            KeyError: khi thieu khoa thu_muc_raw hoac thu_muc_con.
        """
        raw = Path(self._cau_hinh.lay("duong_dan")["thu_muc_raw"])
        return raw / self._cfg["thu_muc_con"]

    @abstractmethod
    def thu_thap(self) -> list[Path]:
        """Tai cac trang chua co trong bo dem.

        Tham so:
            Khong co.

        Tra ve:
            Danh sach tep bo dem (ca tep cu lan tep moi tai).

        Ngoai le:
            LoiKetNoiApiError: khi API loi sau nhieu lan thu.
        """

    @staticmethod
    def tao_url(goc: str, tham_so: dict[str, Any]) -> str:
        """Ghep duong dan goc va tham so truy van thanh mot URL.

        Tham so:
            goc: duong dan API khong kem tham so.
            tham_so: cac cap khoa-gia tri truy van.

        Tra ve:
            URL day du.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        return f"{goc}?{urllib.parse.urlencode(tham_so, safe=',:')}"

    @staticmethod
    def ghi_json(tep: Path, du_lieu: Any) -> None:
        """Ghi JSON ra tep qua tep tam de khong de lai tep dang do.

        Tham so:
            tep: duong dan dich.
            du_lieu: noi dung co the chuyen sang JSON.

        Tra ve:
            None.

        Ngoai le:
            OSError: khi khong tao duoc thu muc hoac khong ghi duoc tep.
            TypeError: khi du_lieu khong chuyen sang JSON duoc.
        """
        tep.parent.mkdir(parents=True, exist_ok=True)
        tam = tep.with_suffix(".tmp")
        tam.write_text(json.dumps(du_lieu, ensure_ascii=False), encoding="utf-8")
        tam.replace(tep)

    def goi_json(self, url: str, timeout: int = 60) -> Any:
        """Goi GET toi URL, thu lai khi loi tam thoi.

        Tham so:
            url: dia chi can goi.
            timeout: so giay cho moi lan goi.

        Tra ve:
            Noi dung JSON da parse.

        Ngoai le:
            LoiKetNoiApiError: khi loi 4xx (tru 429) hoac het so lan thu.
        """
        loi_cuoi: Exception | None = None
        for lan in range(self.SO_LAN_THU):
            try:
                yeu_cau = urllib.request.Request(
                    url, headers={"User-Agent": "cong-bo-oa-sinh-vien/1.0"})
                with urllib.request.urlopen(yeu_cau, timeout=timeout) as phan_hoi:
                    return json.load(phan_hoi)
            except urllib.error.HTTPError as loi:
                if 400 <= loi.code < 500 and loi.code != 429:
                    raise LoiKetNoiApiError(f"API tra ve loi {loi.code}: {url}") from loi
                loi_cuoi = loi
            except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as loi:
                loi_cuoi = loi
            time.sleep(2 ** lan)
        raise LoiKetNoiApiError(
            f"Khong goi duoc API sau {self.SO_LAN_THU} lan: {url} ({loi_cuoi})")


class ThuThapOpenAlex(ThuThapApi):
    """Thu thap cac cong bo tu OpenAlex bang phan trang cursor, mot trang mot tep."""

    TEN_NGUON = "openalex"
    KHOA_BAT_BUOC = ("url", "filter", "select", "per_page", "so_trang_toi_da",
                     "timeout_giay", "nghi_giua_cac_lan_goi_giay", "thu_muc_con",
                     "mailto")

    def __init__(self, cau_hinh: CauHinhDuAn) -> None:
        """Khoi tao bo thu thap OpenAlex va kiem tra khoang nam trong cau hinh.

        Tham so:
            cau_hinh: doi tuong cau hinh da doc.

        Tra ve:
            None.

        Ngoai le:
            LoiCauHinhError: khi thieu khoa cua nguon, chi khai bao mot trong hai khoa
                nam_bat_dau va nam_ket_thuc, hai khoa nay khong phai so nguyen,
                hoac nam_bat_dau lon hon nam_ket_thuc.
        """
        super().__init__(cau_hinh)
        cac_khoa_nam = ("nam_bat_dau", "nam_ket_thuc")
        co_khoa_nam = [k in self._cfg for k in cac_khoa_nam]
        if any(co_khoa_nam) and not all(co_khoa_nam):
            raise LoiCauHinhError("Can khai bao ca nam_bat_dau va nam_ket_thuc")
        if not any(co_khoa_nam):
            return
        try:
            nam_bat_dau = int(self._cfg["nam_bat_dau"])
            nam_ket_thuc = int(self._cfg["nam_ket_thuc"])
        except (TypeError, ValueError) as loi:
            raise LoiCauHinhError("nam_bat_dau va nam_ket_thuc phai la so nguyen") from loi
        if nam_bat_dau > nam_ket_thuc:
            raise LoiCauHinhError("nam_bat_dau khong duoc lon hon nam_ket_thuc")

    def _url_trang(self, con_tro: str) -> str:
        """Dung URL cho mot trang, theo con tro cua trang truoc ("*" cho trang dau).

        Tham so:
            con_tro: gia tri cursor cua trang can tai.

        Tra ve:
            URL day du cua trang, kem api_key neu co trong cau hinh hoac bien moi truong.
        """
        tham_so: dict[str, Any] = {
            "filter": self._cfg["filter"],
            "select": self._cfg["select"],
            "per-page": self._cfg["per_page"],
            "cursor": con_tro,
            "mailto": self._cfg["mailto"],
        }
        khoa_api = self._cfg.get("api_key") or os.environ.get("OPENALEX_API_KEY")
        if khoa_api:
            tham_so["api_key"] = khoa_api
        return self.tao_url(self._cfg["url"], tham_so)

    def thu_thap(self) -> list[Path]:
        """Tai cac trang chua co trong bo dem, dung khi het du lieu hoac het so trang.

        Tham so:
            Khong co.

        Tra ve:
            Danh sach tep bo dem theo thu tu trang.

        Ngoai le:
            LoiKetNoiApiError: khi API loi sau nhieu lan thu.
            LoiDuLieuError: khi tep bo dem hong.
        """
        cfg = self._cfg
        cac_tep: list[Path] = []
        if "nam_bat_dau" in cfg:
            cac_nam: list[int | None] = list(
                range(int(cfg["nam_bat_dau"]), int(cfg["nam_ket_thuc"]) + 1)
            )
        else:
            cac_nam = [None]
        for nam in cac_nam:
            con_tro: str | None = "*"
            for trang in range(1, cfg["so_trang_toi_da"] + 1):
                ten_tep = f"nam{nam}_trang{trang:03d}.json" if nam is not None \
                    else f"trang{trang:03d}.json"
                tep = self.thu_muc_dem / ten_tep
                if tep.exists():
                    du_lieu = TienIchTepJson.doc_json(tep)
                else:
                    du_lieu = self.goi_json(self._url_trang(con_tro), cfg["timeout_giay"])
                    self.ghi_json(tep, du_lieu)
                    LOG.info("Da tai %s", tep.name)
                    time.sleep(cfg["nghi_giua_cac_lan_goi_giay"])
                cac_tep.append(tep)
                con_tro = (du_lieu.get("meta") or {}).get("next_cursor")
                if not con_tro or not du_lieu.get("results"):
                    break
        LOG.info("OpenAlex: %d tep bo dem", len(cac_tep))
        return cac_tep


class ThuThapWorldBank(ThuThapApi):
    """Thu thap cac chi so quoc gia va bang danh sach quoc gia tu World Bank."""

    TEN_NGUON = "worldbank"
    KHOA_BAT_BUOC = ("url", "format", "per_page", "timeout_giay",
                     "nghi_giua_cac_lan_goi_giay", "khoang_nam", "thu_muc_con",
                     "tep_quoc_gia", "chi_so")

    def _url_chi_so(self, ma_chi_so: str, trang: int) -> str:
        """Dung URL cho mot trang cua mot chi so.

        Tham so:
            ma_chi_so: ma chi so World Bank, vi du "SP.POP.TOTL".
            trang: so thu tu trang, tinh tu 1.

        Tra ve:
            URL day du cua trang.
        """
        tham_so = {
            "format": self._cfg["format"],
            "date": self._cfg["khoang_nam"],
            "per_page": self._cfg["per_page"],
            "page": trang,
        }
        return self.tao_url(f"{self._cfg['url']}/all/indicator/{ma_chi_so}", tham_so)

    @staticmethod
    def so_trang(du_lieu: Any, nguon: str) -> int:
        """Lay tong so trang tu phan meta cua phan hoi World Bank.

        Tham so:
            du_lieu: phan hoi JSON da parse.
            nguon: ten tep hoac URL, dung trong thong bao loi.

        Tra ve:
            Tong so trang.

        Ngoai le:
            LoiDuLieuError: khi phan hoi khong dung khuon [meta, du_lieu].
        """
        if not isinstance(du_lieu, list) or len(du_lieu) < 2 or "pages" not in du_lieu[0]:
            raise LoiDuLieuError(f"Phan hoi World Bank khong dung khuon: {nguon}")
        return int(du_lieu[0]["pages"])

    def _tai_quoc_gia(self) -> Path:
        """Tai bang danh sach quoc gia vao data/external neu chua co.

        Tra ve:
            Duong dan tep danh sach quoc gia.
        """
        tep = Path(self._cfg["tep_quoc_gia"])
        if not tep.exists():
            url = self.tao_url(self._cfg["url"], {"format": self._cfg["format"],
                                                  "per_page": self._cfg["per_page"]})
            self.ghi_json(tep, self.goi_json(url, self._cfg["timeout_giay"]))
            LOG.info("Da tai bang quoc gia World Bank")
        return tep

    def thu_thap(self) -> list[Path]:
        """Tai moi chi so, het cac trang, va bang danh sach quoc gia.

        Tham so:
            Khong co.

        Tra ve:
            Danh sach tep bo dem cua cac chi so.

        Ngoai le:
            LoiKetNoiApiError: khi API loi sau nhieu lan thu.
            LoiDuLieuError: khi phan hoi sai khuon.
        """
        cac_tep: list[Path] = []
        for ten_chi_so, ma in self._cfg["chi_so"].items():
            trang, tong_trang = 1, 1
            while trang <= tong_trang:
                tep = self.thu_muc_dem / f"{ten_chi_so}_trang{trang:03d}.json"
                if tep.exists():
                    du_lieu = TienIchTepJson.doc_json(tep)
                else:
                    du_lieu = self.goi_json(self._url_chi_so(ma, trang),
                                            self._cfg["timeout_giay"])
                    self.ghi_json(tep, du_lieu)
                    LOG.info("Da tai %s", tep.name)
                    time.sleep(self._cfg["nghi_giua_cac_lan_goi_giay"])
                tong_trang = self.so_trang(du_lieu, tep.name)
                cac_tep.append(tep)
                trang += 1
        self._tai_quoc_gia()
        LOG.info("World Bank: %d tep bo dem", len(cac_tep))
        return cac_tep


class BoNapOpenAlex(TienIchTepJson, BoNapDuLieu):
    """Doc cac trang JSON OpenAlex trong bo dem va tach moi cong bo thanh cac
    dong (cong bo, quoc gia cua tac gia)."""

    COT = ["work_id", "publication_year", "publication_date", "cited_by_count",
           "is_oa", "oa_status", "country_code", "chuoi_dia_chi"]

    @staticmethod
    def lam_phang(cong_bo: dict[str, Any]) -> list[dict[str, Any]]:
        """Tach mot cong bo thanh cac dong, moi quoc gia cua moi tac gia mot dong.

        Tac gia khong co quoc gia van cho mot dong voi country_code la None.
        Cot chuoi_dia_chi giu nguyen raw_affiliation_strings (noi bang " | ")
        de khau lam sach suy quoc gia. Cong bo khong co tac gia nao cho mot
        dong voi ca hai cot la None. Bo dong lap va suy quoc gia thuoc khau
        lam sach.

        Tham so:
            cong_bo: mot phan tu trong khoa results cua phan hoi OpenAlex.

        Tra ve:
            Danh sach dong da lam phang.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        mo = cong_bo.get("open_access") or {}
        goc = {
            "work_id": cong_bo.get("id"),
            "publication_year": cong_bo.get("publication_year"),
            "publication_date": cong_bo.get("publication_date"),
            "cited_by_count": cong_bo.get("cited_by_count"),
            "is_oa": mo.get("is_oa"),
            "oa_status": mo.get("oa_status"),
        }
        dong: list[dict[str, Any]] = []
        for tac_gia in cong_bo.get("authorships") or []:
            tho = " | ".join(tac_gia.get("raw_affiliation_strings") or []) or None
            for ma in tac_gia.get("countries") or [None]:
                dong.append({**goc, "country_code": ma, "chuoi_dia_chi": tho})
        return dong or [{**goc, "country_code": None, "chuoi_dia_chi": None}]

    def tai(self) -> pd.DataFrame:
        """Doc moi trang trong bo dem va noi cac dong lai thanh mot bang.

        Tham so:
            Khong co.

        Tra ve:
            Bang moi dong la mot cap (cong bo, quoc gia).

        Ngoai le:
            LoiDuLieuError: khi tep thieu hoac khong co khoa results.
            DuLieuRongError: khi cac trang khong co cong bo nao.
        """
        dong: list[dict[str, Any]] = []
        so_cong_bo = 0
        cac_tep = self.liet_ke_tep(self.duong_dan_cache, "*trang*.json")
        for tep in cac_tep:
            noi_dung = self.doc_json(tep)
            ket_qua = noi_dung.get("results") if isinstance(noi_dung, dict) else None
            if ket_qua is None:
                raise LoiDuLieuError(f"Tep {tep.name} khong co khoa results")
            for cong_bo in ket_qua:
                dong.extend(self.lam_phang(cong_bo))
            so_cong_bo += len(ket_qua)
        LOG.info("OpenAlex: %d tep, %d cong bo, %d dong sau khi tach quoc gia",
                 len(cac_tep), so_cong_bo, len(dong))
        return self.thanh_bang(dong, self.COT, "openalex")


class BoNapWorldBank(TienIchTepJson, BoNapDuLieu):
    """Doc cac trang chi so World Bank trong bo dem va gop thanh mot dong
    cho moi (quoc gia, nam), moi chi so mot cot."""

    def __init__(self, duong_dan_cache: str | Path, chi_so: list[str]) -> None:
        """Khoi tao bo nap World Bank.

        Tham so:
            duong_dan_cache: thu muc chua cac tep <chi_so>_trang*.json.
            chi_so: ten cac chi so, cung la ten cot dau ra.

        Tra ve:
            None.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        super().__init__(duong_dan_cache)
        self._chi_so = list(chi_so)

    def tai(self) -> pd.DataFrame:
        """Doc cac chi so trong bo dem va gop theo (quoc gia, nam).

        Nam duoc doi tu chuoi sang so nguyen vi day la khoa ghep voi OpenAlex.
        Gia tri chi so giu nguyen, ke ca gia tri rong.

        Tham so:
            Khong co.

        Tra ve:
            Bang moi dong la mot cap (quoc gia, nam).

        Ngoai le:
            LoiDuLieuError: khi tep thieu, sai khuon hoac nam khong hop le.
            DuLieuRongError: khi cac trang khong co muc nao.
        """
        gop: dict[tuple[str | None, int], dict[str, Any]] = {}
        for ten in self._chi_so:
            for tep in self.liet_ke_tep(self.duong_dan_cache, f"{ten}_trang*.json"):
                noi_dung = self.doc_json(tep)
                if not isinstance(noi_dung, list) or len(noi_dung) < 2:
                    raise LoiDuLieuError(f"Tep {tep.name} khong dung khuon World Bank")
                for muc in noi_dung[1] or []:
                    quoc_gia = muc.get("country") or {}
                    ma = quoc_gia.get("id")
                    try:
                        nam = int(muc.get("date"))
                    except (TypeError, ValueError) as loi:
                        raise LoiDuLieuError(
                            f"Nam khong hop le trong {tep.name}: {muc.get('date')!r}") from loi
                    dong = gop.setdefault((ma, nam), {
                        "country_code": ma, "publication_year": nam,
                        "ten_quoc_gia": quoc_gia.get("value")})
                    dong[ten] = muc.get("value")

        LOG.info("World Bank: %d cap (quoc gia, nam)", len(gop))

        cot = ["country_code", "publication_year", "ten_quoc_gia", *self._chi_so]
        return self.thanh_bang(list(gop.values()), cot, "worldbank")


class BoGhepNguon:
    """Chua nhieu bo nap va ghep du lieu theo khoa chung."""

    def __init__(self, nguon: list[BoNapDuLieu], khoa_ghep: list[str]) -> None:
        """Khoi tao bo ghep tu cac bo nap va khoa ghep chung.

        Tham so:
            nguon: cac bo nap; nguon dau la bang ben trai, cac nguon sau
                lan luot duoc ghep vao.
            khoa_ghep: ten cac cot khoa dung de ghep.

        Tra ve:
            None.

        Ngoai le:
            LoiDuLieuError: khi co it hon hai nguon.
        """
        if len(nguon) < 2:
            raise LoiDuLieuError("Can it nhat hai nguon de ghep thanh mot bang")

        self._nguon = list(nguon)
        self._khoa = list(khoa_ghep)

    @classmethod
    def tu_cau_hinh(cls, cau_hinh: CauHinhDuAn, thu_muc_raw: str | Path) -> BoGhepNguon:
        """Dung bo ghep OpenAlex va World Bank tu cau hinh.

        Tham so:
            cau_hinh: doi tuong cau hinh da doc.
            thu_muc_raw: thu muc data/raw chua cac thu muc bo dem cua tung nguon.

        Tra ve:
            Bo ghep gom bo nap OpenAlex (ben trai) va bo nap World Bank (ben phai).

        Ngoai le:
            LoiCauHinhError: khi thieu nhom nguon_api hoac nap trong cau hinh.
            KeyError: khi thieu khoa thu_muc_con, chi_so hoac khoa_ghep.
        """
        goc = Path(thu_muc_raw)

        nguon_api = cau_hinh.lay("nguon_api")
        oa = nguon_api["openalex"]
        wb = nguon_api["worldbank"]

        nguon: list[BoNapDuLieu] = [
            BoNapOpenAlex(goc / oa["thu_muc_con"]),
            BoNapWorldBank(goc / wb["thu_muc_con"], list(wb["chi_so"])),
        ]
        return cls(nguon, list(cau_hinh.lay("nap")["khoa_ghep"]))

    @property
    def khoa_ghep(self) -> list[str]:
        """Cac cot khoa dung de ghep cac nguon.

        Tham so:
            Khong co.

        Tra ve:
            Ban sao danh sach ten cot khoa, sua danh sach nay khong anh huong bo ghep.

        Ngoai le:
            Khong phat ra ngoai le.
        """
        return list(self._khoa)

    def __len__(self) -> int:
        """So bo nap ben trong bo ghep."""
        return len(self._nguon)

    def __getitem__(self, vi_tri: int) -> BoNapDuLieu:
        """Lay bo nap theo vi tri (0 la nguon ben trai).

        Tham so:
            vi_tri: chi so cua bo nap trong danh sach nguon.

        Tra ve:
            Bo nap o vi tri do.

        Ngoai le:
            IndexError: khi vi_tri vuot pham vi.
        """
        return self._nguon[vi_tri]

    def nap(self) -> pd.DataFrame:
        """Nap moi nguon va ghep lan luot vao bang nguon dau.

        Tham so:
            Khong co.

        Tra ve:
            Bang hop nhat, giu so dong cua nguon dau (ghep trai).

        Ngoai le:
            ThieuCotError: khi mot bang thieu cot khoa ghep.
            LoiDuLieuError: khi khoa ghep khong duy nhat o bang ben phai,
                hoac tep bo dem thieu, hong.
            DuLieuRongError: khi mot nguon khong co dong nao.
        """
        bang = self._nguon[0].tai()

        for nguon in self._nguon[1:]:
            bang = self._ghep(bang, nguon.tai(), type(nguon).__name__)

        return bang

    def _ghep(self, trai: pd.DataFrame, phai: pd.DataFrame, ten_phai: str) -> pd.DataFrame:
        """Ghep trai voi phai bang khoa va kiem tra tinh duy nhat.

        Dung ghep trai (how="left") de giu moi dong cua bang trai, va
        validate="many_to_one" de bao loi khi khoa ben phai bi trung (neu khong
        moi dong ben trai se nhan len va so lieu bi dem lap). Cac dong khong khop
        duoc dem va ghi nhat ky, khong bi loai am tham.

        Tham so:
            trai: bang ben trai.
            phai: bang ben phai, moi khoa chi xuat hien mot lan.
            ten_phai: ten nguon ben phai, dung trong thong bao loi va nhat ky.

        Tra ve:
            Bang da ghep, cung so dong voi trai.

        Ngoai le:
            ThieuCotError: khi mot trong hai bang thieu cot khoa ghep.
            LoiDuLieuError: khi khoa ghep khong duy nhat o bang phai.
        """
        thieu = [k for k in self._khoa if k not in trai.columns or k not in phai.columns]
        if thieu:
            raise ThieuCotError(f"Thieu cot khoa ghep: {', '.join(thieu)}")

        try:
            ket_qua = trai.merge(phai, on=self._khoa, how="left",
                                 validate="many_to_one", indicator=True)
        except pd.errors.MergeError as loi:
            raise LoiDuLieuError(
                f"Khoa ghep {self._khoa} khong duy nhat o nguon {ten_phai}: {loi}") from loi

        khong_khop = ket_qua["_merge"] == "left_only"
        khong_co_ma = int(trai[self._khoa[0]].isna().sum())
        ma_la = ket_qua.loc[khong_khop, self._khoa[0]].dropna().unique()

        LOG.info("Ghep %s: trai %d dong, phai %d dong, ket qua %d dong",
                 ten_phai, len(trai), len(phai), len(ket_qua))
        LOG.info("Ghep %s: %d dong khong khop, trong do %d dong khong co %s; "
                 "%d ma khong khop, vi du %s",
                 ten_phai, int(khong_khop.sum()), khong_co_ma, self._khoa[0],
                 len(ma_la), list(ma_la[:10]))

        return ket_qua.drop(columns="_merge")


def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    """Nap cac nguon trong thu muc du lieu thanh mot bang da ghep.

    Tham so:
        duong_dan: thu muc data/raw chua bo dem cua OpenAlex va World Bank.

    Tra ve:
        Bang hop nhat, moi dong la mot cap (cong bo, quoc gia cua tac gia),
        kem cac cot ten_quoc_gia, dan_so, gdp_dau_nguoi tu World Bank.

    Ngoai le:
        LoiCauHinhError: khi cau_hinh.yaml khong ton tai hoac thieu nhom can dung.
        LoiDuLieuError: khi thieu tep bo dem, tep hong hoac khoa ghep khong duy nhat.
        DuLieuRongError: khi mot nguon khong co dong nao.
        ThieuCotError: khi mot nguon thieu cot khoa ghep.
    """
    cau_hinh = CauHinhDuAn(TEP_CAU_HINH_MAC_DINH)   # 1. doc cau_hinh.yaml
    bo_ghep = BoGhepNguon.tu_cau_hinh(cau_hinh, duong_dan)   # 2. dung bo ghep tu cau hinh
    return bo_ghep.nap()                             # 3. nap va ghep cac nguon