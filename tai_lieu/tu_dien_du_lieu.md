# Từ điển dữ liệu

Tài liệu này mô tả các cột của hai bảng do chương trình sinh ra:

| Bảng | Tệp | Sinh ra ở giai đoạn | Số dòng × số cột |
|---|---|---|---|
| Bảng hợp nhất | `data/interim/du_lieu_hop_nhat.csv` | `nap` | 182.727 × 11 |
| Bảng sạch | `data/processed/du_lieu_sach.csv` | `lam-sach` | 43.729 × 11 |

Hai bảng có cùng 11 cột. Số liệu thống kê trong tài liệu lấy từ lần chạy `python chay.py --giai-doan tat-ca` ngày 18/12/2026 trên dữ liệu thô hiện có trong `data/raw/`.

## 1. Đơn vị quan sát

**Mỗi dòng của bảng sạch là một cặp (công bố, quốc gia).** Một công bố có tác giả thuộc ba quốc gia thì xuất hiện ba dòng; công bố có nhiều tác giả cùng một quốc gia chỉ xuất hiện một dòng cho quốc gia đó. Khoá duy nhất của bảng sạch là `(work_id, country_code)`.

Bảng hợp nhất chưa qua bước bỏ trùng, nên mỗi dòng là một cặp (công bố, tác giả, quốc gia của tác giả), và một cặp (công bố, quốc gia) có thể lặp lại nhiều lần.

Vì vậy cộng số dòng theo quốc gia cho ra **số công bố có ít nhất một tác giả thuộc quốc gia đó**, không phải tổng số công bố toàn cầu: tổng theo mọi quốc gia (43.729) lớn hơn số công bố riêng biệt (35.443).

## 2. Nguồn của từng cột

| Nguồn | Tệp thô | Cột đóng góp |
|---|---|---|
| OpenAlex Works API (`api.openalex.org/works`), giấy phép CC0 | `data/raw/openalex/nam2020_trang001.json` … `nam2025_trang100.json` (600 tệp) | `work_id`, `publication_year`, `publication_date`, `cited_by_count`, `is_oa`, `oa_status`, `country_code`, `chuoi_dia_chi` |
| World Bank Indicators API (`api.worldbank.org/v2`), giấy phép CC BY 4.0 | `data/raw/worldbank/dan_so_trang*.json`, `gdp_dau_nguoi_trang*.json` (8 tệp) | `ten_quoc_gia`, `dan_so`, `gdp_dau_nguoi` |

Dữ liệu OpenAlex là **mẫu ngẫu nhiên 10.000 công bố cho mỗi năm** từ 2020 đến 2025 (tham số `sample` của API, cố định bằng `seed` 20262 trong `cau_hinh.yaml`), mỗi trang 100 công bố, tổng cộng 60.000 công bố.

Hai nguồn được ghép trái (left join) theo khoá `(country_code, publication_year)`, khai báo ở `cau_hinh.yaml`, mục `nap.khoa_ghep`.

## 3. Mô tả từng cột

