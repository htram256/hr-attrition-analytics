# 👥 HR Analytics — Employee Attrition

[English](README.md) | **Tiếng Việt**

![Python](https://img.shields.io/badge/Python-3776AB?style=for-the-badge&logo=python&logoColor=white)
![SQL Server](https://img.shields.io/badge/SQL%20Server-CC2927?style=for-the-badge)
![Power BI](https://img.shields.io/badge/Power%20BI-F2C811?style=for-the-badge&logo=powerbi&logoColor=black)
![Pandas](https://img.shields.io/badge/Pandas-150458?style=for-the-badge&logo=pandas&logoColor=white)
![scikit-learn](https://img.shields.io/badge/scikit--learn-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)

## 🎯 Bài toán nghiệp vụ

Phân tích tình trạng nghỉ việc, xác định các nhóm nhân sự cần ưu tiên và đề xuất phương án giữ chân dựa trên dữ liệu. Dashboard Power BI kết hợp phân tích mô tả, phân tích đa biến, mô phỏng What-if và đánh giá mô hình dự báo ở mức nghiên cứu.

| Hồ sơ nhân viên | Ghi nhận nghỉ việc | Tỷ lệ nghỉ việc trong mẫu | Không ghi nhận nghỉ việc |
|:---:|:---:|:---:|:---:|
| **4.410** | **711** | **16,12%** | **3.699** |

## 🎯 Mục tiêu phân tích

- Đo lường quy mô và tỷ lệ nghỉ việc theo phòng ban, độ tuổi, thâm niên.
- Xác định nhóm có tỷ lệ nghỉ việc cao kết hợp với số ca nghỉ thực tế.
- Đề xuất ưu tiên can thiệp và đánh giá kịch bản chi phí; kiểm tra khả năng phân loại bằng ML.

## 📂 Dữ liệu và xử lý

| Nguồn | Nội dung |
|---|---|
| general_data.csv | Thông tin nhân sự, công việc và trạng thái nghỉ việc |
| employee_survey_data.csv | Khảo sát mức độ hài lòng và cân bằng công việc |
| manager_survey_data.csv | Mức độ tham gia và đánh giá hiệu suất |
| in_time.csv / out_time.csv | Dữ liệu chấm công |
| data_dictionary.xlsx | Từ điển dữ liệu |

Dữ liệu được chuẩn hóa bằng Python/Pandas, tích hợp theo EmployeeID trong SQL Server qua view `dbo.EmployeeAnalysis`, kiểm tra với bản tích hợp Pandas và xuất các bảng kết quả phục vụ Power BI. Nhật ký kiểm tra nguồn được lưu tại [data_audit.json](results/data_audit.json).

Dữ liệu chấm công gồm 261 cột ngày năm 2015; kiểm tra được 1.041.930 cặp giờ vào/ra hợp lệ. Hai CSV chấm công được lưu dạng gzip trên GitHub để giảm dung lượng; giải nén về tên gốc trước khi chạy mã.

## 📊 Dashboard Power BI

[File Power BI (.pbix)](power-bi/HR_final.pbix) · [Bản PDF](power-bi/HR_final.pdf)

### 01. Workforce Overview
Tổng quan quy mô nhân sự, tỷ lệ nghỉ việc, cơ cấu độ tuổi, phòng ban và vị trí.
![Workforce Overview](screenshots/01-workforce-overview.png)

### 02. Attrition Drivers
Phân tích điều kiện làm việc, công tác, khoảng cách, khối lượng công việc và thu nhập.
![Attrition Drivers](screenshots/02-attrition-drivers.png)

### 03. Employee Experience
Đánh giá trải nghiệm nhân viên thông qua mức độ hài lòng, sự gắn kết và cân bằng công việc.
![Employee Experience](screenshots/03-employee-experience.png)

### 04. Employee Segmentation
Phân tích các nhóm kết hợp theo tỷ lệ nghỉ việc, số ca nghỉ và quy mô mẫu.
![Employee Segmentation](screenshots/04-employee-segmentation.png)

### 05. Retention Strategy & What-if Analysis
Liên kết bằng chứng với đề xuất can thiệp và mô phỏng tác động tài chính theo giả định về mức giảm nghỉ việc, chi phí mỗi ca nghỉ và ngân sách.
![Retention Strategy](screenshots/05-retention-strategy.png)

### 06. Predictive Analytics
So sánh mô hình dự báo, ROC, permutation importance và confusion matrix.
![Predictive Analytics](screenshots/06-predictive-analytics.png)

## 🔎 Phát hiện nổi bật

| Nhóm | Số ca nghỉ / quy mô mẫu | Tỷ lệ | Gợi ý hành động |
|---|---:|---:|---|
| Thâm niên 0–1 năm | 225/645 | 34,9% | Thử nghiệm onboarding và mentoring |
| Ngày làm việc dài + công tác thường xuyên | 69/160 | 43,1% | Rà soát lịch làm việc, công tác và phân bổ nguồn lực |
| Điểm hài lòng công việc và môi trường thấp | 60/158 | 38,0% | Tổ chức trao đổi và xác định vấn đề môi trường |

Các tỷ lệ trên là kết quả quan sát trong mẫu, không chứng minh quan hệ nhân quả. Nhóm dưới 50 hồ sơ được đánh dấu để tránh diễn giải quá mức; các nhóm có thể chồng lặp.

### 💡 Diễn giải nghiệp vụ

- **Thâm niên:** nhóm 0–1 năm có tỷ lệ nghỉ 34,9%, cao hơn toàn mẫu 18,8 điểm phần trăm; 225 ca nghỉ cho thấy đây là ưu tiên có quy mô đáng kể.
- **Khối lượng công việc:** nhóm nghỉ việc có thời gian làm việc trung bình ghi nhận 8,32 giờ, so với 7,58 giờ ở nhóm không ghi nhận nghỉ. Nhóm kết hợp ngày làm dài và công tác thường xuyên đạt 43,1%.
- **Phòng ban:** HR có tỷ lệ nghỉ 30,2% (57/189); R&D có 453 ca nghỉ, lớn nhất xét theo số lượng. Cần cân nhắc cả tỷ lệ và quy mô.
- **What-if:** thay đổi giả định mức giảm nghỉ việc, chi phí mỗi ca và ngân sách để so sánh lợi ích dự kiến; đây không phải khoản tiết kiệm thực tế đã đạt được.

## 🤖 Đánh giá dự báo

Tập kiểm tra gồm 883 hồ sơ, trong đó 125 ca nghỉ việc. Phân chia theo nhóm hồ sơ lặp để hạn chế rò rỉ dữ liệu. Random Forest được chọn theo Average Precision (AP) cross-validation, không dựa trên tập kiểm tra.

| Mô hình | CV AP | Test AP | Test ROC-AUC | Recall (0,50) |
|---|---:|---:|---:|---:|
| Random Forest | 0,329 | 0,375 | 0,714 | 30,4% |
| Logistic Regression | 0,321 | 0,290 | 0,703 | 65,6% |
| HistGradientBoosting | 0,291 | 0,392 | 0,711 | 37,6% |
| Decision Tree | 0,244 | 0,268 | 0,604 | 48,8% |

![Precision–Recall](results/precision_recall.png)

Kết quả cho thấy mô hình có tín hiệu phân loại nhưng còn hạn chế. Đây là đánh giá nghiên cứu trên dữ liệu lịch sử, không phải hệ thống dự báo nhân sự vận hành thực tế.

## 🗂️ Cấu trúc repository

- `data/`: 5 CSV gốc và từ điển dữ liệu.
- `sql/`: truy vấn phân tích và view tích hợp.
- `src/`: xử lý, phân tích, đánh giá mô hình và script dựng Power BI.
- `results/`: dữ liệu tích hợp, bảng phân tích, nhật ký và kết quả đánh giá.
- `power-bi/`: file PBIX cuối và PDF.
- `screenshots/`: ảnh xuất từ PDF của 6 trang báo cáo.

## ⚙️ Sử dụng

Mở file PBIX trong Power BI Desktop để khám phá báo cáo đã lưu. Để chạy lại phân tích từ nguồn, cài Python và các thư viện:

```bash
pip install -r requirements.txt
python src/analyze.py --server "<SQL Server instance>"
python src/business.py --verify-raw
```

SQL Server cần ODBC Driver 18 và Windows Authentication phù hợp. Có thể tái lập phần tích hợp bằng Pandas với `python src/analyze.py --local`. Các script dựng báo cáo PBIP là mã nguồn tham khảo; cần có cấu trúc dự án PBIP gốc để chạy quy trình dựng báo cáo. Bản PBIX cuối đã được cung cấp riêng.

## 📝 Kết luận

Dự án kết hợp tích hợp dữ liệu, phân tích nghiệp vụ và trực quan hóa để xác định các vấn đề giữ chân nhân viên cần ưu tiên. What-if và Machine Learning bổ trợ cho việc đánh giá phương án, không thay thế kiểm chứng thực tế hoặc quyết định quản trị.
