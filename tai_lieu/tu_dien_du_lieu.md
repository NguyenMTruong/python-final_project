# Từ điển dữ liệu

Tài liệu mô tả 11 cột của bảng hợp nhất (`data/interim/du_lieu_hop_nhat.csv`) và bảng sạch (`data/processed/du_lieu_sach.csv`). Hai bảng có cùng các cột.

| Cột | Ý nghĩa | Khuyết tật có thể gặp |
|---|---|---|
| `work_id` | Định danh công bố trên OpenAlex, dạng `https://openalex.org/W...`. | Lặp lại nhiều dòng trong bảng hợp nhất vì mỗi tác giả của một công bố tạo một dòng. |
| `publication_year` | Năm xuất bản của công bố. | Có thể thiếu hoặc nằm ngoài khoảng năm đã lọc. |
| `publication_date` | Ngày xuất bản của công bố (`YYYY-MM-DD`). | Lưu dạng chuỗi chứ không phải kiểu ngày; chuỗi sai định dạng; ngày giả `YYYY-01-01` do nguồn chỉ biết năm và điền mặc định. |
| `cited_by_count` | Số lần công bố được trích dẫn, tính tại thời điểm tải dữ liệu. | Thay đổi theo ngày tải; công bố mới có ít thời gian tích luỹ trích dẫn nên số thấp. |
| `is_oa` | `True` nếu công bố có ít nhất một bản đọc miễn phí. | Có thể thiếu; có thể mâu thuẫn với `oa_status`. |
| `oa_status` | Hình thức truy cập mở: `gold`, `diamond`, `green`, `hybrid`, `bronze`, `closed`. | Có thể thiếu hoặc có giá trị ngoài danh mục. |
| `country_code` | Mã quốc gia ISO 3166-1 alpha-2 của cơ sở nơi tác giả làm việc. | Thiếu khi OpenAlex không xác định được quốc gia; mã `NA` (Namibia) dễ bị pandas đọc nhầm thành giá trị thiếu. |
| `chuoi_dia_chi` | Chuỗi địa chỉ cơ sở gốc của tác giả, nhiều địa chỉ nối bằng `" \| "`; dùng để suy `country_code` khi thiếu. | Văn bản tự do, không chuẩn hoá: tên quốc gia viết nhiều cách (`USA`, `U.S.A.`, `United States of America`), lẫn mã bưu chính, có thể thiếu hoàn toàn. |
| `ten_quoc_gia` | Tên tiếng Anh của quốc gia theo World Bank. | Thiếu khi mã quốc gia không khớp với World Bank (ví dụ Đài Loan và một số vùng lãnh thổ) hoặc khi `country_code` thiếu. |
| `dan_so` | Dân số của quốc gia trong năm `publication_year` (người). | Thiếu khi không ghép được với World Bank hoặc World Bank chưa công bố số liệu năm đó. |
| `gdp_dau_nguoi` | GDP bình quân đầu người theo giá hiện hành của năm đó (USD/người). | Thiếu khi không ghép được với World Bank hoặc quốc gia không có số liệu GDP năm đó. |
