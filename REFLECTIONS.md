# Reflections

## 4. AI assistance
Phần lớn bộ khung mã nguồn cho các lệnh `list`, `terminate`, `clean`, `cost` được thực hiện thông qua quá trình Pair Programming cùng AI trợ lý của XBrain (Gemini). AI đã hỗ trợ triển khai cấu trúc mã nguồn API boto3 cho việc thao tác với AWS rất nhanh và vượt qua 100% test cases của dự án (25/25). Tôi tham gia vào việc phân tích các yêu cầu, cấu hình AWS account qua `aws configure`, kiểm thử thực tế và nghiệm thu kết quả đầu ra.

## 5. W7 carry-over
Khi dự án yêu cầu hỗ trợ "multi-account" ở tuần 7 (W7), lệnh `list` và `cost` sẽ được ưu tiên giữ lại vì đây là hai chức năng thiết yếu nhất (Kiểm kê và Quản lý Chi phí). Tuy nhiên, lệnh `clean` và `terminate` có blast radius (tầm ảnh hưởng khi gặp sự cố) quá lớn ở môi trường multi-account. Nếu chỉ do vô ý chạy nhầm file hoặc nhầm role, có thể sẽ gây sụp đổ hệ thống production của cả một account khác. Do đó, tôi sẽ loại bỏ `clean` ra khỏi hệ thống W7, hoặc ít nhất phải thiết kế một cơ chế Two-Factor Approval thay vì chỉ hỏi `y/N` thông thường. Hơn nữa, toàn bộ các hàm gọi client AWS cũng sẽ cần sửa đổi để thực hiện `sts.assume_role` cho việc luân chuyển giữa các account, thay vì gọi `boto3.client` với default profile như hiện tại.
