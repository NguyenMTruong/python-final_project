# Đồ án cuối kỳ

**MTH10605 — Python cho Khoa học Dữ liệu**

## Một chương trình phân tích dữ liệu hoàn chỉnh, tổ chức bằng lớp

**Hà Minh Tuấn**

Khoa Toán — Tin học, Trường Đại học Khoa học Tự nhiên, ĐHQG-HCM

Nhóm 3–4 sinh viên · Khởi động tuần 11 · Bảo vệ tuần 15

---

## Mục lục

- [1 Thông tin chung](#1-thông-tin-chung)
  - [1.1 Yêu cầu một câu](#11-yêu-cầu-một-câu)
  - [1.2 Các mốc phải đạt](#12-các-mốc-phải-đạt)
- [2 Phạm vi đồ án](#2-phạm-vi-đồ-án)
  - [2.1 Nằm trong phạm vi](#21-nằm-trong-phạm-vi)
  - [2.2 Ngoài phạm vi — không tính điểm](#22-ngoài-phạm-vi--không-tính-điểm)
- [3 Hướng đề tài](#3-hướng-đề-tài)
  - [3.1 Chuỗi thời gian từ dữ liệu quan trắc](#31-chuỗi-thời-gian-từ-dữ-liệu-quan-trắc)
  - [3.2 Giá cả và chỉ số thị trường](#32-giá-cả-và-chỉ-số-thị-trường)
  - [3.3 Số liệu hành chính theo đơn vị địa lý](#33-số-liệu-hành-chính-theo-đơn-vị-địa-lý)
  - [3.4 Nhật ký hệ thống và dữ liệu dạng văn bản có cấu trúc](#34-nhật-ký-hệ-thống-và-dữ-liệu-dạng-văn-bản-có-cấu-trúc)
  - [3.5 Dữ liệu vận tải công cộng](#35-dữ-liệu-vận-tải-công-cộng)
  - [3.6 Thư mục công bố khoa học qua REST API](#36-thư-mục-công-bố-khoa-học-qua-rest-api)
  - [3.7 Dữ liệu tiêu thụ năng lượng](#37-dữ-liệu-tiêu-thụ-năng-lượng)
  - [3.8 Đơn hàng và giao dịch thương mại](#38-đơn-hàng-và-giao-dịch-thương-mại)
  - [3.9 Dữ liệu thể thao hoặc thi đấu theo mùa](#39-dữ-liệu-thể-thao-hoặc-thi-đấu-theo-mùa)
  - [3.10 Dữ liệu mở về giao thông và tai nạn](#310-dữ-liệu-mở-về-giao-thông-và-tai-nạn)
  - [3.11 Điều kiện tối thiểu của dữ liệu](#311-điều-kiện-tối-thiểu-của-dữ-liệu)
  - [3.12 Đề tài tự đề xuất](#312-đề-tài-tự-đề-xuất)
- [4 Cấu trúc thư mục bắt buộc](#4-cấu-trúc-thư-mục-bắt-buộc)
  - [4.1 Bốn quy tắc về dữ liệu](#41-bốn-quy-tắc-về-dữ-liệu)
- [5 Yêu cầu về mã nguồn](#5-yêu-cầu-về-mã-nguồn)
  - [5.1 Thiết kế lớp](#51-thiết-kế-lớp)
  - [5.2 Giao diện công khai bắt buộc](#52-giao-diện-công-khai-bắt-buộc)
  - [5.3 Điểm vào chương trình](#53-điểm-vào-chương-trình)
  - [5.4 Tệp tổng hợp kết quả](#54-tệp-tổng-hợp-kết-quả)
  - [5.5 Kiểm thử](#55-kiểm-thử)
  - [5.6 Quy ước viết mã và tài liệu trong mã](#56-quy-ước-viết-mã-và-tài-liệu-trong-mã)
  - [5.7 Cấu hình, nhật ký và tính tái lập](#57-cấu-hình-nhật-ký-và-tính-tái-lập)
  - [5.8 Git và phân công](#58-git-và-phân-công)
- [6 Báo cáo, trình chiếu và bảo vệ](#6-báo-cáo-trình-chiếu-và-bảo-vệ)
  - [6.1 Các mục bắt buộc của README.md](#61-các-mục-bắt-buộc-của-readmemd)
  - [6.2 Báo cáo](#62-báo-cáo)
  - [6.3 Trình chiếu](#63-trình-chiếu)
  - [6.4 Buổi bảo vệ](#64-buổi-bảo-vệ)
- [7 Nộp bài](#7-nộp-bài)
- [8 Thang chấm](#8-thang-chấm)
  - [8.1 Tiêu chí 1 — Thiết kế lớp và tổ chức mã (25%)](#81-tiêu-chí-1--thiết-kế-lớp-và-tổ-chức-mã-25)
  - [8.2 Tiêu chí 2 — Tính đúng đắn và kiểm chứng (20%)](#82-tiêu-chí-2--tính-đúng-đắn-và-kiểm-chứng-20)
  - [8.3 Tiêu chí 3 — Xử lý và làm sạch dữ liệu (15%)](#83-tiêu-chí-3--xử-lý-và-làm-sạch-dữ-liệu-15)
  - [8.4 Tiêu chí 4 — Trình bày và trực quan hoá (15%)](#84-tiêu-chí-4--trình-bày-và-trực-quan-hoá-15)
  - [8.5 Tiêu chí 5 — Tính tái lập và bàn giao (10%)](#85-tiêu-chí-5--tính-tái-lập-và-bàn-giao-10)
  - [8.6 Tiêu chí 6 — Vấn đáp cá nhân (15%)](#86-tiêu-chí-6--vấn-đáp-cá-nhân-15)
  - [8.7 Tiêu chí ứng với nội dung nào của học phần](#87-tiêu-chí-ứng-với-nội-dung-nào-của-học-phần)
- [9 Liêm chính học thuật](#9-liêm-chính-học-thuật)
- [A Danh mục kiểm trước khi nộp](#a-danh-mục-kiểm-trước-khi-nộp)
- [B Chuẩn tham chiếu](#b-chuẩn-tham-chiếu)

---

## 1. Thông tin chung

| | |
|---|---|
| **Hình thức** | Nhóm 3 đến 4 sinh viên. Không làm cá nhân, không làm nhóm 2 người, không làm nhóm 5 người. |
| **Trọng số** | Chiếm 60% của cột điểm cuối kỳ, tức 30% điểm học phần. Bài thi 90 phút chiếm 40% còn lại của cột cuối kỳ. |
| **Thời gian** | Đăng ký đề tài tuần 11. Bảo vệ tuần 15. |
| **Sản phẩm** | Một kho mã nguồn chạy được, một báo cáo PDF, một tệp trình chiếu, và phần bảo vệ gồm thuyết trình 10 phút cùng vấn đáp cá nhân. |
| **Điều kiện tiên quyết** | Toàn bộ nội dung từ Bài 1 đến Bài 21, đặc biệt là Chương 2 về lớp và đối tượng, Chương 3 về NumPy — pandas — trực quan hoá, và Bài 18 về Git. |

### 1.1 Yêu cầu một câu

Chọn một câu hỏi phân tích dữ liệu trả lời được bằng số liệu, thu thập dữ liệu thô từ ít nhất hai nguồn, viết một chương trình Python có mã được tổ chức bằng lớp để đưa dữ liệu thô đó thành câu trả lời kèm biểu đồ, và bàn giao chương trình ở dạng người khác tải về chạy lại ra đúng kết quả.

### 1.2 Các mốc phải đạt

| Tuần | Phải có |
|---|---|
| 11 | Bản đăng ký đề tài một trang: câu hỏi phân tích, các nguồn dữ liệu kèm đường dẫn và giấy phép sử dụng, dự kiến danh sách lớp, phân công. Nộp để được duyệt; chưa được duyệt thì chưa bắt đầu. |
| 12 | Kho GitHub đã có cấu trúc thư mục đầy đủ như mục 4, dữ liệu thô đã nằm trong `data/raw/`, và `nap_du_lieu` đọc được toàn bộ các nguồn. |
| 13 | Khâu làm sạch chạy được, kèm ca kiểm thử. Tài liệu `tu_dien_du_lieu.md` đã mô tả đủ các cột. |
| 14 | Khâu phân tích và vẽ biểu đồ chạy được. Lệnh chạy toàn bộ sinh ra đầy đủ tệp trong `ket_qua/`. `README.md` hoàn chỉnh. |
| 15 | Bảo vệ: thuyết trình 10 phút, vấn đáp cá nhân. |

> **Hạn nộp**
>
> Toàn bộ sản phẩm nộp chậm nhất một tuần trước ngày bảo vệ của lớp. Sau hạn này kho mã không được thay đổi; mọi commit có dấu thời gian sau hạn đều không được tính. Ngày cụ thể và cách nộp có trong thông báo riêng của từng lớp.

## 2. Phạm vi đồ án

### 2.1 Nằm trong phạm vi

- Thu thập dữ liệu từ tệp (CSV, JSON, Excel, văn bản thô) và từ REST API có phân trang.
- Làm sạch: giá trị thiếu, bản ghi trùng, kiểu dữ liệu sai, chuẩn hoá danh mục, trích xuất bằng biểu thức chính quy.
- Hợp nhất nhiều nguồn: merge, concat, đối chiếu khoá, xử lý khoá không khớp.
- Biến đổi và tổng hợp dữ liệu bảng: groupby, bảng chéo, cửa sổ trượt, chỉ số theo thời gian.
- Tính toán vector hoá bằng NumPy.
- Thống kê mô tả: tổng, trung bình, trung vị, phân vị, độ lệch chuẩn, tỷ lệ, tương quan, chỉ số tăng trưởng.
- Trực quan hoá và diễn giải kết quả.
- Tổ chức mã bằng lớp, kiểm thử, quản lý phiên bản bằng Git, bàn giao dự án tái lập được.

### 2.2 Ngoài phạm vi — không tính điểm

Những nội dung dưới đây thuộc các học phần khác. Có mặt trong đồ án cũng không được tính điểm ở bất kỳ tiêu chí nào, và phần mã viết cho chúng không thay thế được các yêu cầu ở mục 5.

- Huấn luyện mô hình dự báo, phân loại hay gom cụm; đo độ chính xác của mô hình; tối ưu siêu tham số.
- Mạng nơ-ron, mô hình ngôn ngữ, thị giác máy tính, hệ khuyến nghị.
- Suy luận thống kê: kiểm định giả thuyết, khoảng tin cậy, bootstrap.
- Triển khai: Docker, dịch vụ đám mây, tích hợp liên tục.
- Giao diện người dùng, ứng dụng web, bảng điều khiển tương tác.

> **Ghi nhớ**
>
> Thư viện scikit-learn chỉ được dùng ở khâu chuẩn bị dữ liệu, với các bộ biến đổi như `SimpleImputer`, `StandardScaler`, `ColumnTransformer` và `Pipeline` — đúng phần đã học ở Bài 20. Phần fit một mô hình dự báo không thuộc phạm vi đồ án.

## 3. Hướng đề tài

Chọn một trong mười hướng dưới đây rồi thu hẹp thành một câu hỏi cụ thể, hoặc tự đề xuất đề tài theo điều kiện ở mục 3.12. Hướng nào cũng phải đạt đủ năm điều kiện dữ liệu ở mục 3.11.

### 3.1 Chuỗi thời gian từ dữ liệu quan trắc

- **Câu hỏi mẫu:** Trong năm năm gần nhất, tháng nào có số ngày vượt ngưỡng ô nhiễm cao nhất tại ba trạm quan trắc, và khoảng cách giữa trạm cao nhất với trạm thấp nhất là bao nhiêu?
- **Nguồn:** API chất lượng không khí công khai, số liệu khí tượng theo giờ, dữ liệu mực nước.
- **Phải xử lý:** chuỗi bị khuyết theo giờ, trạm ngừng hoạt động giữa kỳ, đơn vị đo khác nhau giữa các nguồn, múi giờ.

### 3.2 Giá cả và chỉ số thị trường

- **Câu hỏi mẫu:** Biến động giá của một nhóm hàng theo tháng khác nhau thế nào giữa các vùng, và nhóm hàng nào kéo chỉ số chung lên nhiều nhất?
- **Nguồn:** bảng giá công bố theo tháng, chỉ số giá tiêu dùng theo nhóm hàng, tỷ giá, giá hàng hoá.
- **Phải xử lý:** đơn vị tiền tệ và mốc gốc của chỉ số thay đổi theo năm, tên nhóm hàng đổi qua các kỳ công bố, bảng xuất từ Excel có dòng tiêu đề gộp ô.

### 3.3 Số liệu hành chính theo đơn vị địa lý

- **Câu hỏi mẫu:** Tỷ lệ giường bệnh trên một nghìn dân chênh lệch bao nhiêu lần giữa tỉnh cao nhất và thấp nhất, và thứ hạng đó thay đổi thế nào trong mười năm?
- **Nguồn:** niên giám thống kê, số liệu dân số, y tế, giáo dục theo tỉnh.
- **Phải xử lý:** tên đơn vị hành chính viết khác nhau giữa các bảng, tỉnh tách nhập trong kỳ quan sát, số liệu công bố ở hai mức đơn vị khác nhau.

### 3.4 Nhật ký hệ thống và dữ liệu dạng văn bản có cấu trúc

- **Câu hỏi mẫu:** Trong tập nhật ký truy cập, mười đường dẫn nào sinh nhiều lỗi nhất, và lỗi tập trung vào khung giờ nào?
- **Nguồn:** nhật ký máy chủ web công khai, nhật ký ứng dụng, tệp xuất từ hệ thống giám sát.
- **Phải xử lý:** mỗi dòng là một chuỗi phải tách bằng biểu thức chính quy, dòng không khớp khuôn, dấu thời gian nhiều định dạng, tệp lớn phải đọc theo khối.

### 3.5 Dữ liệu vận tải công cộng

- **Câu hỏi mẫu:** Trên một mạng tuyến xe buýt, tuyến nào có giãn cách chuyến lớn nhất trong giờ cao điểm, và bao nhiêu phần trăm điểm dừng chỉ có một tuyến đi qua?
- **Nguồn:** bộ dữ liệu GTFS công khai (gồm nhiều tệp CSV liên kết bằng khoá), thời khoá biểu công bố.
- **Phải xử lý:** sáu đến tám bảng phải ghép theo khoá, giờ vượt quá 24:00:00 trong chuẩn GTFS, khoá mồ côi giữa các bảng.

### 3.6 Thư mục công bố khoa học qua REST API

- **Câu hỏi mẫu:** Số công bố theo năm của một lĩnh vực phân bố thế nào giữa các quốc gia, và tỷ lệ công bố truy cập mở thay đổi ra sao?
- **Nguồn:** các API thư mục học thuật công khai trả về JSON có phân trang.
- **Phải xử lý:** phân trang và giới hạn tần suất gọi, JSON lồng nhiều cấp phải làm phẳng, tên cơ sở và tên quốc gia không chuẩn hoá, bản ghi trùng theo định danh.

### 3.7 Dữ liệu tiêu thụ năng lượng

- **Câu hỏi mẫu:** Hình dạng đường tiêu thụ điện theo giờ của ngày làm việc khác ngày nghỉ ở mức nào, và đỉnh tiêu thụ dịch chuyển bao nhiêu phút giữa mùa khô và mùa mưa?
- **Nguồn:** số liệu phụ tải theo giờ, dữ liệu sản lượng theo nguồn phát, số liệu tiêu thụ của toà nhà.
- **Phải xử lý:** bản ghi theo mốc 15 phút phải gộp về giờ, ngày lễ phải đánh dấu từ một bảng tra riêng, giá trị âm và giá trị bằng không do lỗi đo.

### 3.8 Đơn hàng và giao dịch thương mại

- **Câu hỏi mẫu:** Trong tập đơn hàng, nhóm khách nào đóng góp phần lớn doanh thu, và tỷ lệ đơn bị huỷ khác nhau thế nào giữa các kênh bán?
- **Nguồn:** bộ dữ liệu giao dịch bán lẻ công khai, dữ liệu đơn hàng kèm bảng sản phẩm và bảng khách hàng.
- **Phải xử lý:** đơn trả hàng mang số lượng âm, mã sản phẩm tự do do người nhập gõ, khách hàng không có định danh, cùng một đơn nằm trên nhiều dòng.

### 3.9 Dữ liệu thể thao hoặc thi đấu theo mùa

- **Câu hỏi mẫu:** Lợi thế sân nhà tính theo điểm trung bình thay đổi thế nào qua mười mùa giải, và đội nào lệch xa mức chung nhất?
- **Nguồn:** bảng kết quả từng trận theo mùa, bảng thông tin đội và cầu thủ.
- **Phải xử lý:** tên đội đổi qua các mùa, đội lên xuống hạng làm bảng không đủ dòng, tỷ số ghi ở nhiều khuôn dạng chuỗi.

### 3.10 Dữ liệu mở về giao thông và tai nạn

- **Câu hỏi mẫu:** Số vụ việc theo giờ trong tuần tập trung vào những khung nào, và mức tập trung đó khác nhau ra sao giữa các loại đường?
- **Nguồn:** dữ liệu mở về tai nạn giao thông, lưu lượng xe theo trạm đếm, dữ liệu vi phạm.
- **Phải xử lý:** toạ độ thiếu hoặc bằng không, trường mô tả tự do, mã phân loại đổi giữa các năm, bản ghi trùng do nhập hai lần.

### 3.11 Điều kiện tối thiểu của dữ liệu

Dữ liệu của đồ án phải đạt đồng thời năm điều kiện sau. Bản đăng ký đề tài phải chứng minh được từng điều.

| | |
|---|---|
| **1** | Ít nhất hai nguồn độc lập phải được hợp nhất bằng mã. Hai tệp tải về từ cùng một trang nhưng có cấu trúc khác nhau và phải ghép theo khoá thì tính là hai nguồn. |
| **2** | Ít nhất một trong hai điều kiện: có một tệp từ 5 MB trở lên, hoặc có một nguồn là REST API có phân trang. |
| **3** | Từ 20.000 dòng trở lên sau khi hợp nhất. Nếu ít hơn thì phải có từ bốn bảng trở lên cần ghép với nhau. |
| **4** | Có ít nhất ba trong bốn khuyết tật: giá trị thiếu, bản ghi trùng, kiểu dữ liệu sai, danh mục chưa chuẩn hoá. Dữ liệu đã sạch sẵn không dùng được cho đồ án này. |
| **5** | Có ít nhất một cột ngày hoặc giờ, và giấy phép sử dụng cho phép dùng cho mục đích học tập. |

> **Chú ý**
>
> Dữ liệu chứa thông tin định danh cá nhân — họ tên, số điện thoại, số căn cước, địa chỉ nhà, hồ sơ bệnh án — không được dùng, kể cả khi tải được. Dữ liệu lấy bằng cách vượt qua cơ chế chặn truy cập của trang chủ cũng không được dùng.

### 3.12 Đề tài tự đề xuất

Đề tài ngoài mười hướng trên được chấp nhận nếu bản đăng ký nêu đủ: câu hỏi phân tích phát biểu dưới dạng trả lời được bằng một con số hoặc một bảng so sánh; các nguồn dữ liệu kèm đường dẫn và giấy phép; bằng chứng đạt năm điều kiện ở mục 3.11; và một dòng cho biết công việc nào trong đề tài đòi phải thiết kế lớp chứ không chỉ gọi hàm của pandas.

## 4. Cấu trúc thư mục bắt buộc

Kho mã phải có đúng cấu trúc dưới đây. Tên thư mục và tên tệp viết đúng như vậy, không đổi, không thêm dấu tiếng Việt. Phần duy nhất được tự đặt tên là `ten_goi` — tên gói mã nguồn của nhóm, viết chữ thường không dấu, nối bằng dấu gạch dưới.

**Cấu trúc kho mã**

```text
nhom07_gia_thue_can_ho/
|-- README.md                  # ban mo ta du an, cac muc bat buoc o muc 6.1
|-- PHAN_CONG.md               # bang phan cong va so commit tung thanh vien
|-- requirements.txt           # phu thuoc, ghim phien ban chinh xac
|-- cau_hinh.yaml              # moi duong dan va tham so, khong ghi trong ma
|-- chay.py                    # diem vao duy nhat cua chuong trinh
|-- .gitignore
|-- data/
|   |-- raw/                   # du lieu goc, CHI DOC, khong bao gio sua
|   |-- external/              # bang tra cuu lay tu nguon ngoai
|   |-- interim/               # du lieu trung gian, sinh ra tu ma
|   `-- processed/             # du lieu sach, dung cho khau phan tich
|-- src/
|   `-- ten_goi/
|        |-- __init__.py       # xuat sau ham cong khai o muc 5.2
|        |-- cau_hinh.py       # doc cau_hinh.yaml, kiem tra gia tri
|        |-- lop_co_so.py      # lop truu tuong va lop dung chung
|        |-- nap.py            # lop va ham nap du lieu
|        |-- lam_sach.py       # lop va ham lam sach
|        |-- phan_tich.py      # lop va ham tong hop, tra loi cau hoi
|        `-- bieu_do.py        # lop va ham ve bieu do
|-- tests/
|   |-- du_lieu_mau/           # tep nho dung cho kiem thu, duoi 100 KB
|   |-- test_nap.py
|   |-- test_lam_sach.py
|   |-- test_phan_tich.py
|   `-- test_bieu_do.py
|-- notebooks/
|   `-- 1.0-khao-sat-ban-dau.ipynb
|-- ket_qua/
|   |-- hinh/                  # bieu do xuat ra, dinh dang png
|   |-- bang/                  # bang ket qua, dinh dang csv
|   |-- tom_tat.json           # cac so lieu chinh, khuon o muc 5.4
|   `-- nhat_ky.log            # nhat ky lan chay gan nhat
`-- tai_lieu/
    |-- BAO_CAO.pdf
    |-- SLIDE.pdf
    `-- tu_dien_du_lieu.md     # y nghia, don vi, mien gia tri tung cot
```

### 4.1 Bốn quy tắc về dữ liệu

1. **`data/raw/` chỉ đọc.** Không có dòng mã nào được ghi vào thư mục này. Sửa tệp thô bằng tay — kể cả mở bằng Excel rồi lưu lại — làm mất khả năng chạy lại.
2. **Dữ liệu chảy một chiều.** `raw` và `external` đi vào, `interim` giữ kết quả trung gian của các bước chạy lâu, `processed` là dữ liệu cuối dùng cho phân tích. Không có đường đi ngược lại.
3. **Mọi tệp trong `interim`, `processed` và `ket_qua` đều sinh ra từ mã.** Xoá sạch ba thư mục này rồi chạy lại một lệnh phải tạo lại được toàn bộ.
4. **`.gitignore` phải loại `data/`, `.venv/`, `__pycache__/` và `ket_qua/`.** Kho mã trên GitHub không được vượt 50 MB. Dữ liệu thô nộp kèm theo cách ở mục 7.

## 5. Yêu cầu về mã nguồn

### 5.1 Thiết kế lớp

- Từ bốn lớp trở lên, mỗi lớp có một trách nhiệm phát biểu được trong một câu. Lớp làm nhiều việc không liên quan bị tính là một lớp.
- Có một lớp trừu tượng dùng `abc.ABC` với ít nhất một phương thức `@abstractmethod`, và từ hai lớp con trở lên cài đè phương thức đó. Chỗ tự nhiên nhất là khâu nạp dữ liệu: mỗi loại nguồn một lớp con, cùng một giao diện.
- Có ít nhất hai phương thức đặc biệt được cài đè có mục đích, ví dụ `__repr__`, `__len__`, `__eq__`, `__getitem__`. Cài đè cho đủ số lượng mà không dùng tới thì không tính.
- Có ít nhất một quan hệ chứa: một lớp nhận đối tượng của lớp khác qua `__init__` và dùng nó.
- Có ít nhất một `@staticmethod` hoặc `@classmethod`, và ít nhất một `@property`.
- Giao diện công khai của mỗi lớp phải hiểu được mà không cần đọc thân phương thức: tên phương thức nói đúng việc nó làm, tham số có chú thích kiểu.
- Mọi ngoại lệ do chương trình chủ động phát ra phải thuộc một lớp ngoại lệ do nhóm tự định nghĩa, kế thừa từ `Exception`.

> **Chú ý**
>
> Một tệp `.py` dài 500 dòng chứa toàn hàm rời rạc, thêm một lớp bọc ở ngoài cho đủ yêu cầu, là lỗi bị trừ nặng nhất ở tiêu chí thiết kế lớp. Bảng danh sách lớp trong `README.md` phải khớp với mã thật.

### 5.2 Giao diện công khai bắt buộc

Gói `ten_goi` phải xuất ra đúng sáu hàm dưới đây, với đúng tên, đúng thứ tự tham số và đúng kiểu trả về. Sáu hàm này là lớp vỏ mỏng: thân hàm tạo đối tượng của lớp tương ứng rồi gọi phương thức, không chứa logic xử lý.

**src/ten_goi/\_\_init\_\_.py**

```python
from .nap import nap_du_lieu
from .lam_sach import lam_sach, thong_ke_lam_sach
from .phan_tich import tong_hop, tra_loi_cau_hoi
from .bieu_do import ve_bieu_do

__all__ = ["nap_du_lieu", "lam_sach", "thong_ke_lam_sach",
           "tong_hop", "tra_loi_cau_hoi", "ve_bieu_do"]
```

**Chữ ký bắt buộc**

```python
def nap_du_lieu(duong_dan: str | Path) -> pd.DataFrame:
    ...

def lam_sach(df: pd.DataFrame) -> pd.DataFrame:
    ...

def thong_ke_lam_sach(truoc: pd.DataFrame, sau: pd.DataFrame) -> dict[str, int]:
    ...

def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    ...

def tra_loi_cau_hoi(df: pd.DataFrame) -> dict[str, object]:
    ...

def ve_bieu_do(df: pd.DataFrame, thu_muc_ra: str | Path) -> list[Path]:
    ...
```

Bốn điều kiện đi kèm:

1. Các hàm này sẽ được chạy với dữ liệu khác dữ liệu nhóm nộp nhưng cùng lược đồ cột. Mọi giá trị riêng của bộ dữ liệu — tên tệp, số dòng, mốc thời gian, ngưỡng — phải lấy từ `cau_hinh.yaml` hoặc từ chính dữ liệu, không viết cố định trong thân hàm.
2. `nap_du_lieu` và `lam_sach` không được ghi tệp. Chỉ `ve_bieu_do` được ghi, và chỉ ghi vào `thu_muc_ra`.
3. `lam_sach` không được sửa `df` truyền vào. Gọi `lam_sach(df)` hai lần trên cùng một `df` phải cho hai kết quả bằng nhau.
4. `thong_ke_lam_sach` trả về từ điển có đúng bốn khoá `"gia_tri_thieu"`, `"ban_ghi_trung"`, `"kieu_sai"`, `"danh_muc_chuan_hoa"`, mỗi khoá ứng với một số nguyên là số ô hoặc số dòng đã xử lý.

### 5.3 Điểm vào chương trình

`chay.py` là cách duy nhất để chạy chương trình. Nó dùng `argparse` và nhận đúng các tham số sau:

**Cách gọi**

```bash
python chay.py --giai-doan tat-ca --cau-hinh cau_hinh.yaml
python chay.py --giai-doan nap
python chay.py --giai-doan lam-sach
python chay.py --giai-doan phan-tich
python chay.py --giai-doan bieu-do
```

- `--giai-doan` nhận một trong năm giá trị `nap`, `lam-sach`, `phan-tich`, `bieu-do`, `tat-ca`. Giá trị khác thì thoát với mã khác 0.
- `--cau-hinh` mặc định là `cau_hinh.yaml` ở thư mục gốc.
- Mỗi giai đoạn hoàn tất thì in ra màn hình đúng một dòng dạng `[xong] nap`, và ghi chi tiết vào `ket_qua/nhat_ky.log` bằng `logging`.
- Chạy thành công thì thoát với mã 0. Có lỗi thì in thông báo nói rõ tệp nào, cột nào, rồi thoát với mã khác 0. Không được để ngoại lệ tràn ra màn hình dưới dạng truy vết.
- `--giai-doan tat-ca` chạy trên máy chỉ có `data/raw/`, `data/external/` và kho mã, sau khi cài `requirements.txt`, không cần kết nối mạng, và hoàn thành trong 5 phút. Khâu gọi API phải có bộ đệm: dữ liệu tải về nằm trong `data/raw/`, lần chạy sau đọc từ đó.
- Mọi đường dẫn trong mã là đường dẫn tương đối tính từ thư mục gốc kho. Không có đường dẫn kiểu `D:\...` hay `/home/...` trong bất kỳ tệp nào.

### 5.4 Tệp tổng hợp kết quả

Chạy xong, `ket_qua/tom_tat.json` phải tồn tại, mã hoá UTF-8, và có đúng các khoá ở cấp ngoài cùng như sau.

**ket_qua/tom_tat.json — ví dụ**

```json
{
    "nhom": "07",
    "thanh_vien": ["23110001", "23110002", "23110003", "23110004"],
    "cau_hoi": "Gia thue can ho mot phong ngu chenh nhau bao nhieu giua cac quan?",
    "nguon_du_lieu": [
        {"ten": "tin dang 2024", "loai": "csv", "duong_dan": "data/raw/tin_dang.csv"},
        {"ten": "dan so phuong", "loai": "json", "duong_dan": "data/raw/dan_so.json"}
    ],
    "so_dong_tho": 48213,
    "so_dong_sach": 47008,
    "thong_ke_lam_sach": {
        "gia_tri_thieu": 1312,
        "ban_ghi_trung": 205,
        "kieu_sai": 884,
        "danh_muc_chuan_hoa": 17
    },
    "ket_qua": {
        "quan_cao_nhat": "Quan 1",
        "gia_trung_vi_cao_nhat": 11500000,
        "quan_thap_nhat": "Binh Chanh",
        "gia_trung_vi_thap_nhat": 4200000,
        "ty_so_cao_tren_thap": 2.74
    },
    "hinh": ["ket_qua/hinh/h1_phan_bo_gia.png",
             "ket_qua/hinh/h2_gia_theo_quan.png"],
    "bang": ["ket_qua/bang/b1_tong_hop_theo_quan.csv"],
    "seed": 20262,
    "phien_ban_python": "3.11.9",
    "thoi_gian_chay_giay": 41.6
}
```

Khoá `"ket_qua"` là từ điển do nhóm tự đặt khoá: mỗi khoá là một con số hoặc một chuỗi trả lời cho một phần của câu hỏi phân tích, từ ba khoá trở lên. Các con số trong `"ket_qua"` phải trùng với con số viết trong báo cáo và trình chiếu.

### 5.5 Kiểm thử

- Dùng `pytest`. Lệnh `pytest -q` chạy từ thư mục gốc phải qua hết, không cần mạng và không cần tệp nào trong `data/`. Dữ liệu cho kiểm thử nằm trong `tests/du_lieu_mau/`, mỗi tệp dưới 100 KB.
- Mỗi hàm trong sáu hàm công khai ở mục 5.2 có ít nhất hai hàm kiểm thử: một cho trường hợp thường, một cho ca biên. Tổng cộng từ mười hai hàm kiểm thử trở lên.
- Tên hàm kiểm thử theo khuôn `test_<tên hàm>_<tình huống>`, ví dụ `test_lam_sach_bang_rong`.
- Phải có kiểm thử cho ba ca biên sau: bảng rỗng, bảng thiếu một cột bắt buộc, cột toàn giá trị thiếu. Dùng `pytest.raises` để kiểm rằng ngoại lệ đúng loại được phát ra.
- Phải có một kiểm thử bất biến: so sánh `thong_ke_lam_sach` với số liệu tính tay trên một tệp mẫu nhỏ đã biết trước đáp số.

### 5.6 Quy ước viết mã và tài liệu trong mã

- Theo PEP 8: tên lớp `CamelCase`, tên hàm và biến `chu_thuong_gach_duoi`, dòng không quá 100 ký tự, bốn khoảng trắng cho một cấp thụt lề.
- Tên định danh viết không dấu, tiếng Việt hoặc tiếng Anh nhưng thống nhất trong cả kho.
- Mọi lớp, mọi phương thức công khai và cả sáu hàm ở mục 5.2 đều có docstring theo đúng khuôn dưới đây.
- Mọi hàm công khai có chú thích kiểu cho tham số và giá trị trả về.
- Không có mã chạy ở mức mô-đun ngoài phần `if __name__ == "__main__":`. Nhập một mô-đun không được gây tác dụng phụ nào.
- Không còn mã chết: hàm không ai gọi, biến gán rồi không dùng, khối `except` rỗng, lệnh `print` dùng để dò lỗi.

**Khuôn docstring bắt buộc**

```python
def tong_hop(df: pd.DataFrame, theo: list[str]) -> pd.DataFrame:
    """Tong hop so lieu theo cac cot duoc chi dinh.

    Tham so:
        df: bang du lieu da lam sach.
        theo: danh sach ten cot dung de nhom.

    Tra ve:
        Bang moi, moi dong la mot nhom, kem cac cot thong ke mo ta.

    Ngoai le:
        ThieuCotError: khi mot ten cot trong `theo` khong co trong df.
    """
```

### 5.7 Cấu hình, nhật ký và tính tái lập

- `cau_hinh.yaml` chứa toàn bộ đường dẫn, ngưỡng, danh sách cột, quy tắc chuẩn hoá danh mục và giá trị seed. Thay một ngưỡng phải sửa được ở tệp này mà không mở tệp `.py` nào.
- seed cố định và được dùng ở mọi chỗ có yếu tố ngẫu nhiên. Chạy hai lần ra hai bộ kết quả giống nhau từng con số.
- `requirements.txt` ghim phiên bản chính xác bằng dấu `==`, sinh ra bằng `pip freeze` trong môi trường ảo của dự án. Không được ghi tên thư viện không dùng tới.
- Nhật ký ghi bằng `logging`, không bằng `print`: mỗi giai đoạn ghi thời điểm bắt đầu, số dòng vào, số dòng ra, số dòng bị loại và lý do.
- Biểu đồ xuất ra tệp `.png` trong `ket_qua/hinh/` ở độ phân giải từ 150 dpi, không dùng `plt.show()` trong mã chạy chính.

### 5.8 Git và phân công

- Kho dùng Git từ tuần 11, đặt trên GitHub ở chế độ riêng tư, chia sẻ quyền đọc cho giảng viên hướng dẫn.
- Mỗi thành viên có từ mười commit trở lên, rải đều trong bốn tuần. Một commit duy nhất chứa toàn bộ đồ án, hoặc toàn bộ commit đứng tên một người, bị trừ ở tiêu chí tái lập và bàn giao.
- Thông điệp commit nói việc đã làm, ví dụ `Them lop NapCsv va kiem thu cho cot ngay`. Thông điệp dạng `update`, `fix`, `commit lan 3` không đạt.
- Làm việc trên nhánh rồi gộp về nhánh chính, theo quy trình đã học ở Bài 18.
- `PHAN_CONG.md` chứa đúng một bảng bốn cột: MSSV, họ tên, các mô-đun và lớp phụ trách, số commit. Nội dung bảng phải khớp lịch sử Git.

## 6. Báo cáo, trình chiếu và bảo vệ

### 6.1 Các mục bắt buộc của README.md

`README.md` phải có đúng tám tiêu đề cấp hai sau, viết đúng chữ, đúng thứ tự:

**README.md**

```markdown
# <Ten de tai>
## Cau hoi phan tich
## Nguon du lieu
## Cach chay
## Cau truc thu muc
## Danh sach lop
## Quyet dinh lam sach du lieu
## Ket qua chinh
## Moi truong
```

- **Cach chay:** dãy lệnh sao chép dán được, từ tạo môi trường ảo tới lệnh chạy toàn bộ, kèm nơi lấy dữ liệu thô về đặt vào `data/raw/`.
- **Danh sach lop:** bảng ba cột — tên lớp, tệp chứa nó, trách nhiệm trong một câu.
- **Quyet dinh lam sach du lieu:** bảng ba cột — khuyết tật gặp phải, cách xử lý, lý do chọn cách đó.
- **Ket qua chinh:** các con số trả lời câu hỏi, trùng với `ket_qua/tom_tat.json`.
- **Moi truong:** phiên bản Python và hệ điều hành đã chạy thử.

### 6.2 Báo cáo

Tệp `tai_lieu/BAO_CAO.pdf`, từ 8 đến 12 trang không kể bìa và phụ lục, gồm các mục:

1. Câu hỏi phân tích và lý do chọn.
2. Dữ liệu: nguồn, số dòng, số cột, ý nghĩa các cột chính, giấy phép.
3. Khuyết tật của dữ liệu và cách xử lý từng khuyết tật, kèm số liệu trước và sau.
4. Thiết kế lớp: sơ đồ quan hệ giữa các lớp, lý do tách lớp như vậy, chỗ dùng kế thừa và chỗ dùng quan hệ chứa.
5. Kết quả: bảng số liệu và từ ba đến năm biểu đồ, mỗi biểu đồ kèm một đoạn diễn giải.
6. Kiểm chứng: các ca kiểm thử đã viết, ca biên nào được xử lý.
7. Giới hạn của kết quả: kết luận nào chưa đủ dữ liệu để khẳng định.
8. Phân công và lịch sử làm việc.

> **Chú ý**
>
> Biểu đồ phải có nhãn trục, đơn vị và chú giải. Trục số bắt đầu từ giá trị khác không mà không ghi rõ, biểu đồ tròn cho hơn sáu nhóm, hai trục tung khác đơn vị trên cùng một hình — đều bị trừ ở tiêu chí trình bày.

### 6.3 Trình chiếu

Tệp `tai_lieu/SLIDE.pdf`, từ 10 đến 12 trang kể cả bìa, vừa đủ cho bài thuyết trình 10 phút ở mục 6.4. Bố cục:

| Trang | Nội dung |
|---|---|
| 1 | Bìa: tên đề tài, mã lớp, số nhóm, họ tên và MSSV từng thành viên. |
| 2 | Câu hỏi phân tích, viết nguyên một câu. Đây là trang người nghe phải nhớ được sau buổi bảo vệ. |
| 3 | Dữ liệu: nguồn, số dòng, số cột, mốc thời gian. Kèm vài dòng đầu của bảng thô để thấy dữ liệu thật trông ra sao. |
| 4 | Khuyết tật của dữ liệu: bảng ba đến năm dòng, mỗi dòng một khuyết tật kèm số lượng trước và sau khi xử lý. |
| 5 | Sơ đồ quan hệ giữa các lớp, một hình chiếm trọn trang. |
| 6 | Chỗ dùng kế thừa và chỗ dùng quan hệ chứa, kèm lý do chọn như vậy. |
| 7–9 | Ba biểu đồ kết quả, mỗi trang một biểu đồ và một câu kết luận rút ra từ biểu đồ đó. |
| 10 | Trả lời câu hỏi ở trang 2 bằng các con số cụ thể. |
| 11 | Giới hạn của kết quả: kết luận nào chưa đủ dữ liệu để khẳng định, phần nào chưa làm được. |

Bốn quy tắc:

- Trang bìa ghi rõ thành viên nào trình bày những trang nào. Mọi thành viên đều phải có phần của mình.
- Các con số trên trình chiếu phải trùng với báo cáo và trùng với `ket_qua/tom_tat.json`.
- Không chép mã nguồn vào trình chiếu. Mã trình bày ở khâu chạy trực tiếp và khâu vấn đáp.
- Biểu đồ theo đúng yêu cầu ở mục 6.2: có nhãn trục, đơn vị và chú giải.

### 6.4 Buổi bảo vệ

- **Thuyết trình 10 phút** cho cả nhóm: câu hỏi, dữ liệu, thiết kế lớp, kết quả. Mọi thành viên đều nói.
- **Chạy trực tiếp:** mở kho mã, chạy một lệnh, hiện ra kết quả.
- **Vấn đáp cá nhân** cho từng thành viên, gồm hai phần: giải thích phần mã mình đứng tên và lý do thiết kế như vậy; rồi sửa một yêu cầu nhỏ ngay tại chỗ — thêm một phương thức, đổi một hành vi, xử lý thêm một ca biên.

> **Quyền phủ quyết của phần vấn đáp**
>
> Thành viên không giải thích được phần mã mình đứng tên thì phần đóng góp đó không được tính, bất kể sản phẩm của nhóm hoàn chỉnh tới đâu.

## 7. Nộp bài

Nộp một tệp nén duy nhất đặt tên theo khuôn `MTH10605_<mã lớp>_Nhom<NN>.zip`, ví dụ `MTH10605_24KDL_Nhom07.zip`, gồm:

1. Toàn bộ kho mã, kèm thư mục `.git`.
2. Thư mục `data/raw/` và `data/external/`. Nếu vượt 200 MB thì thay bằng tệp `data/raw/CACH_LAY_DU_LIEU.md` ghi đường dẫn tải, kích thước và mã băm SHA-256 của từng tệp.
3. Thư mục `ket_qua/` của lần chạy cuối.
4. `tai_lieu/BAO_CAO.pdf` và `tai_lieu/SLIDE.pdf`.
5. Tệp văn bản `DUONG_DAN_KHO.txt` chứa địa chỉ kho GitHub.

Không nộp `.venv/`, `__pycache__/` và các tệp tạm của trình soạn thảo.

Nơi nộp và hạn nộp cụ thể có trong thông báo riêng của từng lớp. Quy tắc chung: chậm nhất một tuần trước ngày bảo vệ.

## 8. Thang chấm

Sáu tiêu chí dưới đây cộng lại thành 100% điểm đồ án. Mỗi tiêu chí chấm theo bốn mức; điểm của tiêu chí là điểm giữa khoảng của mức đạt được, nhân với trọng số.

| Tiêu chí | Trọng số | Đo năng lực nào |
|---|---|---|
| 1. Thiết kế lớp và tổ chức mã | 25% | Viết lớp thành thạo; chọn đúng quan hệ giữa các lớp |
| 2. Tính đúng đắn và kiểm chứng | 20% | Chuyển yêu cầu thành mã chạy đúng; tự kiểm bằng ca biên |
| 3. Xử lý và làm sạch dữ liệu | 15% | Đọc, làm sạch và hợp nhất dữ liệu nhiều nguồn |
| 4. Trình bày và trực quan hoá | 15% | Dựng biểu đồ đúng nguyên tắc; diễn giải kết quả |
| 5. Tính tái lập và bàn giao | 10% | Quản lý mã nguồn; tổ chức dự án chạy lại được |
| 6. Vấn đáp cá nhân | 15% | Chịu trách nhiệm về từng dòng mã đã nộp; sửa được mã tại chỗ |

### 8.1 Tiêu chí 1 — Thiết kế lớp và tổ chức mã (25%)

| Mức | Mô tả |
|---|---|
| **Tốt**<br>8,5–10 | Đủ bốn lớp trở lên, mỗi lớp một trách nhiệm rõ. Lớp trừu tượng có từ hai lớp con cài đè đúng giao diện, và việc dùng kế thừa ở đó là lựa chọn hợp lý chứ không gượng ép. Có quan hệ chứa dùng đúng chỗ. Phương thức đặc biệt, `@property` và phương thức tĩnh đều được dùng vào việc thật. Đọc tên lớp và tên phương thức là hiểu chương trình làm gì. Ngoại lệ riêng của chương trình có lớp riêng. |
| **Khá**<br>7–8,4 | Đủ số lớp và đủ các thành phần yêu cầu, nhưng ranh giới trách nhiệm còn mờ: một lớp làm quá nhiều việc, hoặc lớp con khác nhau quá ít nên kế thừa chưa mang lại gì. Vài phương thức công khai phải đọc thân mới hiểu. |
| **Đạt**<br>5–6,9 | Có lớp nhưng chủ yếu dùng để gom hàm lại; phần lớn xử lý nằm trong một vài phương thức rất dài. Lớp trừu tượng có mặt nhưng chỉ một lớp con. Thiếu một hoặc hai thành phần bắt buộc. |
| **Chưa đạt**<br>dưới 5 | Mã viết bằng hàm rời rạc hoặc bằng notebook, lớp chỉ là vỏ bọc thêm vào. Không có lớp trừu tượng, hoặc bảng danh sách lớp trong `README.md` không khớp mã thật. |

### 8.2 Tiêu chí 2 — Tính đúng đắn và kiểm chứng (20%)

| Mức | Mô tả |
|---|---|
| **Tốt**<br>8,5–10 | Lệnh chạy toàn bộ hoàn tất với mã thoát 0 trên môi trường dựng lại từ `requirements.txt`, không cần sửa gì. Sáu hàm công khai đúng chữ ký và chạy đúng cả khi dữ liệu thay đổi. Từ mười hai hàm kiểm thử trở lên, `pytest -q` qua hết, có đủ ba ca biên và kiểm thử bất biến. Các con số trong `tom_tat.json`, báo cáo và trình chiếu trùng nhau. |
| **Khá**<br>7–8,4 | Chương trình chạy đúng trên dữ liệu của nhóm nhưng phụ thuộc vài giá trị viết cố định trong mã. Kiểm thử có nhưng chỉ phủ trường hợp thường, hoặc thiếu một ca biên. Số liệu giữa các tài liệu lệch ở chỗ nhỏ. |
| **Đạt**<br>5–6,9 | Phải sửa đường dẫn hoặc cài thêm thư viện mới chạy được. Kiểm thử ít hơn một nửa yêu cầu, hoặc có ca kiểm thử không qua. Chữ ký hàm công khai sai so với mục 5.2. |
| **Chưa đạt**<br>dưới 5 | Không chạy được, hoặc chạy ra lỗi ở giữa, hoặc không có tệp kiểm thử nào. Số liệu trong báo cáo không sinh ra được từ mã đã nộp. |

### 8.3 Tiêu chí 3 — Xử lý và làm sạch dữ liệu (15%)

| Mức | Mô tả |
|---|---|
| **Tốt**<br>8,5–10 | Đủ ba trong bốn khuyết tật được xử lý, mỗi quyết định có ghi lại và có lý do nêu được hệ quả của cách khác. Hợp nhất nhiều nguồn xử lý được cả phần khoá không khớp. Số dòng bị loại được đếm và ghi nhật ký. `data/raw/` nguyên vẹn. Từ điển dữ liệu mô tả đủ cột, có đơn vị và miền giá trị. |
| **Khá**<br>7–8,4 | Các khuyết tật đều được xử lý nhưng một vài quyết định chỉ ghi cách làm mà không nêu lý do. Phần khoá không khớp bị bỏ im lặng. Từ điển dữ liệu thiếu đơn vị ở vài cột. |
| **Đạt**<br>5–6,9 | Chỉ xử lý giá trị thiếu bằng một lệnh chung cho mọi cột. Không đếm số dòng bị loại. Việc hợp nhất làm mất dữ liệu mà không nhận ra. Từ điển dữ liệu sơ sài. |
| **Chưa đạt**<br>dưới 5 | Dữ liệu thô bị sửa bằng tay. Không có khâu làm sạch tách riêng, hoặc chỉ dùng một bộ dữ liệu đã sạch sẵn. |

### 8.4 Tiêu chí 4 — Trình bày và trực quan hoá (15%)

| Mức | Mô tả |
|---|---|
| **Tốt**<br>8,5–10 | Mỗi biểu đồ chọn đúng loại cho dạng dữ liệu, có nhãn trục, đơn vị, chú giải; trục không cắt gây hiểu nhầm. Biểu đồ nào cũng phục vụ một phần của câu hỏi. Diễn giải nêu được cả giới hạn của kết luận. Báo cáo đủ mục, thuyết trình 10 phút mạch lạc, mọi thành viên đều nói được về phần mình. |
| **Khá**<br>7–8,4 | Biểu đồ đúng loại và đủ nhãn nhưng có hình không phục vụ câu hỏi nào. Diễn giải mô tả lại hình thay vì rút ra kết luận. Thuyết trình quá giờ hoặc phân chia lượt nói lệch. |
| **Đạt**<br>5–6,9 | Biểu đồ thiếu nhãn hoặc đơn vị, hoặc chọn sai loại cho dạng dữ liệu. Báo cáo thiếu mục. Phần diễn giải chỉ đọc lại số liệu. |
| **Chưa đạt**<br>dưới 5 | Không có biểu đồ, hoặc hình không đọc được, hoặc trục bị cắt làm sai lệch so sánh. Báo cáo không đủ số trang tối thiểu. |

### 8.5 Tiêu chí 5 — Tính tái lập và bàn giao (10%)

| Mức | Mô tả |
|---|---|
| **Tốt**<br>8,5–10 | Tải kho về, làm theo mục Cach chay của `README.md`, chạy một lệnh và ra đúng kết quả đã nộp, không phải hỏi thêm. Cấu trúc thư mục đúng mục 4. Phụ thuộc ghim phiên bản, seed cố định, đường dẫn tương đối, nhật ký đầy đủ. Lịch sử Git cho thấy mọi thành viên đều làm việc đều đặn, thông điệp commit mô tả được nội dung. |
| **Khá**<br>7–8,4 | Chạy lại được sau một hai chỉnh sửa nhỏ. Cấu trúc đúng nhưng vài tệp đặt sai chỗ. Phụ thuộc không ghim hết. Lịch sử Git lệch rõ giữa các thành viên. |
| **Đạt**<br>5–6,9 | Phải đọc mã mới biết cách chạy. Thiếu `requirements.txt` hoặc `cau_hinh.yaml`. Có đường dẫn tuyệt đối. `data/` hoặc `.venv/` bị đưa vào kho. |
| **Chưa đạt**<br>dưới 5 | Không chạy lại được. Không dùng Git, hoặc toàn bộ commit dồn vào một lần, hoặc đứng tên một người duy nhất. |

### 8.6 Tiêu chí 6 — Vấn đáp cá nhân (15%)

Tiêu chí này chấm riêng cho từng thành viên, không chấm chung cả nhóm.

| Mức | Mô tả |
|---|---|
| **Tốt**<br>8,5–10 | Giải thích được từng dòng phần mã mình đứng tên, nói được lý do thiết kế lớp như vậy và điều gì sẽ hỏng nếu làm cách khác. Sửa được yêu cầu nhỏ ngay tại chỗ, chạy lại và kiểm được rằng kết quả đúng. |
| **Khá**<br>7–8,4 | Giải thích được phần lớn, vướng ở một hai chỗ nhưng tự suy lại được. Sửa được yêu cầu nhỏ sau khi được gợi ý một lần. |
| **Đạt**<br>5–6,9 | Nói được chương trình làm gì ở mức tổng quát nhưng không giải thích được cách cài đặt. Sửa yêu cầu nhỏ chưa xong trong thời gian cho phép. |
| **Chưa đạt**<br>dưới 5 | Không giải thích được phần mã đứng tên. Phần đóng góp đó không được tính. |

### 8.7 Tiêu chí ứng với nội dung nào của học phần

| Tiêu chí | Chuẩn đầu ra | Nội dung đã học |
|---|---|---|
| 1. Thiết kế lớp và tổ chức mã | CHP4, CHP5, CHP3 | Bài 8–12: lớp và đối tượng, thuộc tính và phương thức, kế thừa và đa hình, phương thức đặc biệt, lớp trừu tượng. Bài 20: đọc lớp của thư viện. |
| 2. Tính đúng đắn và kiểm chứng | CHP1, CHP2, CHP6, CHP9 | Bài 2–5: cú pháp, biến và mô hình đối tượng, rẽ nhánh, vòng lặp, hàm. Bài 6: chọn cấu trúc dữ liệu. Kiểm thử bằng ca biên, luyện từ bài thực hành thứ ba trở đi. |
| 3. Xử lý và làm sạch dữ liệu | CHP7, CHP8 | Bài 7: tệp và biến đổi dữ liệu. Bài 13–16: NumPy, pandas, groupby và merge, làm sạch dữ liệu. Bài 19: tệp lớn và REST API. |
| 4. Trình bày và trực quan hoá | CHP8 | Bài 17: trực quan hoá và truyền đạt kết quả. |
| 5. Tính tái lập và bàn giao | CHP9 | Bài 1: môi trường ảo và cấu trúc dự án. Bài 18: Git và GitHub. Bài 21: tính tái lập và bàn giao. |
| 6. Vấn đáp cá nhân | CHP2, CHP10 | Toàn học phần. Đo trực tiếp năng lực viết mã và trách nhiệm về mã đã nộp. |

## 9. Liêm chính học thuật

Học phần không cấm dùng công cụ hỗ trợ sinh mã. Ba điều kiện dưới đây áp dụng cho đồ án.

1. **Chịu trách nhiệm giải thích.** Mỗi thành viên chịu trách nhiệm về từng dòng trong phần mình đứng tên, bất kể dòng đó do ai hay do cái gì viết ra. Không giải thích được một dòng nghĩa là chưa hoàn thành phần đó.
2. **Phần mã đứng tên phải khớp lịch sử Git.** Bảng trong `PHAN_CONG.md` và lịch sử commit là căn cứ xác định ai làm phần nào.
3. **Vấn đáp cá nhân có quyền phủ quyết.** Xem tiêu chí 6.

Nộp đồ án của nhóm khác, hoặc nộp mã lấy từ nguồn khác mà không khai báo, bị xử lý theo quy chế của Trường. Mã tham khảo từ nguồn công khai được dùng nếu ghi rõ nguồn trong docstring hoặc trong `README.md`, và phần đó không được tính vào yêu cầu thiết kế lớp.

## A. Danh mục kiểm trước khi nộp

Kiểm lần lượt trên một máy khác, hoặc trong một môi trường ảo mới dựng.

**Cau truc va tai lieu**

- [ ] Cay thu muc dung het muc 4, khong thieu thu muc nao
- [ ] README.md co dung 8 muc cap hai, dung chu, dung thu tu
- [ ] PHAN_CONG.md co bang 4 cot, so commit khop lich su Git
- [ ] tai_lieu/ co BAO_CAO.pdf, SLIDE.pdf, tu_dien_du_lieu.md
- [ ] .gitignore loai data/, .venv/, \_\_pycache\_\_/, ket_qua/
- [ ] Kho tren GitHub duoi 50 MB

**Ma nguon**

- [ ] Tu 4 lop tro len, co lop truu tuong voi tu 2 lop con
- [ ] Co quan he chua, 2 phuong thuc dac biet, 1 property, 1 phuong thuc tinh
- [ ] Lop ngoai le rieng, ke thua tu Exception
- [ ] src/ten_goi/\_\_init\_\_.py xuat dung 6 ham, dung chu ky
- [ ] Moi lop va phuong thuc cong khai co docstring dung khuon
- [ ] Moi ham cong khai co chu thich kieu
- [ ] Khong con print de do loi, khong con ham khong ai goi
- [ ] Khong co duong dan tuyet doi trong bat ky tep nao

**Chay va kiem thu**

- [ ] python -m venv .venv roi pip install -r requirements.txt khong loi
- [ ] pytest -q qua het, khong can mang, khong can tep trong data/
- [ ] Tu 12 ham kiem thu, co du 3 ca bien va 1 kiem thu bat bien
- [ ] python chay.py --giai-doan tat-ca thoat voi ma 0, duoi 5 phut
- [ ] Chay lan hai cho ra ket qua giong het lan mot
- [ ] Xoa interim, processed, ket_qua roi chay lai: tao lai duoc day du
- [ ] ket_qua/tom_tat.json co du cac khoa o muc 5.4, ma hoa UTF-8
- [ ] ket_qua/nhat_ky.log co so dong vao, so dong ra, so dong bi loai
- [ ] data/raw/ khong doi mot byte sau khi chay

**Doi chieu so lieu**

- [ ] Cac con so trong tom_tat.json, BAO_CAO.pdf va SLIDE.pdf trung nhau
- [ ] Moi bieu do co nhan truc, don vi, chu giai
- [ ] Bang danh sach lop trong README.md khop ten lop trong ma
- [ ] Bang quyet dinh lam sach khop so lieu trong thong_ke_lam_sach

## B. Chuẩn tham chiếu

Các yêu cầu của đề bài này được đối chiếu với một số học phần cùng loại.

- **Cấu trúc thư mục** theo khuôn Cookiecutter Data Science của DrivenData, phiên bản 2: bốn thư mục con `raw`, `external`, `interim`, `processed` trong `data/`; mã nguồn tái dùng nằm trong một gói riêng; thư mục `notebooks/` đặt tên theo khuôn số thứ tự kèm mô tả ngắn. Hai nguyên tắc lấy nguyên từ đó: dữ liệu thô là bất biến, và notebook dùng để khám phá còn tệp nguồn dùng để chạy lặp lại.
- **Giao diện công khai và kiểm thử** theo cách làm của học phần CS50's Introduction to Programming with Python (Đại học Harvard): đồ án phải có một hàm chính cùng từ ba hàm tự viết trở lên đặt ở cùng mức thụt lề, kèm tệp kiểm thử riêng chạy được bằng pytest, và một tệp `requirements.txt` liệt kê phụ thuộc.
- **Dạng đồ án phân tích mô tả, không có mô hình dự báo** theo học phần 1.022 Introduction to Network Models (MIT, học kỳ thu 2018), trong đó đồ án cuối kỳ yêu cầu tải một bộ dữ liệu về, dựng cấu trúc bằng Python và phân tích mô tả, làm cá nhân hoặc nhóm hai người; và học phần RES.6-009 How to Process, Analyze and Visualize Data (MIT), nơi sinh viên tự chọn bộ dữ liệu để phân tích bằng Python.
- **Trọng số dồn về đồ án nhóm** theo chương trình Advanced Computing của Đại học Thanh Hoa, nơi một học phần tính đồ án nhóm 55%, bài tập cá nhân 20%, đọc và trình bày bài báo 20%, điểm tham gia 5%.
- **Phần báo cáo và thuyết minh đề tài theo nhóm** theo học phần IE221 — Kỹ thuật lập trình Python của Trường Đại học Công nghệ Thông tin, ĐHQG-HCM: 4 tín chỉ, nội dung gồm nguyên lý hướng đối tượng trong Python và xây dựng ứng dụng bằng Python, kèm yêu cầu về kỹ năng viết báo cáo, thuyết minh đề tài và làm việc nhóm.
- **Chấm trên báo cáo chứ không chỉ trên mã** theo học phần Data 100 — Principles and Techniques of Data Science (Đại học California, Berkeley), nơi điểm đồ án cuối kỳ dựa trên bản báo cáo nộp lên, trình bày theo dạng một bài viết có đủ mã và hình.
