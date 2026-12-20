# Yêu cầu cho `BAO_CAO.pdf` và `SLIDE.pdf`

Tài liệu này tóm tắt những gì hai tệp PDF phải có, theo mục 6.2, 6.3, 6.4 và thang chấm
(mục 8) của đề `DoAn_CuoiKy-2.md`. Mỗi mục ghi rõ: đề bắt buộc gì, lấy nội dung ở đâu trong
kho, và con số nào phải dùng.

Hai tệp đặt tại `tai_lieu/BAO_CAO.pdf` và `tai_lieu/SLIDE.pdf`. Cả hai được viết bằng
LaTeX trước rồi mới biên dịch ra PDF, nên tổng cộng có **4 tệp** (xem mục 5).

---

## 0. Quy tắc chung cho cả hai tệp

1. **Số liệu phải trùng nhau ở ba nơi:** `ket_qua/tom_tat.json`, `BAO_CAO.pdf`, `SLIDE.pdf`
   (và cả mục *Ket qua chinh* của `README.md`). Lệch số bị trừ ở tiêu chí 2 (20%).
   Trước khi xuất PDF, chạy lại `python chay.py --giai-doan tat-ca` và chép số từ
   `tom_tat.json` của lần chạy cuối, không chép từ bản cũ.
2. **Biểu đồ** (bị trừ ở tiêu chí 4 nếu sai):
   - có nhãn trục, đơn vị và chú giải;
   - trục số bắt đầu khác 0 thì phải ghi rõ;
   - không dùng biểu đồ tròn cho hơn 6 nhóm;
   - không đặt hai trục tung khác đơn vị trên cùng một hình.
3. **Biểu đồ nào cũng phải phục vụ một phần của câu hỏi.** Phần diễn giải phải rút ra
   kết luận và nêu giới hạn, không chỉ đọc lại con số.
4. Dùng hình có sẵn trong `ket_qua/hinh/` (do mã sinh ra, ≥ 150 dpi), không vẽ tay lại.

### Câu hỏi phân tích (viết thống nhất ở cả hai tệp)

Chép nguyên văn câu hỏi trong bản đăng ký (trùng khoá `cau_hoi` của `cau_hinh.yaml` và
`tom_tat.json`), rồi ghi phạm vi nhóm chọn ngay bên dưới:

> Trong một lĩnh vực khoa học xác định qua các năm gần đây, số lượng công bố và tỷ lệ truy
> cập mở phân bố như thế nào giữa các quốc gia, và mức chênh lệch giữa nhóm quốc gia dẫn đầu
> với các quốc gia còn lại ra sao?
>
> *Phạm vi nhóm chọn:* "một lĩnh vực khoa học xác định" là Khoa học máy tính (OpenAlex
> concept `C41008148`); "các năm gần đây" là 2020–2025.

### Bộ số liệu chính (từ `ket_qua/tom_tat.json`, lần chạy hiện tại)

| Chỉ số | Khoá trong `tom_tat.json` | Giá trị |
|---|---|---|
| Số dòng thô (bảng hợp nhất) | `so_dong_tho` | 182.727 |
| Số dòng sau làm sạch | `so_dong_sach` | 43.729 |
| Số quốc gia | `so_quoc_gia_duy_nhat` | 175 |
| Tỷ lệ truy cập mở chung | `ty_le_truy_cap_mo_chung_pct` | 63,91% |
| Quốc gia nhiều công bố nhất | `quoc_gia_nhieu_cong_bo_nhat`, `so_cong_bo_quoc_gia_dan_dau` | Hoa Kỳ (US), 7.608 |
| Tỷ trọng top 10 quốc gia | `ty_trong_top_n_quoc_gia_pct` | 60,91% |
| OA cao nhất (nước ≥ 30 công bố) | `quoc_gia_ty_le_oa_cao_nhat`, `ty_le_oa_cao_nhat_pct` | Indonesia (ID), 91,07% |
| OA thấp nhất (nước ≥ 30 công bố) | `quoc_gia_ty_le_oa_thap_nhat`, `ty_le_oa_thap_nhat_pct` | Oman (OM), 36,11% |
| OA của top 10 / các nước còn lại | `ty_le_oa_nhom_dan_dau_pct`, `ty_le_oa_cac_nuoc_con_lai_pct` | 60,89% / 68,62% |
| Chênh lệch top 10 so với còn lại | `chenh_lech_oa_dan_dau_so_voi_con_lai_diem_pct` | −7,73 điểm % |
| Spearman GDP đầu người – số công bố | `tuong_quan_spearman_gdp_so_cong_bo` | 0,4825 |
| Spearman GDP đầu người – tỷ lệ OA | `tuong_quan_spearman_gdp_ty_le_oa` | −0,3151 |
| Chênh lệch OA giữa nhóm GDP có tỷ lệ OA cao nhất và thấp nhất | `chenh_lech_ty_le_oa_cao_thap_pct` | 26,59 điểm % |

