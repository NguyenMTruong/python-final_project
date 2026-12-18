# Từ điển dữ liệu

Tài liệu này mô tả các cột của hai bảng do chương trình sinh ra:

| Bảng | Tệp | Sinh ra ở giai đoạn | Số dòng × số cột |
|---|---|---|---|
| Bảng hợp nhất | `data/interim/du_lieu_hop_nhat.csv` | `nap` | 167.949 × 11 |
| Bảng sạch | `data/processed/du_lieu_sach.csv` | `lam-sach` | 41.074 × 11 |

Hai bảng có cùng 11 cột. Số liệu thống kê trong tài liệu lấy từ lần chạy `python chay.py --giai-doan tat-ca` ngày 16/12/2026 trên dữ liệu thô hiện có trong `data/raw/`.

## 1. Đơn vị quan sát

**Mỗi dòng của bảng sạch là một cặp (công bố, quốc gia).** Một công bố có tác giả thuộc ba quốc gia thì xuất hiện ba dòng; công bố có nhiều tác giả cùng một quốc gia chỉ xuất hiện một dòng cho quốc gia đó. Khoá duy nhất của bảng sạch là `(work_id, country_code)`.

Bảng hợp nhất chưa qua bước bỏ trùng, nên mỗi dòng là một cặp (công bố, tác giả, quốc gia của tác giả), và một cặp (công bố, quốc gia) có thể lặp lại nhiều lần.

Vì vậy cộng số dòng theo quốc gia cho ra **số công bố có ít nhất một tác giả thuộc quốc gia đó**, không phải tổng số công bố toàn cầu: tổng theo mọi quốc gia (41.074) lớn hơn số công bố riêng biệt (20.666).

## 2. Nguồn của từng cột

| Nguồn | Tệp thô | Cột đóng góp |
|---|---|---|
| OpenAlex Works API (`api.openalex.org/works`), giấy phép CC0 | `data/raw/openalex/trang001.json` … `trang110.json` | `work_id`, `publication_year`, `publication_date`, `cited_by_count`, `is_oa`, `oa_status`, `country_code`, `chuoi_dia_chi` |
| World Bank Indicators API (`api.worldbank.org/v2`), giấy phép CC BY 4.0 | `data/raw/worldbank/dan_so_trang*.json`, `gdp_dau_nguoi_trang*.json` | `ten_quoc_gia`, `dan_so`, `gdp_dau_nguoi` |

Hai nguồn được ghép trái (left join) theo khoá `(country_code, publication_year)`, khai báo ở `cau_hinh.yaml`, mục `nap.khoa_ghep`.

## 3. Mô tả từng cột

| Cột | Kiểu | Đơn vị | Ý nghĩa | Miền giá trị (bảng sạch) | Thiếu: hợp nhất → sạch |
|---|---|---|---|---|---|
| `work_id` | chuỗi | — | Định danh công bố trên OpenAlex, dạng URL. | `https://openalex.org/W` + chữ số; 20.666 giá trị khác nhau | 0 → 0 |
| `publication_year` | số nguyên | năm | Năm xuất bản. | 2020 – 2025 | 0 → 0 |
| `publication_date` | ngày (`YYYY-MM-DD`) | ngày | Ngày xuất bản theo OpenAlex. Bảng hợp nhất lưu dạng chuỗi; khâu làm sạch chuyển sang kiểu ngày, chuỗi không đọc được thành `NaT`. | 2020-01-01 – 2025-12-23; năm luôn trùng `publication_year` | 0 → 0 |
| `cited_by_count` | số nguyên | lượt trích dẫn | Tổng số lần công bố được trích dẫn, tính tại thời điểm tải dữ liệu. | 381 – 167.599; trung vị 574 | 0 → 0 |
| `is_oa` | logic | — | `True` nếu công bố có ít nhất một bản đọc miễn phí. | `True` (35.211 dòng), `False` (5.863 dòng) | 0 → 0 |
| `oa_status` | danh mục | — | Hình thức truy cập mở theo phân loại của OpenAlex. | `green`, `gold`, `hybrid`, `diamond`, `bronze`, `closed` (xem mục 4) | 0 → 0 |
| `country_code` | danh mục | — | Mã quốc gia ISO 3166-1 alpha-2 của cơ sở nơi tác giả làm việc. Lấy từ trường `authorships[].countries` của OpenAlex; dòng thiếu mã được suy từ `chuoi_dia_chi` ở khâu làm sạch. | 159 mã, đều dài 2 ký tự, ví dụ `US`, `CN`, `GB`, `DE`, `VN` | 17.240 → 0 |
| `chuoi_dia_chi` | chuỗi tự do | — | Chuỗi địa chỉ cơ sở gốc của tác giả (`raw_affiliation_strings`). Tác giả có nhiều địa chỉ thì các chuỗi được nối bằng `" \| "`. Chỉ dùng để suy quốc gia, không dùng trong phân tích. | Văn bản tự do, ví dụ `Stanford University`, `Google Research, Mountain View, CA, USA` | 14.141 → 22 |
| `ten_quoc_gia` | chuỗi | — | Tên tiếng Anh của quốc gia theo World Bank. | 155 tên, ví dụ `United States`, `China`, `Viet Nam` | 17.890 → 297 |
| `dan_so` | số thực | người | Dân số giữa năm của quốc gia trong năm `publication_year` (chỉ số `SP.POP.TOTL`). | 36.858 – 1.463.865.525 | 17.890 → 297 |
| `gdp_dau_nguoi` | số thực | USD hiện hành / người | GDP bình quân đầu người theo giá hiện hành của năm đó (chỉ số `NY.GDP.PCAP.CD`). | 264,17 – 226.052,06 | 17.945 → 337 |

