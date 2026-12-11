# HR Analytics — Phân tích nghỉ việc và giữ chân nhân sự

[English](README.md) | **Tiếng Việt**

![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?style=flat-square) ![Python](https://img.shields.io/badge/Python-3776AB?style=flat-square&logo=python&logoColor=white) ![Pandas](https://img.shields.io/badge/Pandas-150458?style=flat-square) ![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=flat-square) ![Machine Learning](https://img.shields.io/badge/scikit--learn-F7931E?style=flat-square)

## Mục lục
- [1. Tổng quan dự án](#1-tổng-quan-dự-án)
- [2. Bài toán nghiệp vụ](#2-bài-toán-nghiệp-vụ)
- [3. Công cụ và dữ liệu](#3-công-cụ-và-dữ-liệu)
- [4. Chuẩn bị dữ liệu](#4-chuẩn-bị-dữ-liệu)
- [5. Dashboard và kết quả phân tích](#5-dashboard-và-kết-quả-phân-tích)
- [6. Phân tích dự báo](#6-phân-tích-dự-báo)
- [7. Cấu trúc dự án và hướng dẫn chạy](#7-cấu-trúc-dự-án-và-hướng-dẫn-chạy)
- [8. Kết luận](#8-kết-luận)

---

## 1. Tổng quan dự án

Dự án phân tích dữ liệu nhân sự kết hợp hồ sơ nhân viên, khảo sát và chấm công nhằm tìm hiểu tình trạng nghỉ việc và xác định các nhóm cần ưu tiên giữ chân. SQL Server và Python phục vụ tích hợp, phân tích dữ liệu; Power BI trực quan hóa kết quả và mô phỏng các kịch bản can thiệp.

| Hồ sơ nhân viên | Ghi nhận nghỉ việc | Tỷ lệ nghỉ việc | Không ghi nhận nghỉ việc |
| :---: | :---: | :---: | :---: |
| **4.410** | **711** | **16,12%** | **3.699** |

**Báo cáo:** [Power BI (.pbix)](power-bi/HR_final.pbix) · [PDF](power-bi/HR_final.pdf)

![Tổng quan nhân sự](screenshots/01-workforce-overview.png)

## 2. Bài toán nghiệp vụ

Biến động nhân sự có thể gây gián đoạn vận hành và phát sinh chi phí tuyển dụng, đào tạo. Dự án tập trung trả lời ba câu hỏi:

- Những đặc điểm nhân sự và điều kiện làm việc nào có liên quan đến tình trạng nghỉ việc?
- Nhóm nhân viên nào cần được ưu tiên khi xét đồng thời tỷ lệ và số lượng nghỉ việc?
- Làm thế nào đánh giá phương án giữ chân, chi phí giả định và sử dụng mô hình dự báo như một nguồn thông tin bổ trợ?

## 3. Công cụ và dữ liệu

| Công cụ | Vai trò |
| --- | --- |
| SQL Server | Tích hợp bảng, xây dựng view và truy vấn phân tích |
| Python / Pandas | Làm sạch, đối soát, phân tích khám phá và xuất kết quả |
| Power BI / DAX | KPI, phân nhóm, bộ lọc tương tác và mô phỏng What-if |
| scikit-learn | Phân loại, kiểm định theo nhóm và so sánh mô hình |

### Nguồn dữ liệu

| Tệp | Nội dung |
| --- | --- |
| general_data.csv | Nhân khẩu học, đặc điểm công việc và nhãn nghỉ việc |
| employee_survey_data.csv | Hài lòng công việc, môi trường và cân bằng cuộc sống |
| manager_survey_data.csv | Mức độ tham gia công việc và đánh giá hiệu suất |
| in_time.csv.gz / out_time.csv.gz | Dữ liệu chấm công với 261 cột ngày năm 2015 |
| data_dictionary.xlsx | Từ điển biến |

Dữ liệu đầu vào: [data](data/).

## 4. Chuẩn bị dữ liệu

1. Kiểm tra giá trị thiếu, mã nhân viên và tính nhất quán giữa các nguồn.
2. Ghép thời điểm vào/ra để tính thời lượng làm việc; ghi nhận **1.041.930 cặp chấm công hợp lệ**.
3. Tích hợp theo EmployeeID qua view dbo.EmployeeAnalysis trong SQL Server, đối soát kết quả bằng Pandas.
4. Tính tỷ lệ nghỉ việc, phân tích các nhóm kết hợp và chuẩn bị kết quả cho Power BI.

Chi tiết: [SQL](sql/) · [Python](src/) · [Kiểm tra dữ liệu](results/data_audit.json).

## 5. Dashboard và kết quả phân tích

Báo cáo gồm sáu trang theo mạch tổng quan → phân tích → đề xuất → đánh giá dự báo.

### 5.1 Workforce Overview — Tổng quan nhân sự

Phòng HR có tỷ lệ nghỉ việc quan sát được cao nhất, **30,2% (57/189)**, trong khi R&D có số lượt nghỉ việc cao nhất (**453**). Do đó, cần xem xét đồng thời tỷ lệ và số lượng nghỉ việc khi xác định ưu tiên. Hình tổng quan được trình bày ở mục 1.

### 5.2 Attrition Drivers — Các yếu tố liên quan

![Các yếu tố nghỉ việc](screenshots/02-attrition-drivers.png)

- Nhóm nghỉ việc có thời gian làm việc trung bình **8,32 giờ/ngày**, so với **7,58 giờ** ở nhóm không ghi nhận nghỉ việc.
- Nhóm thâm niên 0–1 năm có tỷ lệ nghỉ việc **34,9% (225/645)**, cao hơn tỷ lệ chung khoảng 18,8 điểm phần trăm.

### 5.3 Employee Experience — Trải nghiệm nhân viên

![Trải nghiệm nhân viên](screenshots/03-employee-experience.png)

Nhóm có mức hài lòng thấp đồng thời về công việc và môi trường làm việc ghi nhận tỷ lệ nghỉ việc **38,0% (60/158)**. Cần thu thập phản hồi có trọng tâm để hiểu rõ các vấn đề trong trải nghiệm làm việc.

### 5.4 Employee Segmentation — Phân nhóm nhân sự

![Phân nhóm](screenshots/04-employee-segmentation.png)

| Nhóm | Nghỉ việc / Tổng số | Tỷ lệ |
| --- | ---: | ---: |
| Giờ làm dài + công tác thường xuyên | 69/160 | **43,1%** |
| Thâm niên thấp + giờ làm dài | 60/129 | **46,5%** |
| Thâm niên thấp + cân bằng cuộc sống kém | 21/42 | 50,0% (mẫu nhỏ) |
| Công tác thường xuyên + đi làm xa | 18/111 | 16,2% |

Phân tích kết hợp cho thấy sự khác biệt giữa các nhóm, nhưng không phải tổ hợp nào cũng có tỷ lệ cao. Các nhóm có thể giao nhau; nhóm dưới 50 hồ sơ được đánh dấu để thận trọng khi diễn giải.

### 5.5 Retention Strategy & What-if Analysis — Chiến lược giữ chân

![Chiến lược giữ chân](screenshots/05-retention-strategy.png)

| Phát hiện | Đề xuất |
| --- | --- |
| Tỷ lệ nghỉ việc cao ở nhóm thâm niên thấp | Thử nghiệm onboarding và mentoring có cấu trúc |
| Giờ làm dài kết hợp công tác thường xuyên | Rà soát phân bổ khối lượng công việc và lịch công tác |
| Hài lòng thấp về công việc và môi trường | Thu thập phản hồi để xác định vấn đề cụ thể |

What-if mô phỏng mức giảm nghỉ việc, chi phí mỗi lượt nghỉ và ngân sách can thiệp. Khoản tiết kiệm ước tính là kết quả giả định, không phải hiệu quả tài chính đã đạt được.

## 6. Phân tích dự báo

![Phân tích dự báo](screenshots/06-predictive-analytics.png)

Tập kiểm thử độc lập gồm **883 hồ sơ và 125 trường hợp nghỉ việc**. Chia dữ liệu theo nhóm giúp giảm rò rỉ từ các hồ sơ lặp lại. Average Precision (AP) được ưu tiên vì nhãn nghỉ việc chiếm tỷ trọng thấp.

| Mô hình | CV AP | Test AP | Test ROC-AUC | Recall (0,50) |
| --- | ---: | ---: | ---: | ---: |
| Random Forest | **0,329** | 0,375 | **0,714** | 30,4% |
| Logistic Regression | 0,321 | 0,290 | 0,703 | **65,6%** |
| HistGradientBoosting | 0,291 | **0,392** | 0,711 | 37,6% |
| Decision Tree | 0,244 | 0,268 | 0,604 | 48,8% |

![So sánh Precision-Recall](results/precision_recall.png)

Random Forest được chọn theo CV AP; HistGradientBoosting có Test AP cao nhất, còn Logistic Regression có Recall cao hơn tại ngưỡng đã nêu. Kết quả dự báo ở mức vừa phải, chỉ phục vụ nghiên cứu khám phá, không dùng để quyết định việc làm của từng cá nhân.

## 7. Cấu trúc dự án và hướng dẫn chạy

| Thư mục | Nội dung |
| --- | --- |
| [data/](data/) | Dữ liệu nguồn và từ điển |
| [sql/](sql/) | Tích hợp và truy vấn phân tích |
| [src/](src/) | Mã Python tích hợp, phân tích và Power BI |
| [results/](results/) | Kiểm tra dữ liệu, kết quả phân tích và đánh giá ML |
| [power-bi/](power-bi/) | Báo cáo PBIX và PDF |
| [screenshots/](screenshots/) | Sáu ảnh dashboard |

Mở PBIX bằng Power BI Desktop. Giải nén hai tệp chấm công về tên CSV gốc trước khi chạy.

```bash
pip install -r requirements.txt
python src/analyze.py --server "<SQL Server instance>"
python src/business.py --verify-raw
```

SQL Server cần ODBC Driver 18 và Windows Authentication phù hợp. Có thể dùng Pandas với `python src/analyze.py --local`. Script xây dựng Power BI cần cấu trúc PBIP gốc.

## 8. Kết luận

Dự án xác định thâm niên thấp, khối lượng công việc kết hợp công tác và trải nghiệm nhân viên là những hướng cần ưu tiên tìm hiểu. Kết quả giúp chuyển dữ liệu tích hợp thành đề xuất giữ chân có căn cứ, nhưng các mối liên hệ quan sát không chứng minh quan hệ nhân quả. Kịch bản What-if và mô hình dự báo cần được kiểm chứng thực tế trước khi áp dụng.


### Quy đổi tiền tệ (VND)

Bản PBIX, PDF và ảnh dashboard mới hiển thị tiền tệ theo VND với tỷ giá minh họa cố định **1 INR = 300 VND**. Dữ liệu nguồn và đầu vào mô hình được giữ nguyên. Thu nhập bình quân khoảng **19,51 triệu VND/tháng**.

Kịch bản What-if mặc định giả định giảm tương đối 10% số lượt nghỉ việc, chi phí 30 triệu VND/lượt và ngân sách 900 triệu VND: dự kiến tránh 71,1 lượt nghỉ việc, chi phí tránh được 2,133 tỷ VND và giá trị ròng 1,233 tỷ VND. Đây là số liệu mô phỏng, không phải khoản tiết kiệm thực tế. Các tệp SQL, Python và kết quả phân tích hiện công bố vẫn là bản tham chiếu INR trước đó, chờ đồng bộ mã nguồn mới.
