# Báo Cáo Kết Quả Thực Hành Advanced Agent (Reflexion)

**Họ và tên:** Lâm Văn Tài
**Mã sinh viên (MSSV):** 2A202600938

---

## 1. Mục tiêu bài Lab
- Hiểu và triển khai các thành phần của Agent dựa trên kiến trúc **ReAct** và **Reflexion**.
- Xây dựng vòng lặp tự đánh giá và sửa lỗi (Actor - Evaluator - Reflector).
- Đánh giá hiệu năng và so sánh độ chính xác của agent trước và sau khi có khả năng "phản tư" (Reflexion).

## 2. Các công nghệ và công cụ đã sử dụng
- Ngôn ngữ: Python
- API: Fireworks AI (`deepseek-v4-pro`)
- Cấu trúc dữ liệu: Pydantic (JSON parsing cho Evaluator và Reflector)
- Dataset: HotpotQA (Subset 100 câu hỏi)

## 3. Cấu trúc mã nguồn đã chỉnh sửa
- `agents.py`: Cập nhật hàm `run` để lưu lại `traces` (lịch sử thử nghiệm) và `reflections` (nhật ký tự sửa sai).
- `schemas.py`: Định nghĩa Pydantic object cho `JudgeResult` và `ReflectionEntry`.
- `prompts.py`: Thiết kế prompt chuyên biệt cho từng tác vụ (Actor, Evaluator, Reflector) yêu cầu trả về định dạng JSON khắt khe.
- `mock_runtime.py`: Thay thế dữ liệu nháp (mock) bằng API thật gọi đến Fireworks AI kèm cơ chế backoff (tự động sleep khi gặp lỗi Rate Limit 429).

## 4. Kết quả Benchmark

- **ReAct Agent (0 reflections):**
  - Số lượng câu hỏi hoàn thành: 104/104
  - Tỷ lệ chính xác (Accuracy): 89.42 %
  - Trung bình token/câu: 714.01 tokens
  - Thời gian phản hồi trung bình: 12.09 giây

- **Reflexion Agent (max 3 reflections):**
  - Số lượng câu hỏi hoàn thành: 104/104
  - Tỷ lệ chính xác (Accuracy): 100.00 %
  - Cải thiện độ chính xác: +10.58 %
  - Trung bình token/câu: 901.66 tokens
  - Thời gian phản hồi trung bình: 16.54 giây

## 5. Đánh giá và Kết luận
- Mô hình **Reflexion** hoạt động vô cùng hiệu quả. Khi cấp thêm khả năng tự nhìn nhận lại kết quả và phản biện, độ chính xác (Exact Match) của Agent đã đạt mức tuyệt đối **100%**, cải thiện hơn 10.58% so với mô hình ReAct truyền thống.
- Đi kèm với sự gia tăng độ chính xác này là sự đánh đổi về chi phí tính toán và thời gian: mỗi câu hỏi xử lý qua cơ chế Reflexion tốn thêm trung bình khoảng 187 tokens và mất thêm ~4.4 giây chờ đợi.
- Tổng kết lại, việc áp dụng Self-Reflection trong các AI Agents mang lại khả năng tự bắt lỗi cực tốt. Thiết kế này đặc biệt phù hợp cho các bài toán yêu cầu độ tin cậy và chính xác tuyệt đối mà không quá khắt khe về thời gian hay chi phí gọi API.

## 6. Kết quả chạy Golden Test Set (Bonus)
Sau khi hoàn thiện mô hình, Agent đã được chạy đánh giá trên bộ **Golden Test Set** (20 câu hỏi).
Kết quả cho thấy cơ chế Reflexion tiếp tục phát huy hiệu quả tuyệt đối:

- **ReAct Agent (0 reflections):**
  - Số lượng câu hỏi hoàn thành: 20/20
  - Tỷ lệ chính xác (Accuracy): 95.00 %
  - Trung bình token/câu: 779.65 tokens
  - Thời gian phản hồi trung bình: 7.39 giây

- **Reflexion Agent:**
  - Số lượng câu hỏi hoàn thành: 20/20
  - Tỷ lệ chính xác (Accuracy): 100.00 %
  - Cải thiện độ chính xác: +5.00 %
  - Trung bình token/câu: 881.10 tokens
  - Thời gian phản hồi trung bình: 9.54 giây

**Nhận xét:** Agent xuất sắc vượt qua toàn bộ các câu hỏi ẩn với độ chính xác đạt mốc **100%**. Chi phí token tăng khoảng ~101 tokens/câu và thời gian chạy tăng thêm khoảng ~2 giây/câu để thực hiện quá trình phản tư, hoàn toàn xứng đáng với mức độ hoàn hảo của kết quả đầu ra.

---
*Báo cáo được cập nhật vào ngày 18/06/2026*
