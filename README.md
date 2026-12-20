# Phan tich cong bo khoa hoc va truy cap mo theo quoc gia

## Cau hoi phan tich

Trong một lĩnh vực khoa học xác định qua các năm gần đây, số lượng công bố và tỷ lệ truy
cập mở phân bố như thế nào giữa các quốc gia, và mức chênh lệch giữa nhóm quốc gia dẫn đầu
với các quốc gia còn lại ra sao?

*Phạm vi nhóm chọn:* "một lĩnh vực khoa học xác định" là **Khoa học máy tính** (OpenAlex
concept `C41008148`); "các năm gần đây" là **2020–2025**.

Câu hỏi được trả lời bằng các con số trong khoá `ket_qua` của `ket_qua/tom_tat.json`:
quốc gia nhiều công bố nhất, tỷ trọng của top 10, tỷ lệ truy cập mở cao nhất/thấp nhất, và
chênh lệch tỷ lệ truy cập mở giữa top 10 và các nước còn lại.

## Nguon du lieu

| Nguồn | Loại | Nội dung | Vị trí trong kho | Giấy phép |
|---|---|---|---|---|
| [OpenAlex Works API](https://api.openalex.org/works) | REST API JSON, phân trang | Công bố: năm/ngày xuất bản, trạng thái truy cập mở, số trích dẫn, quốc gia và chuỗi địa chỉ của tác giả | `data/raw/openalex/` (600 tệp, 60.000 công bố) | CC0 |
| [World Bank Indicators API](https://api.worldbank.org/v2/country) | REST API JSON, phân trang | Dân số (`SP.POP.TOTL`) và GDP bình quân đầu người (`NY.GDP.PCAP.CD`) theo quốc gia và năm, 2020–2025 | `data/raw/worldbank/` (8 tệp, 1.596 cặp quốc gia–năm) | CC BY 4.0 |
| World Bank — danh sách quốc gia | JSON | Bảng tra mã và tên quốc gia | `data/external/worldbank_quoc_gia.json` | CC BY 4.0 |

- OpenAlex được lấy mẫu ngẫu nhiên **10.000 công bố mỗi năm** (2020–2025) với `seed = 20262`,
  100 bản ghi một trang, mỗi trang lưu thành một tệp `nam<YYYY>_trang<NNN>.json`.
- Hai nguồn được ghép theo khoá `(country_code, publication_year)`.
- Mọi URL, bộ lọc, chỉ số và tham số tải nằm trong nhóm `nguon_api` của `cau_hinh.yaml`.

## Cach chay

Cần Python **3.12 trở lên**. Chạy các lệnh từ thư mục gốc của kho.

**1. Tạo môi trường ảo và cài phụ thuộc**

Linux / macOS:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Windows (PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

**2. Đặt dữ liệu thô**

Dữ liệu thô nộp kèm trong tệp nén: chép nguyên hai thư mục `data/raw/` (gồm `openalex/` và
`worldbank/`) và `data/external/` vào thư mục gốc của kho. Khi đủ tệp trong bộ đệm, chương trình
chạy hoàn toàn không cần mạng. Nếu thiếu tệp nào, giai đoạn `nap` sẽ tải phần còn thiếu từ API
(cần Internet) và lưu vào `data/raw/`; các lần chạy sau đọc lại từ đó.

**3. Chạy toàn bộ chương trình**

```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
```

Chạy riêng từng giai đoạn (giai đoạn sau cần đầu ra của giai đoạn trước):

```bash
python chay.py --giai-doan nap         # nap va ghep -> data/interim/du_lieu_hop_nhat.csv
python chay.py --giai-doan lam-sach    # lam sach   -> data/processed/du_lieu_sach.csv
python chay.py --giai-doan phan-tich   # tong hop   -> ket_qua/tom_tat.json, ket_qua/bang/*.csv
python chay.py --giai-doan bieu-do     # bieu do    -> ket_qua/hinh/*.png
```

Mỗi giai đoạn xong in một dòng `[xong] <giai đoạn>`; chi tiết ghi vào `ket_qua/nhat_ky.log`.
Có lỗi thì chương trình in thông báo `[loi] ...` và thoát với mã khác 0.

**4. Chạy kiểm thử**

```bash
python -m pytest -q
```

Kiểm thử chỉ dùng dữ liệu mẫu trong `tests/du_lieu_mau/`, không cần mạng và không cần `data/`.

## Cau truc thu muc

```text
.
|-- README.md
|-- PHAN_CONG.md                 # bang phan cong va so commit
|-- requirements.txt             # phu thuoc, ghim phien ban
|-- cau_hinh.yaml                # moi duong dan, nguong, tham so, seed
|-- chay.py                      # diem vao duy nhat
|-- data/
|   |-- raw/                     # bo dem API (chi doc): openalex/, worldbank/
|   |-- external/                # danh sach quoc gia World Bank
|   |-- interim/                 # bang hop nhat, thong ke lam sach (sinh tu ma)
|   `-- processed/               # bang sach dung cho phan tich (sinh tu ma)
|-- src/
|   `-- openalex_analysis/
|       |-- __init__.py          # xuat 6 ham cong khai
|       |-- cau_hinh.py          # doc va kiem tra cau_hinh.yaml
|       |-- lop_co_so.py         # lop truu tuong BoNapDuLieu va cac lop ngoai le
|       |-- nap.py               # thu thap API, nap bo dem, ghep nguon
|       |-- lam_sach.py          # chuan hoa quoc gia, lam sach
|       |-- phan_tich.py         # tong hop, tra loi cau hoi
|       `-- bieu_do.py           # ve bieu do
|-- tests/
|   |-- du_lieu_mau/             # tep mau nho cho kiem thu
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   |-- test_bieu_do.py
|   `-- test_chay.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/                     # sinh tu ma
|   |-- hinh/                    # bieu do PNG
|   |-- bang/                    # bang CSV
|   |-- tom_tat.json             # so lieu chinh
|   `-- nhat_ky.log              # nhat ky lan chay gan nhat
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md       # y nghia, don vi, mien gia tri tung cot
```

## Danh sach lop

| Lớp | Tệp | Trách nhiệm |
|---|---|---|
| `CauHinhDuAn` | `cau_hinh.py` | Đọc `cau_hinh.yaml`, kiểm tra các khoá bắt buộc và cung cấp giá trị theo khoá. |
| `BoNapDuLieu` (trừu tượng) | `lop_co_so.py` | Định nghĩa giao diện chung `tai()` cho mọi bộ nạp đọc dữ liệu từ bộ đệm. |
| `LoiDuLieuError`, `ThieuCotError`, `DuLieuRongError`, `LoiCauHinhError`, `LoiKetNoiApiError` | `lop_co_so.py` | Các ngoại lệ riêng của chương trình, cùng kế thừa `LoiDuLieuError`. |
| `TienIchTepJson` | `nap.py` | Cung cấp các phương thức tĩnh đọc, liệt kê tệp JSON và đổi danh sách dòng thành bảng. |
| `ThuThapApi` (trừu tượng) | `nap.py` | Gọi REST API có thử lại khi lỗi và ghi phản hồi vào bộ đệm `data/raw/`. |
| `ThuThapOpenAlex` | `nap.py` | Tải các trang công bố OpenAlex còn thiếu về bộ đệm. |
| `ThuThapWorldBank` | `nap.py` | Tải các trang chỉ số và bảng danh sách quốc gia World Bank còn thiếu về bộ đệm. |
| `BoNapOpenAlex` | `nap.py` | Đọc bộ đệm OpenAlex và làm phẳng mỗi công bố thành các dòng (công bố, quốc gia). |
| `BoNapWorldBank` | `nap.py` | Đọc bộ đệm World Bank và gộp thành một dòng cho mỗi (quốc gia, năm). |
| `BoGhepNguon` | `nap.py` | Chứa các bộ nạp và ghép trái chúng theo khoá chung, ghi nhật ký khoá không khớp. |
| `ChuanHoaQuocGia` | `lam_sach.py` | Suy mã quốc gia ISO2 từ chuỗi địa chỉ tự do bằng bảng bí danh. |
| `BoLamSach` | `lam_sach.py` | Chạy các bước làm sạch trên bản sao của bảng và đếm số ô/dòng đã xử lý. |
| `BoPhanTichCongBo` | `phan_tich.py` | Tổng hợp theo nhóm và tính các chỉ số trả lời câu hỏi phân tích. |
| `BoVeBieuDo` | `bieu_do.py` | Tính bảng cần vẽ và lưu các biểu đồ PNG vào thư mục kết quả. |

Quan hệ giữa các lớp:

- **Kế thừa:** `BoNapOpenAlex` và `BoNapWorldBank` cài đè `BoNapDuLieu.tai()`;
  `ThuThapOpenAlex` và `ThuThapWorldBank` cài đè `ThuThapApi.thu_thap()`.
- **Quan hệ chứa:** `BoGhepNguon` nhận danh sách `BoNapDuLieu` qua `__init__`;
  `BoVeBieuDo` nhận một `BoPhanTichCongBo` qua `__init__` để tổng hợp trước khi vẽ.

Sáu hàm công khai (`nap_du_lieu`, `lam_sach`, `thong_ke_lam_sach`, `tong_hop`,
`tra_loi_cau_hoi`, `ve_bieu_do`) là lớp vỏ mỏng: tạo đối tượng của lớp tương ứng từ
`cau_hinh.yaml` rồi gọi phương thức.

## Quyet dinh lam sach du lieu

Bảng hợp nhất có 182.727 dòng (mỗi dòng một cặp công bố – quốc gia của một tác giả); sau
làm sạch còn 43.729 dòng. Số liệu dưới đây khớp với `thong_ke_lam_sach` trong
`ket_qua/tom_tat.json`.

| Khuyết tật | Cách xử lý | Lý do |
|---|---|---|
| Danh mục chưa chuẩn hoá: `country_code` thiếu nhưng chuỗi địa chỉ có tên nước viết tự do (`USA`, `U.S.A.`, `P.R. China`...) — **144 dòng** suy được mã | Tách địa chỉ theo dấu phẩy, xét từ phải sang trái, so khớp **nguyên đoạn** với tên chính thức của World Bank và bảng bí danh trong `cau_hinh.yaml` | Giữ lại được công bố thay vì bỏ. Tìm chuỗi con sẽ gây nhầm (ví dụ "Indiana" thành "India"); bảng bí danh nằm trong cấu hình nên sửa được mà không mở mã. |
| Giá trị thiếu: `country_code` vẫn thiếu sau khi suy — **55.764 dòng** bị loại | Loại dòng | Câu hỏi so sánh theo quốc gia; dòng không gán được nước không đóng góp vào phép so sánh nào. Điền một nhãn như "Unknown" sẽ tạo ra một "quốc gia" giả lọt vào bảng xếp hạng. |
| Giá trị thiếu: các cột World Bank (`ten_quoc_gia`, `dan_so`, `gdp_dau_nguoi`) ở dòng vừa suy được mã | Điền từ dòng khác cùng `(country_code, publication_year)` | Những dòng này không ghép được ở khâu nạp vì lúc đó chưa có mã; điền lại giúp phân tích GDP không bị thiếu. |
| Bản ghi trùng theo `(work_id, country_code)` — **83.234 dòng** bị loại | Giữ dòng đầu tiên | Khâu nạp tách mỗi tác giả một dòng, nên một bài có nhiều tác giả cùng nước sẽ lặp. Không bỏ thì nước có nhiều đồng tác giả bị đếm thừa; bỏ trùng theo riêng `work_id` lại làm mất các nước đồng tác giả khác. |
| Kiểu dữ liệu sai: `publication_date` là chuỗi; ngày giả dạng `YYYY-01-01` khi nguồn chỉ biết năm — **6.339 ô** | Chuyển sang kiểu ngày; ngày hỏng và ngày giả thành `NaT`, **không** loại dòng | Ngày giả chiếm tỷ lệ bất thường (kỳ vọng ~0,3% nếu ngày phân bố đều) nên không đáng tin; nhưng `publication_year` vẫn đúng nên loại cả dòng sẽ mất dữ liệu không cần thiết. |
| Mã `NA` của Namibia bị pandas đọc thành giá trị thiếu | Đọc CSV với `keep_default_na=False, na_values=[""]` | Chỉ ô rỗng mới là giá trị thiếu; giữ đúng một quốc gia có thật. |

Khoá không khớp khi ghép với World Bank được đếm và ghi vào `ket_qua/nhat_ky.log`
(9 mã như `TW`, `RE`, `GP` không có trong World Bank) chứ không bị loại âm thầm: các dòng này
vẫn được giữ, chỉ thiếu các cột World Bank.

## Ket qua chinh

Số liệu dưới đây trùng với `ket_qua/tom_tat.json` của lần chạy cuối. "Số công bố" của một
quốc gia là số công bố có ít nhất một tác giả thuộc quốc gia đó, nên một công bố nhiều nước
được tính cho mỗi nước.

| Chỉ số | Giá trị |
|---|---|
| Số dòng công bố – quốc gia sau làm sạch | 43.729 |
| Số quốc gia | 175 |
| Tỷ lệ truy cập mở chung | **63,91%** |
| Quốc gia nhiều công bố nhất | **Hoa Kỳ (US)** — 7.608 công bố |
| Tỷ trọng của top 10 quốc gia | **60,91%** |
| Tỷ lệ truy cập mở cao nhất (quốc gia từ 30 công bố trở lên) | **Indonesia (ID)** — 91,07% |
| Tỷ lệ truy cập mở thấp nhất (quốc gia từ 30 công bố trở lên) | **Oman (OM)** — 36,11% |
| Tỷ lệ truy cập mở của top 10 / các nước còn lại | 60,89% / 68,62% |
| Chênh lệch top 10 so với các nước còn lại | **−7,73 điểm %** |
| Tương quan Spearman: GDP đầu người – số công bố | 0,4825 |
| Tương quan Spearman: GDP đầu người – tỷ lệ truy cập mở | −0,3151 |
| Chênh lệch tỷ lệ truy cập mở giữa nhóm GDP có tỷ lệ cao nhất (Thấp, 76,46%) và thấp nhất (Cực thấp, 49,87%) | 26,59 điểm % |

Trả lời câu hỏi:

- Công bố tập trung mạnh: top 10 quốc gia chiếm khoảng 61%, riêng Hoa Kỳ và Trung Quốc
  (6.519) chiếm khoảng 32%.
- Nhóm dẫn đầu **không** có tỷ lệ truy cập mở cao hơn: top 10 thấp hơn các nước còn lại
  7,73 điểm %, chủ yếu do Trung Quốc (43,24%) và Ấn Độ (40,10%) có tỷ lệ thấp.
- Tỷ lệ truy cập mở chênh lệch lớn giữa các nước, từ 36,11% (Oman) tới 91,07% (Indonesia).

### Theo nhóm GDP

Quốc gia được chia thành 4 nhóm theo tứ phân vị của GDP bình quân đầu người trung bình
các năm (`ket_qua/bang/tong_hop_nhom_gdp.csv`):

| Nhóm GDP | Số quốc gia | Số công bố | Tỷ lệ truy cập mở | GDP đầu người TB (USD) |
|---|---|---|---|---|
| Cực thấp | 41 | 3.589 | 49,87% | 2.189 |
| Thấp | 40 | 5.735 | 76,46% | 4.683 |
| Trung bình | 40 | 12.008 | 55,25% | 13.611 |
| Cao | 41 | 22.071 | 67,95% | 60.729 |

Nước giàu hơn có xu hướng công bố nhiều hơn (Spearman 0,48), nhưng tỷ lệ truy cập mở không
tăng theo GDP. Hệ số tương quan chỉ mô tả mối liên hệ trong mẫu, không chứng minh quan hệ
nhân quả.

Biểu đồ trong `ket_qua/hinh/`:

| Tệp | Nội dung |
|---|---|
| `h1_so_cong_bo_theo_quoc_gia.png` | Số công bố của 10 quốc gia dẫn đầu |
| `h2_so_cong_bo_theo_nam.png` | Số công bố theo năm của 5 quốc gia dẫn đầu |
| `h3_ty_le_oa_theo_quoc_gia.png` | Tỷ lệ truy cập mở của 10 quốc gia dẫn đầu, so với mức chung |
| `h4_ty_le_oa_dan_dau_va_con_lai.png` | Tỷ lệ truy cập mở theo năm: top 10 và các nước còn lại |
| `h5_cong_bo_va_oa_theo_nhom_gdp.png` | Số công bố và tỷ lệ truy cập mở theo nhóm GDP |

Giới hạn: dữ liệu là mẫu 10.000 công bố mỗi năm chứ không phải toàn bộ; quốc gia xác định
theo cơ sở của tác giả nên một công bố được tính cho nhiều nước; 55.764 dòng không xác định
được quốc gia đã bị loại; trạng thái truy cập mở và số trích dẫn tính tại thời điểm tải dữ liệu.

## Moi truong

- Đã chạy thử: **Python 3.12.3** trên **Ubuntu 24.04.4 LTS** (Linux); nhóm cũng đã kiểm thử
  với Python 3.13.
- Thư viện chính, ghim phiên bản trong `requirements.txt`: pandas 3.1.2, NumPy 2.5.5,
  Matplotlib 3.11.2, PyYAML 6.0.4, pytest 9.2.0.
- `python chay.py --giai-doan tat-ca` hoàn tất trong khoảng 5 giây khi bộ đệm `data/raw/` đã đủ,
  không cần mạng.