Số liệu làm sạch (khoá `thong_ke_lam_sach`): giá trị thiếu 55.764, bản ghi trùng 83.234,
kiểu sai 6.339, danh mục chuẩn hoá 144.

---

## 1. `tai_lieu/BAO_CAO.pdf`

**Độ dài: 8–12 trang, không kể bìa và phụ lục.** Dưới 8 trang thì tiêu chí 4 rơi xuống
mức "Chưa đạt"; quá 12 trang là sai yêu cầu. Nếu dài, đưa phần phụ (bảng đầy đủ 175 nước,
toàn bộ danh sách ca kiểm thử...) xuống phụ lục.

**Bìa** (không tính trang): tên đề tài, mã lớp, nhóm 16, họ tên và MSSV bốn thành viên
(22110166, 22110101, 22110030, 22110246).

Báo cáo phải có **đủ 8 mục, đúng thứ tự**:

### Mục 1. Câu hỏi phân tích và lý do chọn (~0,5 trang)

- Viết nguyên câu hỏi như ở mục 0.
- Lý do chọn: vì sao chọn Khoa học máy tính, giai đoạn 2020–2025, vì sao quan tâm tới
  truy cập mở và sự tập trung công bố vào vài quốc gia.
- Nói rõ "nhóm dẫn đầu" là **top 10 quốc gia theo số công bố** (`top_n_quoc_gia: 10`
  trong `cau_hinh.yaml`) và "số công bố" của một nước là số bài có ít nhất một tác giả
  thuộc nước đó.

### Mục 2. Dữ liệu (~1 trang)

Bắt buộc có: **nguồn, số dòng, số cột, ý nghĩa các cột chính, giấy phép.**

| Nguồn | Nội dung | Quy mô thô | Giấy phép |
|---|---|---|---|
| OpenAlex Works API | Công bố: năm/ngày, trạng thái OA, trích dẫn, quốc gia và địa chỉ tác giả | 600 tệp, 60.000 công bố (10.000/năm, seed 20262) | CC0 |
| World Bank Indicators API | Dân số `SP.POP.TOTL`, GDP đầu người `NY.GDP.PCAP.CD`, 2020–2025 | 8 tệp, 1.596 cặp quốc gia–năm | CC BY 4.0 |
| World Bank — danh sách quốc gia | Bảng tra mã và tên quốc gia | 1 tệp JSON | CC BY 4.0 |

- Hai nguồn ghép theo khoá `(country_code, publication_year)`; bảng hợp nhất có
  **182.727 dòng** (mỗi dòng một cặp công bố – quốc gia của một tác giả).
- Số cột và ý nghĩa các cột chính: lấy từ `tai_lieu/tu_dien_du_lieu.md`.

### Mục 3. Khuyết tật của dữ liệu và cách xử lý (~1,5 trang)

Mỗi khuyết tật cần: mô tả, cách xử lý, lý do (nêu hệ quả nếu làm cách khác), **số liệu
trước và sau**. Lấy từ bảng *Quyet dinh lam sach du lieu* của `README.md`; số phải khớp
`thong_ke_lam_sach`.

| Khuyết tật | Số lượng | Cách xử lý |
|---|---|---|
| Danh mục chưa chuẩn hoá (tên nước viết tự do trong địa chỉ) | 144 dòng suy được mã | So khớp nguyên đoạn với tên World Bank và bảng bí danh |
| Giá trị thiếu `country_code` | 55.764 dòng bị loại | Loại dòng (không tạo "quốc gia giả") |
| Giá trị thiếu ở cột World Bank của dòng vừa suy mã | — | Điền từ dòng cùng `(country_code, publication_year)` |
| Bản ghi trùng `(work_id, country_code)` | 83.234 dòng bị loại | Giữ dòng đầu tiên |
| Kiểu sai / ngày giả `YYYY-01-01` ở `publication_date` | 6.339 ô | Chuyển thành `NaT`, không loại dòng |
| Mã `NA` (Namibia) bị đọc thành thiếu | — | `keep_default_na=False` |

