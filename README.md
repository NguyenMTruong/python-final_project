# Phân tích công bố khoa học và truy cập mở theo quốc gia

## Câu hỏi phân tích

Trong lĩnh vực được chọn trên OpenAlex, số lượng công bố và tỷ lệ truy cập mở
phân bố như thế nào giữa các quốc gia trong giai đoạn 2020–2025? Mức chênh lệch
giữa nhóm quốc gia dẫn đầu và các quốc gia còn lại ra sao?

## Nguồn dữ liệu

- **OpenAlex Works API**: công bố, năm/ngày xuất bản, trạng thái truy cập mở,
  số lượt trích dẫn và thông tin quốc gia của tác giả.
- **World Bank API**: dân số (`SP.POP.TOTL`) và GDP bình quân đầu người
  (`NY.GDP.PCAP.CD`) theo quốc gia và năm.

Dữ liệu được lưu cache trong `data/raw/`; dữ liệu quốc gia của World Bank nằm
trong `data/external/`.

## Cách chạy

Cần Python **3.12 trở lên**. Tạo môi trường ảo và cài các gói phụ thuộc:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Chạy toàn bộ pipeline từ thư mục gốc của repository:

```powershell
python chay.py --giai-doan tat-ca
```

Pipeline thực hiện lần lượt:

1. `nap`: lấy dữ liệu còn thiếu từ OpenAlex và World Bank, đọc cache và ghép dữ
   liệu vào `data/interim/du_lieu_hop_nhat.csv`.
2. `lam-sach`: chuẩn hóa dữ liệu và ghi
   `data/processed/du_lieu_sach.csv`.
3. `phan-tich`: tổng hợp theo quốc gia, ghi `ket_qua/tom_tat.json` và
   `ket_qua/bang/tong_hop_quoc_gia.csv`.
4. `bieu-do`: tạo tối đa năm biểu đồ PNG trong `ket_qua/hinh/`: số công bố theo
   quốc gia, số công bố theo năm của các quốc gia dẫn đầu, tỷ lệ truy cập mở
   theo quốc gia, tỷ lệ truy cập mở theo năm giữa nhóm dẫn đầu và các nước còn
   lại. Biểu đồ thứ năm so sánh số công bố và tỷ lệ truy cập mở theo nhóm GDP,
   chỉ được tạo khi dữ liệu đầu vào có cột GDP bình quân đầu người.

Có thể chạy riêng một công đoạn bằng cách thay `tat-ca` bằng `nap`,
`lam-sach`, `phan-tich` hoặc `bieu-do`. Các công đoạn sau cần tệp đầu ra của
công đoạn trước. Lần tải dữ liệu đầu tiên cần kết nối Internet; những trang đã
có trong cache sẽ được dùng lại.

Chạy kiểm thử:

```powershell
python -m pytest -q
```

Nhật ký chạy được ghi tại `ket_qua/nhat_ky.log`.

## Cấu trúc thư mục

```text
.
├── chay.py                         # Điểm vào và điều phối pipeline
├── cau_hinh.yaml                   # Bộ lọc, đường dẫn và tham số phân tích
├── requirements.txt                # Các gói Python cần thiết
├── src/openalex_analysis/
│   ├── nap.py                      # Thu thập, đọc cache và ghép nguồn
│   ├── lam_sach.py                 # Làm sạch dữ liệu
│   ├── phan_tich.py                # Tổng hợp và tính chỉ số
│   └── bieu_do.py                  # Vẽ biểu đồ
├── data/
│   ├── raw/                        # Cache API
│   ├── external/                   # Dữ liệu tham chiếu bên ngoài
│   ├── interim/                    # Dữ liệu đã ghép
│   └── processed/                  # Dữ liệu đã làm sạch
├── ket_qua/
│   ├── bang/                       # Bảng tổng hợp
│   ├── hinh/                       # Biểu đồ PNG
│   ├── tom_tat.json                # Các chỉ số chính
│   └── nhat_ky.log                 # Nhật ký pipeline
├── notebooks/                      # Notebook khảo sát ban đầu
└── tests/                          # Kiểm thử và dữ liệu mẫu
```