| Cột | Kiểu | Đơn vị | Ý nghĩa | Miền giá trị (bảng sạch) | Thiếu: hợp nhất → sạch |
|---|---|---|---|---|---|
| `work_id` | chuỗi | — | Định danh công bố trên OpenAlex, dạng URL. | `https://openalex.org/W` + chữ số; 35.443 giá trị khác nhau | 0 → 0 |
| `publication_year` | số nguyên | năm | Năm xuất bản. | 2020 – 2025 | 0 → 0 |
| `publication_date` | ngày (`YYYY-MM-DD`) | ngày | Ngày xuất bản theo OpenAlex. Bảng hợp nhất lưu dạng chuỗi; khâu làm sạch chuyển sang kiểu ngày. Chuỗi không đọc được và ngày giả `YYYY-01-01` (xem mục 5) thành `NaT`. | 2020-01-02 – 2025-12-31; năm luôn trùng `publication_year` | 0 → 6.339 |
| `cited_by_count` | số nguyên | lượt trích dẫn | Tổng số lần công bố được trích dẫn, tính tại thời điểm tải dữ liệu. | 0 – 7.285; trung vị 3; 14.015 dòng bằng 0 | 0 → 0 |
| `is_oa` | logic | — | `True` nếu công bố có ít nhất một bản đọc miễn phí. | `True` (27.947 dòng), `False` (15.782 dòng) | 0 → 0 |
| `oa_status` | danh mục | — | Hình thức truy cập mở theo phân loại của OpenAlex. | `green`, `gold`, `hybrid`, `diamond`, `bronze`, `closed` (xem mục 4) | 0 → 0 |
| `country_code` | danh mục | — | Mã quốc gia ISO 3166-1 alpha-2 của cơ sở nơi tác giả làm việc. Lấy từ trường `authorships[].countries` của OpenAlex; dòng thiếu mã được suy từ `chuoi_dia_chi` ở khâu làm sạch. | 175 mã, đều dài 2 ký tự, ví dụ `US`, `CN`, `IN`, `GB`, `VN` | 55.908 → 0 |
| `chuoi_dia_chi` | chuỗi tự do | — | Chuỗi địa chỉ cơ sở gốc của tác giả (`raw_affiliation_strings`). Tác giả có nhiều địa chỉ thì các chuỗi được nối bằng `" \| "`. Chỉ dùng để suy quốc gia, không dùng trong phân tích. | Văn bản tự do, ví dụ `Karsltad University, Grants and Innovation Office, Sweden` | 52.215 → 38 |
| `ten_quoc_gia` | chuỗi | — | Tên tiếng Anh của quốc gia theo World Bank. | 166 tên, ví dụ `United States`, `China`, `Viet Nam` | 56.742 → 304 |
| `dan_so` | số thực | người | Dân số giữa năm của quốc gia trong năm `publication_year` (chỉ số `SP.POP.TOTL`). | 38.631 – 1.463.865.525 | 56.742 → 304 |
| `gdp_dau_nguoi` | số thực | USD hiện hành / người | GDP bình quân đầu người theo giá hiện hành của năm đó (chỉ số `NY.GDP.PCAP.CD`). | 216,23 – 288.001,57 | 56.900 → 381 |

## 4. Giá trị của `oa_status`

| Giá trị | Ý nghĩa | Số dòng (bảng sạch) |
|---|---|---|
| `gold` | Đăng trên tạp chí truy cập mở hoàn toàn, có thu phí tác giả. | 6.350 |
| `diamond` | Đăng trên tạp chí truy cập mở hoàn toàn, không thu phí tác giả. | 6.411 |
| `green` | Tạp chí thu phí người đọc, nhưng có bản miễn phí trên kho lưu trữ (arXiv, kho của trường…). | 8.716 |
| `hybrid` | Tạp chí thu phí người đọc, riêng bài này được mở bằng giấy phép mở. | 4.020 |
| `bronze` | Đọc miễn phí trên trang nhà xuất bản nhưng không có giấy phép mở rõ ràng. | 2.450 |
| `closed` | Không có bản đọc miễn phí nào. | 15.782 |

`is_oa` là `False` khi và chỉ khi `oa_status` là `closed`: trên bảng sạch hai cột khớp nhau ở cả 43.729 dòng.

## 5. Lưu ý khi dùng dữ liệu

