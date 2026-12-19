# Từ điển dữ liệu

Tài liệu mô tả 11 cột của bảng hợp nhất (`data/interim/du_lieu_hop_nhat.csv`) và bảng sạch (`data/processed/du_lieu_sach.csv`). Hai bảng có cùng tên cột, khác nhau ở số dòng, đơn vị của một dòng và kiểu của `publication_date`:

| | Bảng hợp nhất (interim) | Bảng sạch (processed) |
|---|---|---|
| Số dòng | 182.727 | 43.729 |
| Một dòng là | một (công bố, quốc gia) của **một tác giả** | một cặp (công bố, quốc gia) **duy nhất** |
| Số công bố khác nhau | 60.000 | 35.443 |
| Kiểu `publication_date` | chuỗi `YYYY-MM-DD` | ngày (`datetime64`), có `NaT` |

Cột "Miền giá trị" ghi kiểu, khoảng giá trị đo được trên dữ liệu của lần chạy cuối và số ô thiếu ở từng bảng. Số ô thiếu ghi theo dạng *interim / processed*.

| Cột | Ý nghĩa | Đơn vị | Miền giá trị | Khuyết tật có thể gặp |
|---|---|---|---|---|
| `work_id` | Định danh công bố trên OpenAlex. | — | Chuỗi dạng `https://openalex.org/W<số>`. Không thiếu. | Lặp lại nhiều dòng trong bảng hợp nhất vì mỗi tác giả của một công bố tạo một dòng. |
| `publication_year` | Năm xuất bản của công bố. | năm | Số nguyên, 2020–2025 (khoảng năm lọc trong `cau_hinh.yaml`). Không thiếu. | Có thể thiếu hoặc nằm ngoài khoảng năm đã lọc. |
| `publication_date` | Ngày xuất bản của công bố. | ngày | Interim: chuỗi `YYYY-MM-DD`, từ 2020-01-01 đến 2025-12-31, không thiếu. Processed: kiểu ngày, từ 2020-01-02 đến 2025-12-31; 6.339 ô `NaT` là ngày giả `YYYY-01-01`. | Lưu dạng chuỗi chứ không phải kiểu ngày; chuỗi sai định dạng; ngày giả `YYYY-01-01` do nguồn chỉ biết năm và điền mặc định. |
| `cited_by_count` | Số lần công bố được trích dẫn, tính tại thời điểm tải dữ liệu. | lượt trích dẫn | Số nguyên ≥ 0; đo được 0–7.285, trung vị 3. Không thiếu. | Thay đổi theo ngày tải; công bố mới có ít thời gian tích luỹ trích dẫn nên số thấp. |
| `is_oa` | `True` nếu công bố có ít nhất một bản đọc miễn phí. | — | Logic: `True` / `False`. Không thiếu. | Có thể thiếu; có thể mâu thuẫn với `oa_status`. |
| `oa_status` | Hình thức truy cập mở. | — | Danh mục 6 giá trị: `gold`, `diamond`, `green`, `hybrid`, `bronze`, `closed`. `closed` tương ứng `is_oa = False`, các giá trị còn lại tương ứng `is_oa = True` (dữ liệu không có dòng nào mâu thuẫn). Không thiếu. | Có thể thiếu hoặc có giá trị ngoài danh mục. |
| `country_code` | Mã quốc gia của cơ sở nơi tác giả làm việc. | — | Chuỗi 2 chữ in hoa theo ISO 3166-1 alpha-2; 175 mã. Thiếu: 55.908 / 0. | Thiếu khi OpenAlex không xác định được quốc gia; mã `NA` (Namibia) dễ bị pandas đọc nhầm thành giá trị thiếu. |
| `chuoi_dia_chi` | Chuỗi địa chỉ cơ sở gốc của tác giả, nhiều địa chỉ nối bằng `" \| "`; dùng để suy `country_code` khi thiếu. | — | Văn bản tự do. Thiếu: 52.215 / 38. | Văn bản tự do, không chuẩn hoá: tên quốc gia viết nhiều cách (`USA`, `U.S.A.`, `United States of America`), lẫn mã bưu chính, có thể thiếu hoàn toàn. |
| `ten_quoc_gia` | Tên tiếng Anh của quốc gia theo World Bank. | — | Chuỗi; 166 tên. Thiếu: 56.742 / 304. | Thiếu khi mã quốc gia không khớp với World Bank (ví dụ Đài Loan và một số vùng lãnh thổ) hoặc khi `country_code` thiếu. |
| `dan_so` | Dân số của quốc gia trong năm `publication_year`. | người | Số không âm (lưu kiểu số thực vì có ô thiếu); đo được 38.631 – 1.463.865.525. Thiếu: 56.742 / 304. | Thiếu khi không ghép được với World Bank hoặc World Bank chưa công bố số liệu năm đó. |
| `gdp_dau_nguoi` | GDP bình quân đầu người của quốc gia trong năm `publication_year`, theo giá hiện hành. | USD/người | Số thực dương; đo được 216,23 – 288.001,57. Thiếu: 56.900 / 381. | Thiếu khi không ghép được với World Bank hoặc quốc gia không có số liệu GDP năm đó. |