## Danh sách lọc

| Nguồn | Bộ lọc |
|---|---|
| OpenAlex | Concept `C41008148`, năm xuất bản `2020–2025` |
| World Bank | Khoảng năm `2020:2025`; chỉ số dân số và GDP bình quân đầu người |
| Phân tích | Xét Top 10 quốc gia; ngưỡng tối thiểu 30 công bố khi so sánh tỷ lệ truy cập mở |
| Biểu đồ theo năm | Hiển thị 5 quốc gia dẫn đầu |

Các tham số có thể điều chỉnh trong `cau_hinh.yaml`.

## Quyết định làm sạch dữ liệu

- Giữ mã quốc gia đã có; nếu thiếu, thử suy ra từ chuỗi địa chỉ tác giả bằng
  danh mục bí danh quốc gia trong cấu hình.
- Điền các chỉ số World Bank còn thiếu từ bản ghi cùng quốc gia và năm.
- Loại bản ghi vẫn thiếu `country_code` sau bước suy luận.
- Loại bản ghi trùng theo cặp `(work_id, country_code)`, giữ bản ghi đầu tiên.
- Chuyển ngày xuất bản không hợp lệ thành giá trị thiếu; không loại bản ghi chỉ
  vì ngày không hợp lệ.
- Xem ô trống là giá trị thiếu nhưng giữ nguyên mã quốc gia `NA` của Namibia.

## Phân tích theo nhóm GDP

Ngoài tổng hợp theo quốc gia, pipeline chia quốc gia thành tối đa 4 nhóm theo
tứ phân vị GDP bình quân đầu người: `Cuc thap`, `Thap`, `Trung binh` và `Cao`.

- Số quốc gia, số công bố, tỷ lệ truy cập mở và GDP trung bình trong từng nhóm.
- Tương quan Spearman rank giữa GDP và số công bố theo quốc gia.
- Tương quan Spearman rank giữa GDP và tỷ lệ truy cập mở theo quốc gia.

GDP của mỗi quốc gia được lấy bằng trung bình các năm có dữ liệu, rồi phân nhóm
theo quartile. Kết quả được ghi trong `ket_qua/tom_tat.json` và
`ket_qua/bang/tong_hop_nhom_gdp.csv`. Hệ số tương quan mô tả mối liên hệ trong
dữ liệu và không chứng minh GDP là nguyên nhân.

## Kết quả chính

Trong lần chạy gần nhất trên dữ liệu đã thu thập:

- 167.949 dòng được ghép; sau làm sạch còn 41.074 dòng công bố–quốc gia thuộc
  159 quốc gia.
- Tỷ lệ truy cập mở chung: **85,73%**.
- Quốc gia có nhiều công bố nhất: **Hoa Kỳ**, với 8.517 dòng công bố–quốc gia.
- Top 10 quốc gia chiếm **64,51%** tổng số dòng công bố–quốc gia.
- Trong các quốc gia đạt ngưỡng tối thiểu 30 công bố, tỷ lệ truy cập mở cao nhất
  là **Luxembourg (97,92%)** và thấp nhất là **Macau (66,67%)**.

Các con số thay đổi theo dữ liệu API/cache. Tệp `ket_qua/tom_tat.json`, bảng tổng
hợp và biểu đồ sau mỗi lần chạy là kết quả để đối chiếu.

## Môi trường

- Python **3.12+** (đã kiểm thử bằng Python 3.13).
- Các thư viện và công cụ kiểm thử được ghim phiên bản trong
  `requirements.txt`, gồm requests, pandas, NumPy, Matplotlib, PyYAML và pytest,
  cùng các gói phụ thuộc của chúng.
- Bước thu thập cần Internet khi cache chưa có đủ dữ liệu; các bước còn lại có
  thể chạy trên dữ liệu đã lưu.
