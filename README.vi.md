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
- [7. Cấu trúc dự án](#7-cấu-trúc-dự-án)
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

Trong tình huống nghiên cứu giả định, doanh nghiệp XYZ có **4.410 hồ sơ nhân viên**, trong đó **711 trường hợp nghỉ việc (16,12%)**. Biến động nhân sự có thể ảnh hưởng đến sự ổn định của đội ngũ, hiệu quả vận hành và chi phí tuyển dụng, đào tạo.

Dự án tập trung trả lời bốn câu hỏi:

- Những yếu tố nào có liên quan đến tình trạng nghỉ việc?
- Nhóm nhân viên nào cần ưu tiên khi xét đồng thời tỷ lệ và số lượng nghỉ việc?
- Doanh nghiệp nên thử nghiệm những giải pháp giữ chân nào?
- Việc giảm tỷ lệ nghỉ việc có thể mang lại giá trị tài chính như thế nào?

**Mục tiêu:** Chuyển dữ liệu nhân sự thành insight nghiệp vụ, xác định nhóm cần quan tâm, đề xuất chiến lược giữ chân và đánh giá kịch bản can thiệp.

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

Báo cáo gồm sáu trang, triển khai theo mạch **Dữ liệu → Insight → Tác động nghiệp vụ → Hành động**, từ phân tích hiện trạng đến đề xuất giữ chân và đánh giá dự báo.

### 5.1 Workforce Overview — Tỷ lệ hay quy mô nghỉ việc?

- **HR:** Tỷ lệ nghỉ việc 30,2% (57/189), gần gấp đôi tỷ lệ chung 16,12%.
- **R&D:** 453/2.883 hồ sơ nghỉ việc (15,7%), chiếm 63,7% tổng số trường hợp nghỉ việc.
- Thu nhập bình quân khoảng **19,51 triệu VND/tháng**.

**Hàm ý nghiệp vụ:** HR cần được tìm hiểu chuyên sâu vì tỷ lệ nghỉ việc cao, trong khi R&D cần được quan tâm do quy mô ảnh hưởng đến vận hành. Không nên phân bổ nguồn lực giữ chân chỉ dựa vào tỷ lệ. Hình tổng quan được trình bày ở mục 1.

### 5.2 Attrition Drivers — Thâm niên, áp lực công việc và phát triển nghề nghiệp

![Các yếu tố nghỉ việc](screenshots/02-attrition-drivers.png)

**Rủi ro mất nhân sự mới (Early-tenure attrition).** Nhóm thâm niên 0–1 năm có tỷ lệ nghỉ việc **34,9% (225/645)**, gấp 2,17 lần mức chung và chiếm 31,6% tổng số trường hợp nghỉ việc. Đây là cơ sở để ưu tiên xem xét onboarding và khả năng thích nghi với công việc trong giai đoạn đầu.

**Áp lực công việc và công tác.** Nhóm nghỉ việc có thời lượng làm việc ghi nhận trung bình **8,32 giờ/ngày**, so với 7,58 giờ ở nhóm còn lại. Nhóm công tác thường xuyên dù chỉ đi làm cách 0–4 km có tỷ lệ nghỉ việc **33,7% (102/303)**. Khoảng cách không đủ để giải thích toàn bộ sự khác biệt; cần xem xét đồng thời lịch công tác, thời gian nghỉ và phân bổ công việc.

**Thu nhập cao chưa đủ để giữ chân.** Tại Job Level 2, nhóm thu nhập từ 30 triệu VND/tháng và 0 năm kể từ lần thăng tiến gần nhất có tỷ lệ nghỉ việc **31,4% (33/105)**. Mức lương cao và thăng tiến gần đây không nhất thiết đi kèm tỷ lệ nghỉ việc thấp. Cần tìm hiểu kỳ vọng về vai trò và cơ hội phát triển thay vì chỉ tập trung vào lương.

### 5.3 Employee Experience — Nghịch lý gắn kết

![Trải nghiệm nhân viên](screenshots/03-employee-experience.png)

- Hài lòng thấp đồng thời về công việc và môi trường: **38,0% (60/158)**, cao hơn mức chung 21,9 điểm phần trăm.
- Mức độ tham gia công việc cao nhưng hài lòng công việc thấp: **22,4% (116/517)**, cao hơn 6,3 điểm phần trăm.

**Hàm ý nghiệp vụ:** Mức độ tham gia công việc cao không đồng nghĩa với hài lòng hoặc gắn bó lâu dài. Các buổi lắng nghe và trao đổi định kỳ có thể giúp xác định cụ thể vấn đề cần cải thiện trước khi triển khai giải pháp.

### 5.4 Employee Segmentation — Ưu tiên tổ hợp yếu tố thay vì phân tích riêng lẻ

![Phân nhóm](screenshots/04-employee-segmentation.png)

| Nhóm | Nghỉ việc / Tổng số | Tỷ lệ | Chênh lệch mức chung |
| --- | ---: | ---: | ---: |
| Thâm niên 0–1 năm | 225/645 | **34,9%** | +18,8 đpt |
| Giờ làm dài + công tác thường xuyên | 69/160 | **43,1%** | +27,0 đpt |
| Thâm niên thấp + từ 9 giờ làm việc ghi nhận/ngày | 60/129 | **46,5%** | +30,4 đpt |
| Thâm niên thấp + cân bằng cuộc sống kém | 21/42 | 50,0% (mẫu nhỏ) | +33,9 đpt |
| Công tác thường xuyên + đi làm xa | 18/111 | 16,2% | +0,1 đpt |

**Hàm ý nghiệp vụ:** Không phải mọi tổ hợp điều kiện bất lợi đều có tỷ lệ nghỉ việc cao; công tác thường xuyên kết hợp đi làm xa gần mức chung. Ưu tiên các nhóm có cả tỷ lệ cao và số trường hợp đáng kể, đặc biệt là thâm niên thấp và khối lượng công việc. Các nhóm có thể giao nhau; cần thận trọng với mẫu nhỏ. Mối liên hệ quan sát không chứng minh quan hệ nhân quả.

### 5.5 Retention Strategy & What-if Analysis — Từ insight đến hành động

![Chiến lược giữ chân](screenshots/05-retention-strategy.png)

| Ưu tiên | Bằng chứng | Đề xuất thử nghiệm | KPI theo dõi |
| --- | --- | --- | --- |
| P1 | Thâm niên thấp: 34,9% | Buddy/mentoring, check-in 30/60/90 ngày | Nghỉ việc ở nhân viên mới, tỷ lệ hoàn thành check-in |
| P1 | Giờ làm dài + công tác thường xuyên: 43,1% | Rà soát lịch làm, công tác và thời gian nghỉ | Số ngày làm dài, nghỉ việc trong nhóm mục tiêu |
| P2 | Hài lòng thấp về công việc và môi trường: 38% | Lắng nghe phản hồi và theo dõi cải thiện | Job Satisfaction, Environment Satisfaction |
| P2 | Nhóm Job Level 2 thu nhập cao: 31,4% | Xem xét lộ trình nghề nghiệp và kỳ vọng vai trò | Nghỉ việc theo cấp bậc, hoàn thành trao đổi nghề nghiệp |

**Tác động tài chính — kịch bản giả định mặc định**

| KPI | Giá trị mô phỏng |
| --- | ---: |
| Tỷ lệ nghỉ việc quan sát | 16,12% |
| Mức giảm tương đối giả định | 10% |
| Tỷ lệ nghỉ việc mô phỏng | 14,51% |
| Số lượt nghỉ việc kỳ vọng tránh được | 71,1 |
| Chi phí mỗi lượt nghỉ việc | 30 triệu VND |
| Ngân sách chương trình | 900 triệu VND |
| Chi phí tránh được dự kiến | 2,133 tỷ VND |
| Giá trị ròng mô phỏng | **1,233 tỷ VND** |

Đây là mô hình hỗ trợ lập kế hoạch, không phải khoản tiết kiệm đã đạt được. Cần triển khai thử nghiệm và đo lường hiệu quả thực tế để đánh giá tác động và chi phí.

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

## 7. Cấu trúc dự án

| Thư mục | Nội dung |
| --- | --- |
| [data/](data/) | Dữ liệu nguồn và từ điển |
| [sql/](sql/) | Tích hợp và truy vấn phân tích |
| [src/](src/) | Mã Python tích hợp, phân tích và Power BI |
| [results/](results/) | Kiểm tra dữ liệu, kết quả phân tích và đánh giá ML |
| [power-bi/](power-bi/) | Báo cáo PBIX và PDF |
| [screenshots/](screenshots/) | Sáu ảnh dashboard |

Báo cáo được xây dựng bằng Power BI Desktop, kết hợp SQL Server và Python để tích hợp, xử lý và phân tích dữ liệu.

## 8. Kết luận

Dự án xác định thâm niên thấp, khối lượng công việc kết hợp công tác và trải nghiệm nhân viên là những hướng cần ưu tiên tìm hiểu. Kết quả giúp chuyển dữ liệu tích hợp thành đề xuất giữ chân có căn cứ, nhưng các mối liên hệ quan sát không chứng minh quan hệ nhân quả. Kịch bản What-if và mô hình dự báo cần được kiểm chứng thực tế trước khi áp dụng.