- Kết quả tổng: **182.727 → 43.729 dòng**.
- Nêu thêm: 9 mã quốc gia (`TW`, `RE`, `GP`...) không khớp World Bank được đếm và ghi vào
  `ket_qua/nhat_ky.log`, không bị loại âm thầm.

### Mục 4. Thiết kế lớp (~1,5 trang)

- **Sơ đồ quan hệ giữa các lớp** (bắt buộc): thể hiện kế thừa và quan hệ chứa.
- **Lý do tách lớp như vậy**: mỗi lớp một trách nhiệm (lấy bảng *Danh sach lop* trong
  `README.md`).
- **Chỗ dùng kế thừa:**
  - `BoNapDuLieu` (trừu tượng) ← `BoNapOpenAlex`, `BoNapWorldBank` (cài đè `tai()`);
  - `ThuThapApi` (trừu tượng) ← `ThuThapOpenAlex`, `ThuThapWorldBank` (cài đè `thu_thap()`);
  - `LoiDuLieuError` ← `ThieuCotError`, `DuLieuRongError`, `LoiCauHinhError`,
    `LoiKetNoiApiError`.
- **Chỗ dùng quan hệ chứa:**
  - `BoGhepNguon` chứa danh sách `BoNapDuLieu`;
  - `BoVeBieuDo` chứa một `BoPhanTichCongBo`.