1. **Mã `NA` là Namibia, không phải giá trị thiếu.** Mọi lệnh đọc CSV phải dùng `keep_default_na=False, na_values=[""]`; nếu không, pandas đọc chuỗi `NA` thành `NaN` và 7 dòng của Namibia bị mất.
2. **Ngày `YYYY-01-01` là ngày giả.** Trên bảng hợp nhất, 34.886 dòng (19,09%) có ngày 1 tháng 1, trong khi nếu ngày phân bố đều thì mỗi ngày chỉ chiếm khoảng 0,3%: nguồn chỉ biết năm và điền mặc định. Khâu làm sạch đổi các ngày này thành `NaT` (khoá `lam_sach.ngay_khong_chinh_xac` trong `cau_hinh.yaml`), nên bảng sạch còn 6.339 ô `publication_date` thiếu (14,50%). Công bố thật sự xuất bản ngày 1/1 cũng bị đổi theo. Không nên phân tích theo tháng hay theo ngày; chỉ dùng `publication_year`.
3. **`cited_by_count` thay đổi theo thời điểm tải và theo tuổi công bố.** Chạy lại khâu gọi API vào ngày khác sẽ ra số khác; bộ đệm trong `data/raw/` giữ cố định số liệu của lần tải đã dùng. Công bố năm 2025 có ít thời gian tích luỹ trích dẫn hơn công bố năm 2020, nên không so sánh trích dẫn giữa các năm.
4. **Mẫu lấy đều theo năm, không phản ánh quy mô xuất bản thật.** Mỗi năm có đúng 10.000 công bố trong mẫu, nên số công bố tuyệt đối theo năm chỉ phản ánh cỡ mẫu và số bài bị loại ở khâu làm sạch (mục 6), không phải xu hướng xuất bản của lĩnh vực. Dữ liệu dùng được để so sánh **tỷ trọng** và **tỷ lệ truy cập mở** giữa các quốc gia trong cùng mẫu.
5. **Còn thiếu chỉ số World Bank ở một số vùng lãnh thổ.** World Bank không công bố số liệu riêng cho Đài Loan (`TW`, 290 dòng) và một số vùng lãnh thổ khác (`GP`, `GF`, `JE`, `RE`, `BQ`, `SJ`, `AX`, `YT`, tổng 14 dòng), nên ba cột `ten_quoc_gia`, `dan_so`, `gdp_dau_nguoi` để trống ở 304 dòng này. `gdp_dau_nguoi` còn thiếu thêm 77 dòng ở các quốc gia không có số liệu GDP một số năm (`AE`, `YE`, `CU`, `SY`, `LB`, `AF`, `KP`, `ER`, `NC`, `SS`). Các dòng này được giữ lại vì vẫn đóng góp vào số công bố và tỷ lệ truy cập mở; phép tính nào cần dân số hoặc GDP thì tự loại các dòng thiếu.
6. **24.557 công bố (40,93% mẫu) bị loại hoàn toàn khỏi bảng sạch.** Không tác giả nào của các công bố này có mã quốc gia, kể cả sau khi suy từ chuỗi địa chỉ, nên số công bố riêng biệt giảm từ 60.000 xuống 35.443. Phần lớn không có thông tin cơ sở nào để suy: chỉ 1.276 công bố trong số này có chuỗi địa chỉ. Nhóm bị loại có tỷ lệ truy cập mở 58,24%, thấp hơn nhóm được giữ (62,92%, tính theo công bố), và tập trung nhiều ở năm 2025 (5.237 trên 10.000 công bố của năm đó bị loại). Vì vậy tỷ lệ truy cập mở tính trên bảng sạch có thể cao hơn tỷ lệ của toàn mẫu, và năm 2025 có ít công bố hơn các năm khác.

## 6. Bảng hợp nhất khác bảng sạch ở đâu

| Bước làm sạch | Cột bị ảnh hưởng | Số dòng / ô (lần chạy ngày 18/12/2026) |
|---|---|---|
| Suy `country_code` từ `chuoi_dia_chi` bằng bảng tra tên quốc gia và bí danh (`cau_hinh.yaml`, mục `lam_sach.bi_danh_quoc_gia`) | `country_code` | 144 ô được điền, trong 3.734 dòng thiếu mã nhưng có địa chỉ (`danh_muc_chuan_hoa`) |
| Điền lại `ten_quoc_gia`, `dan_so`, `gdp_dau_nguoi` cho các dòng vừa suy được mã, lấy từ dòng khác cùng `(country_code, publication_year)` | 3 cột World Bank | theo 144 dòng trên |
| Bỏ dòng vẫn không có `country_code` | toàn dòng | 55.764 dòng (`gia_tri_thieu`) |
| Bỏ trùng theo `(work_id, country_code)`, giữ dòng đầu | toàn dòng | 83.234 dòng, thuộc 25.878 công bố (`ban_ghi_trung`) |
| Chuyển `publication_date` sang kiểu ngày; ngày không đọc được và ngày giả `YYYY-01-01` thành `NaT` | `publication_date` | 6.339 ô (0 ô không đọc được, 6.339 ô ngày giả) (`kieu_sai`) |

Bốn con số trong ngoặc là kết quả của `thong_ke_lam_sach` và được ghi vào `ket_qua/nhat_ky.log`. Kiểm tra: 182.727 − 55.764 − 83.234 = 43.729 dòng của bảng sạch.