## 4. Giá trị của `oa_status`

| Giá trị | Ý nghĩa | Số dòng (bảng sạch) |
|---|---|---|
| `gold` | Đăng trên tạp chí truy cập mở hoàn toàn, có thu phí tác giả. | 8.321 |
| `diamond` | Đăng trên tạp chí truy cập mở hoàn toàn, không thu phí tác giả. | 3.921 |
| `green` | Tạp chí thu phí người đọc, nhưng có bản miễn phí trên kho lưu trữ (arXiv, kho của trường…). | 12.399 |
| `hybrid` | Tạp chí thu phí người đọc, riêng bài này được mở bằng giấy phép mở. | 7.982 |
| `bronze` | Đọc miễn phí trên trang nhà xuất bản nhưng không có giấy phép mở rõ ràng. | 2.588 |
| `closed` | Không có bản đọc miễn phí nào. | 5.863 |

`is_oa` là `False` khi và chỉ khi `oa_status` là `closed`: trên bảng sạch hai cột khớp nhau ở cả 41.074 dòng.

## 5. Lưu ý khi dùng dữ liệu

1. **Mã `NA` là Namibia, không phải giá trị thiếu.** Mọi lệnh đọc CSV phải dùng `keep_default_na=False, na_values=[""]`; nếu không, pandas đọc chuỗi `NA` thành `NaN` và 6 dòng của Namibia bị mất.
2. **Ngày xuất bản có độ chính xác không đồng đều.** 3.414 dòng có ngày `YYYY-01-01`, nhiều khả năng nguồn chỉ biết năm. Không nên phân tích theo tháng hay theo ngày; chỉ dùng `publication_year`.
3. **`cited_by_count` thay đổi theo thời điểm tải.** Chạy lại khâu gọi API vào ngày khác sẽ ra số khác; bộ đệm trong `data/raw/` giữ cố định số liệu của lần tải đã dùng.
4. **Mẫu không đại diện cho toàn bộ lĩnh vực.** OpenAlex trả kết quả theo số trích dẫn giảm dần, nên 22.000 công bố đã tải (110 trang × 200) là nhóm được trích dẫn nhiều nhất trong 23.295.917 công bố khớp bộ lọc. Đây là lý do `cited_by_count` nhỏ nhất là 381. Hệ quả: số dòng giảm mạnh theo năm (14.360 dòng năm 2020, còn 1.178 dòng năm 2025) vì công bố cũ có nhiều thời gian tích luỹ trích dẫn hơn, không phản ánh xu hướng xuất bản thật.
5. **Còn thiếu chỉ số World Bank ở một số vùng lãnh thổ.** World Bank không công bố số liệu riêng cho Đài Loan (`TW`, 291 dòng) và các vùng hải ngoại của Pháp (`GP`, `GF`, `YT`), nên ba cột `ten_quoc_gia`, `dan_so`, `gdp_dau_nguoi` để trống ở các dòng này. `gdp_dau_nguoi` còn thiếu thêm ở vài quốc gia không có số liệu GDP một số năm (`YE`, `AE`, `SY`, `CU`, `BM`). Các dòng này được giữ lại vì vẫn đóng góp vào số công bố và tỷ lệ truy cập mở; phép tính nào cần dân số hoặc GDP thì tự loại các dòng thiếu.
6. **1.334 công bố bị loại hoàn toàn khỏi bảng sạch.** Không tác giả nào của các công bố này có mã quốc gia, kể cả sau khi suy từ chuỗi địa chỉ, nên số công bố riêng biệt giảm từ 22.000 xuống 20.666.

## 6. Bảng hợp nhất khác bảng sạch ở đâu

| Bước làm sạch | Cột bị ảnh hưởng | Số dòng / ô (lần chạy ngày 16/12/2026) |
|---|---|---|
| Suy `country_code` từ `chuoi_dia_chi` bằng bảng tra tên quốc gia và bí danh (`cau_hinh.yaml`, mục `lam_sach.bi_danh_quoc_gia`) | `country_code` | 28 ô được điền (`danh_muc_chuan_hoa`) |
| Điền lại `ten_quoc_gia`, `dan_so`, `gdp_dau_nguoi` cho các dòng vừa suy được mã, lấy từ dòng khác cùng `(country_code, publication_year)` | 3 cột World Bank | theo 28 dòng trên |
| Bỏ dòng vẫn không có `country_code` | toàn dòng | 17.212 dòng (`gia_tri_thieu`) |
| Bỏ trùng theo `(work_id, country_code)`, giữ dòng đầu | toàn dòng | 109.663 dòng (`ban_ghi_trung`) |
| Chuyển `publication_date` sang kiểu ngày | `publication_date` | 0 ô hỏng (`kieu_sai`) |

Bốn con số trong ngoặc là kết quả của `thong_ke_lam_sach` và được ghi vào `ket_qua/nhat_ky.log`.