- Giải thích vì sao chỗ này kế thừa, chỗ kia chứa (thang chấm đòi kế thừa "hợp lý chứ không
  gượng ép").
- Có thể nhắc: sáu hàm công khai là lớp vỏ mỏng gọi các lớp trên; chỗ dùng phương thức đặc
  biệt, `@property`, phương thức tĩnh (`TienIchTepJson`).

### Mục 5. Kết quả (~3 trang)

Bắt buộc: **bảng số liệu + 3 đến 5 biểu đồ, mỗi biểu đồ kèm một đoạn diễn giải.**

- **Bảng:** bảng số liệu chính (mục 0), trích top 10 từ `ket_qua/bang/tong_hop_quoc_gia.csv`,
  và bảng nhóm GDP từ `ket_qua/bang/tong_hop_nhom_gdp.csv`.
- **Biểu đồ** (có thể dùng cả 5):

| Hình | Trả lời phần nào của câu hỏi | Ý chính để diễn giải |
|---|---|---|
| `h1_so_cong_bo_theo_quoc_gia.png` | Phân bố số công bố | Tập trung mạnh: top 10 chiếm 60,91%; Hoa Kỳ 7.608 và Trung Quốc 6.519 chiếm khoảng 32% |
| `h2_so_cong_bo_theo_nam.png` | Phân bố theo các năm | Xu hướng công bố của 5 nước dẫn đầu qua 2020–2025 |
| `h3_ty_le_oa_theo_quoc_gia.png` | Phân bố tỷ lệ OA | So với mức chung 63,91%; Trung Quốc 43,24%, Ấn Độ 40,10% thấp |
| `h4_ty_le_oa_dan_dau_va_con_lai.png` | Chênh lệch dẫn đầu và còn lại | Top 10 60,89% thấp hơn các nước còn lại 68,62%, chênh lệch −7,73 điểm % |
| `h5_cong_bo_va_oa_theo_nhom_gdp.png` | Liên hệ với mức thu nhập | Giàu hơn thì công bố nhiều hơn (Spearman 0,48) nhưng OA không tăng theo GDP (−0,32) |

- Mỗi đoạn diễn giải: một kết luận, kèm giới hạn của kết luận đó.
- Kiểm lại từng hình: nhãn trục, đơn vị (bài / %), chú giải, trục không bị cắt.

### Mục 6. Kiểm chứng (~1 trang)

- Liệt kê các tệp kiểm thử và số hàm kiểm thử: `test_nap.py` (15), `test_lam_sach.py` (16),
  `test_phan_tich.py` (17), `test_bieu_do.py` (16), `test_chay.py` (5). Tổng 69, đề yêu cầu
  ≥ 12. Đếm lại trước khi xuất PDF.
- Nêu rõ **ba ca biên bắt buộc** đã được kiểm: bảng rỗng, bảng thiếu một cột bắt buộc, cột
  toàn giá trị thiếu (dùng `pytest.raises` với đúng loại ngoại lệ).
- Nêu **kiểm thử bất biến**: `thong_ke_lam_sach` so với số tính tay trên tệp mẫu trong
  `tests/du_lieu_mau/`.
- Ghi kết quả `pytest -q` (số ca qua, không cần mạng, không cần `data/`).

### Mục 7. Giới hạn của kết quả (~0,5–1 trang)

Nêu **kết luận nào chưa đủ dữ liệu để khẳng định**, ví dụ:

- Dữ liệu là mẫu ngẫu nhiên 10.000 công bố/năm, không phải toàn bộ lĩnh vực.
- Quốc gia xác định theo cơ sở của tác giả; một bài được tính cho nhiều nước.
- 55.764 dòng không xác định được quốc gia đã bị loại, có thể lệch về một số nước.
- Trạng thái OA và số trích dẫn tính tại thời điểm tải dữ liệu.
- Cách gán concept của OpenAlex có thể chưa chính xác.
- Tương quan Spearman chỉ mô tả liên hệ trong mẫu, không chứng minh nhân quả.
- Kết luận về chênh lệch phụ thuộc vào ngưỡng top 10 và ngưỡng ≥ 30 công bố.
- Các nước như `TW` không có số liệu World Bank, nên thiếu trong phân tích GDP.

### Mục 8. Phân công và lịch sử làm việc (~0,5 trang)

- Bảng phân công khớp `PHAN_CONG.md` (MSSV, họ tên, mô-đun và lớp phụ trách, số commit).
- Tóm tắt lịch sử Git: số commit mỗi người, các mốc theo tuần, quy trình làm trên nhánh rồi
  gộp về `main`.
- Số commit trong `PHAN_CONG.md` hiện đang ghi 0: cập nhật theo `git shortlog -sn` trước khi
  đưa vào báo cáo.

---

## 2. `tai_lieu/SLIDE.pdf`

**Độ dài: 10–12 trang, kể cả bìa**, đủ cho **10 phút** thuyết trình.

**Bốn quy tắc:**

1. Trang bìa ghi rõ **thành viên nào trình bày những trang nào**; cả 4 người đều phải có phần.
2. Số trên slide **trùng với báo cáo và `tom_tat.json`**.
3. **Không chép mã nguồn vào slide.** Mã chỉ trình bày lúc chạy trực tiếp và vấn đáp.
4. Biểu đồ theo đúng quy định ở mục 0 (nhãn trục, đơn vị, chú giải).

**Bố cục bắt buộc theo từng trang:**

| Trang | Nội dung bắt buộc | Nội dung cụ thể của nhóm |
|---|---|---|
| 1 | Bìa: tên đề tài, mã lớp, số nhóm, họ tên và MSSV từng thành viên, phân công trang trình bày | Nhóm 16; 4 thành viên trong `PHAN_CONG.md` |
| 2 | Câu hỏi phân tích, **viết nguyên một câu**; đây là trang người nghe phải nhớ | Câu hỏi ở mục 0 |
| 3 | Dữ liệu: nguồn, số dòng, số cột, mốc thời gian, **kèm vài dòng đầu của bảng thô** | OpenAlex + World Bank, 2020–2025, 182.727 dòng hợp nhất; chụp 3–5 dòng bảng thô (dạng bảng, không phải mã) |
| 4 | Khuyết tật: **bảng 3–5 dòng**, mỗi dòng một khuyết tật kèm số lượng trước/sau | Chuẩn hoá danh mục 144; thiếu quốc gia 55.764; trùng 83.234; kiểu sai 6.339; 182.727 → 43.729 |
| 5 | Sơ đồ quan hệ giữa các lớp, **một hình chiếm trọn trang** | Dùng lại sơ đồ của báo cáo mục 4 |
| 6 | Chỗ dùng kế thừa và chỗ dùng quan hệ chứa, kèm lý do | `BoNapDuLieu`/`ThuThapApi` và lớp con; `BoGhepNguon`, `BoVeBieuDo` |
| 7 | Biểu đồ 1 + **một câu kết luận** | Đề xuất `h1`: top 10 chiếm 60,91% số công bố |
| 8 | Biểu đồ 2 + một câu kết luận | Đề xuất `h3`: OA dao động 36,11% (OM) – 91,07% (ID), mức chung 63,91% |
| 9 | Biểu đồ 3 + một câu kết luận | Đề xuất `h4`: top 10 có OA thấp hơn các nước còn lại 7,73 điểm % |
| 10 | Trả lời câu hỏi ở trang 2 **bằng con số cụ thể** | US 7.608 bài; top 10 = 60,91%; OA 60,89% so với 68,62% (−7,73 điểm %); khoảng OA 36,11–91,07% |
| 11 | Giới hạn: kết luận nào chưa khẳng định được, phần nào chưa làm được | Rút gọn từ báo cáo mục 7 |
| (12) | Tuỳ chọn, ví dụ trang "Cảm ơn / Hỏi đáp" | Không vượt quá 12 trang |

**Gợi ý chia lượt nói** (cần ghi trên bìa; tổng ~10 phút, mỗi người ~2,5 phút, nên khớp với
phần mã mỗi người đứng tên vì vấn đáp hỏi theo phần đó):

| Thành viên | Phần mã phụ trách | Trang gợi ý |
|---|---|---|
| 22110166 – Ngô Quốc Phương | `lop_co_so.py`, `BoGhepNguon`, `chay.py` | 1–2, 5–6 |
| 22110246 – Nguyễn Minh Trường | `nap.py`, `cau_hinh.py` | 3 |
| 22110030 – Nguyễn Đình Nhật Cường | `lam_sach.py` | 4, 11 |
| 22110101 – Trần Lâm | `phan_tich.py`, `bieu_do.py` | 7–10 |

---

## 3. Buổi bảo vệ (mục 6.4) liên quan tới slide

- Thuyết trình 10 phút: câu hỏi, dữ liệu, thiết kế lớp, kết quả; **mọi thành viên đều nói**.
  Quá giờ hoặc chia lượt lệch sẽ bị trừ ở tiêu chí 4.
- Sau slide là phần **chạy trực tiếp** (`python chay.py --giai-doan tat-ca`), rồi **vấn đáp cá
  nhân**: ai không giải thích được phần mã mình đứng tên thì phần đó không được tính.

---

## 4. Danh mục kiểm trước khi xuất PDF

**BAO_CAO.pdf**
- [ ] 8–12 trang nội dung (không kể bìa, phụ lục)
- [ ] Đủ 8 mục, đúng thứ tự
- [ ] Mục 2 có số dòng, số cột, ý nghĩa cột, giấy phép
- [ ] Mục 3 có số trước/sau cho từng khuyết tật, khớp `thong_ke_lam_sach`
- [ ] Mục 4 có sơ đồ lớp, nêu rõ kế thừa và quan hệ chứa
- [ ] Mục 5 có bảng và 3–5 biểu đồ, mỗi hình một đoạn diễn giải
- [ ] Mục 6 nêu ba ca biên và kiểm thử bất biến
- [ ] Mục 7 nêu kết luận chưa đủ dữ liệu để khẳng định
- [ ] Mục 8 khớp `PHAN_CONG.md` và lịch sử Git

**SLIDE.pdf**
- [ ] 10–12 trang kể cả bìa
- [ ] Bìa có MSSV, họ tên, mã lớp, số nhóm và phân công trang
- [ ] Trang 2 là câu hỏi viết nguyên một câu
- [ ] Trang 3 có vài dòng đầu bảng thô
- [ ] Trang 4 là bảng 3–5 khuyết tật có số trước/sau
- [ ] Trang 5 là sơ đồ lớp chiếm trọn trang
- [ ] Trang 7–9 mỗi trang một biểu đồ + một câu kết luận
- [ ] Trang 10 trả lời bằng con số
- [ ] Không có mã nguồn

**Cả hai**
- [ ] Mọi con số trùng `ket_qua/tom_tat.json` của lần chạy cuối
- [ ] Mọi biểu đồ có nhãn trục, đơn vị, chú giải; trục không bị cắt gây hiểu nhầm
- [ ] Không có biểu đồ tròn > 6 nhóm, không có hai trục tung khác đơn vị

---

## 5. Quy trình: viết LaTeX trước, biên dịch PDF sau

### 5.1 Bốn tệp cần tạo

| Tệp | Vai trò | Lớp tài liệu |
|---|---|---|
| `tai_lieu/BAO_CAO.tex` | Mã nguồn LaTeX của báo cáo | `article` |
| `tai_lieu/BAO_CAO.pdf` | Báo cáo nộp, biên dịch từ `BAO_CAO.tex` | — |
| `tai_lieu/SLIDE.tex` | Mã nguồn LaTeX của slide | `beamer` |
| `tai_lieu/SLIDE.pdf` | Slide nộp, biên dịch từ `SLIDE.tex` | — |

Thứ tự làm:

1. Viết `BAO_CAO.tex` theo mục 1, rồi biên dịch ra `BAO_CAO.pdf` và kiểm số trang
   (8–12 trang, không kể bìa và phụ lục).
2. Viết `SLIDE.tex` theo mục 2, dùng lại số liệu, hình và sơ đồ lớp của báo cáo, rồi biên
   dịch ra `SLIDE.pdf` và kiểm số trang (10–12 trang, kể cả bìa).
3. Đối chiếu số liệu trong cả hai PDF với `ket_qua/tom_tat.json` (danh mục ở mục 4).

### 5.2 Quy ước viết LaTeX

- **Trình biên dịch:** `xelatex` (đã cài qua TinyTeX). Tiếng Việt dùng `fontspec` với một
  font có đủ dấu, ví dụ `TeX Gyre Termes` cho báo cáo và `DejaVu Sans` cho slide. Không dùng
  `pdflatex` vì máy chưa có gói `vietnam.sty`.
- **Hình kết quả:** chèn trực tiếp từ `ket_qua/hinh/` bằng đường dẫn tương đối, ví dụ
  `\includegraphics[width=\linewidth]{../ket_qua/hinh/h1_so_cong_bo_theo_quoc_gia.png}`.
  Không chép hình sang chỗ khác, để chạy lại mã ra hình mới thì chỉ cần biên dịch lại.
- **Sơ đồ quan hệ giữa các lớp:** vẽ bằng TikZ ngay trong tệp `.tex`. Dùng cùng một sơ đồ cho
  báo cáo mục 4 và slide trang 5.
- **Số liệu:** gõ đúng như `ket_qua/tom_tat.json` của lần chạy cuối, viết theo kiểu Việt Nam
  (dấu phẩy thập phân, dấu chấm phân cách hàng nghìn: 63,91%; 43.729). Sau khi sửa số ở một
  tệp phải sửa cả tệp kia.
- **Slide (`beamer`):** mỗi trang là một `frame`, theo đúng bố cục ở mục 2. Không dùng
  `lstlisting`, `verbatim` hay `minted` để chèn mã nguồn.
- **Không dùng đường dẫn tuyệt đối** trong tệp `.tex` (đề cấm đường dẫn tuyệt đối trong mọi
  tệp của kho).

### 5.3 Biên dịch

Chạy từ thư mục gốc của kho:

```bash
cd tai_lieu
latexmk -xelatex BAO_CAO.tex
latexmk -xelatex SLIDE.tex
latexmk -c          # xoá tệp tạm, giữ lại PDF
cd ..
```

Chạy `latexmk` để nó tự biên dịch nhiều lần cho mục lục và tham chiếu chéo được cập nhật.

### 5.4 Tệp tạm và Git

- Commit cả 4 tệp (`.tex` và `.pdf`). Không commit tệp tạm.
- Thêm vào `.gitignore` các mẫu: `*.aux`, `*.log`, `*.toc`, `*.out`, `*.nav`, `*.snm`,
  `*.vrb`, `*.fls`, `*.fdb_latexmk`, `*.xdv`, `*.synctex.gz`.
  Lưu ý: mẫu `*.log` sẽ loại cả `ket_qua/nhat_ky.log`, nhưng `ket_qua/` vốn đã bị loại nên
  không ảnh hưởng.

### 5.5 Thông tin chưa có trong kho, phải bổ sung trước khi viết

- **Mã lớp** để ghi lên bìa báo cáo và bìa slide.
- ~~Chọn một bản câu hỏi phân tích~~ (đã chốt): dùng nguyên văn câu trong bản đăng ký
  (khoá `cau_hoi`), kèm dòng phạm vi, ở `README.md`, `tom_tat.json`, báo cáo và slide (mục 0).
- **Số commit thật của từng người**, theo `git shortlog -sn`, để cập nhật `PHAN_CONG.md` và
  mục 8 của báo cáo.
- Chạy lại `python chay.py --giai-doan tat-ca` để có `ket_qua/` mới nhất trước khi lấy số và
  hình.
