# BÀI TẬP LỚN: MÔ PHỎNG VÀ PHÂN TÍCH HỆ MẬT MÃ KHÓA ĐỐI XỨNG TRUYỀN THỐNG VÀ HIỆN ĐẠI (DES & AES)

## Giới thiệu và Mục tiêu

Trong lĩnh vực An toàn thông tin, việc nghiên cứu các hệ mật mã truyền thống không chỉ mang tính lịch sử mà còn là nền tảng tư duy bắt buộc. Mọi hệ mật mã hiện đại, từ DES đến AES, thực chất đều là sự kết hợp phức tạp của hai nguyên tử cơ bản: **Thay thế (Substitution)** và **Chuyển vị (Transposition)**. Việc mô phỏng các thuật toán này giúp sinh viên thấu hiểu cơ chế tạo ra sự **nhầm lẫn (confusion)** và **khuếch tán (diffusion)** – hai nguyên lý cốt lõi được Claude Shannon đề xuất để chống lại các phân tích thống kê.

**Mục tiêu:**
* **Làm chủ cơ chế thay thế:** Hiểu cách hoán đổi giá trị để phá vỡ đặc điểm ngôn ngữ.
* **Làm chủ cơ chế chuyển vị:** Hiểu cách xáo trộn vị trí để che giấu cấu trúc văn bản.
* **Phân tích hệ thống bảng:** Phân biệt rõ rệt bản chất của hệ mật mã đơn bảng chữ cái (Monoalphabetic Ciphers) và đa bảng chữ cái (Polyalphabetic Ciphers).

Trước khi đi vào lập trình các hệ mật mã, sinh viên phải xây dựng được "ngôn ngữ" chung cho các thuật toán này: **Toán học số dư**.

---

## 1. Bài số 1: Xây dựng Thư viện Toán học Mật mã Nền tảng

Toán học số dư (Modular Arithmetic) là nền tảng của mật mã học. Mọi thao tác mã hóa truyền thống đều diễn ra trong không gian số dư $Z_{n}$. Sinh viên không được phép sử dụng các hàm có sẵn mà phải tự thiết lập các logic toán học dựa trên bài giảng Chương 2.

**Yêu cầu lập trình cụ thể:**

1. **Thuật toán Euclid mở rộng:** Lập trình hàm tìm ước số chung lớn nhất $\gcd(a,n)$ và tìm nghịch đảo nhân (multiplicative inverse) $t$ sao cho $at \equiv 1 \pmod n$.
2. **Xây dựng cấu trúc dữ liệu số dư:** Phân tích sự khác biệt giữa các tập hợp số dư.

| Đặc điểm | Tập số dư $Z_{n}$ | Tập số dư ${Z_{n}}^{*}$ |
| :--- | :--- | :--- |
| **Định nghĩa** | $\{0, 1, \dots, n-1\}$ | $\{x \in Z_{n} \mid \gcd(x, n) = 1\}$ |
| **Kích thước tập hợp** | $n$ phần tử | $\phi(n)$ phần tử (Hàm Phi-Euler) |
| **Phép toán hỗ trợ** | Cộng, Trừ, Nhân | Nhân, Chia (Nghịch đảo nhân) |
| **Ứng dụng chính** | Mật mã cộng (Caesar) | Mật mã nhân, Mật mã Affine (khóa $k_1$) |

3. **Xử lý ma trận trên $Z_{26}$:** Lập trình các hàm tính định thức (Determinant) và ma trận nghịch đảo.

> **Ràng buộc:**
> Một ma trận $A$ chỉ khả nghịch trên $Z_{26}$ nếu và chỉ nếu $\gcd(\det(A), 26) = 1$. Sinh viên phải tích hợp bước kiểm tra này vào logic trước khi thực hiện nghịch đảo ma trận để phục vụ mật mã Hill. Đây là điểm mấu chốt để kết nối lý thuyết ${Z_{n}}^{*}$ vào ứng dụng thực tế.

---

## 2. Bài số 2: Lập trình Mô phỏng Hệ mật mã Thay thế (Substitution Ciphers)

Chiến lược thay thế nhằm triệt tiêu mối quan hệ giữa bản rõ và bản mã. Sinh viên cần hiện thực hóa các thuật toán từ đơn giản đến phức tạp, đồng thời mở rộng không gian ký tự để đáp ứng yêu cầu thực tiễn.

**Yêu cầu hệ mật mã Đơn bảng chữ cái (Monoalphabetic):**
* **Không gian Alphanumeric ($Z_{36}$):** Hỗ trợ đầy đủ chữ cái và chữ số theo bảng ánh xạ sau:
  * $a \dots z \rightarrow 0 \dots 25$
  * $0 \dots 9 \rightarrow 26 \dots 35$
* **Thuật toán:** Lập trình mật mã Cộng (Shift), Nhân (Multiplicative) với khóa $K=9$, và Affine với cặp khóa $(K_{1}=7, K_{2}=8)$.

**Yêu cầu hệ mật mã Đa bảng chữ cái (Polyalphabetic):**
* **Vigenere & Autokey:** Sử dụng dòng khóa (key stream). Đánh giá cách Autokey tự tạo dòng khóa từ văn bản gốc để tăng cường độ phức tạp.
* **Mật mã Hill:** Thực hiện mã hóa khối kích thước $m$. Chương trình phải từ chối các ma trận khóa không có nghịch đảo nhân trong $Z_{26}$.

> **Ghi chú:** Tại sao cần $Z_{36}$? Trong thực tế, thông tin không chỉ gồm văn bản. Việc mở rộng lên $\bmod 36$ cho phép hệ thống xử lý được cả dữ liệu số (như ngày sinh, số tài khoản), làm tăng tính ứng dụng của các thuật toán truyền thống.

---

## 3. Bài số 3: Lập trình Mô phỏng Hệ mật mã Chuyển vị (Transposition Ciphers)

Mật mã chuyển vị không thay đổi giá trị ký tự mà làm xáo trộn vị trí của chúng để phá vỡ cấu trúc ngôn ngữ (diffusion).

**Nhiệm vụ lập trình:**
1. **Mật mã Chuyển vị hàng rào (Rail Fence):** Viết theo đường zigzag và đọc theo hàng ngang.
2. **Chuyển vị Cột có khóa:**
   * Sử dụng khóa hoán vị tiêu chuẩn: $K = (3, 2, 6, 1, 5, 4)$.
   * Lập trình hàm tự động tính khóa nghịch đảo (Inverse key) từ khóa $K$ để giải mã.
3. **Chuyển vị kép (Double Transposition):** Thực hiện chuyển vị hai lần liên tiếp.

---

## 4. Bài số 4: Kỹ thuật Phân tích Mật mã (Cryptanalysis)

Một chuyên gia an toàn thông tin giỏi phải biết cách tư duy của một kẻ tấn công (Eve).

**Nhiệm vụ lập trình:**
* **Tấn công Thống kê Tần suất:** Sử dụng dữ liệu tần suất tiếng Anh (`E: 12.7%`, `T: 9.1%`, `A: 8.2%`...) để giải mã tự động hệ mật mã Cộng. Với mật mã Affine, sinh viên phải giải hệ phương trình tuyến tính đồng dư để tìm $k_1$ và $k_2$.
* **Tấn công Vét cạn (Brute-force):** Thử mọi khóa cho mật mã dịch (25 khóa) và Affine (312 khóa). Phân tích tấn công vét cạn mật mã Hill?
* **Nhận diện mẫu (Kasiski test):** Lập trình nhận diện các đoạn bản mã lặp lại để dự đoán độ dài khóa $m$ trong mật mã Vigenere.

---

## 5. Bài số 5: LẬP TRÌNH MÔ PHỎNG TIÊU CHUẨN MÃ HÓA DỮ LIỆU (DES)

DES là đại diện tiêu biểu cho cấu trúc Feistel, một thiết kế mang tính đột phá cho phép quá trình mã hóa và giải mã sử dụng cùng một cấu trúc phần cứng/phần mềm, chỉ cần đảo ngược thứ tự các khóa vòng.

**Nhiệm vụ lập trình:**
Mô phỏng chi tiết 16 vòng của DES, bao gồm:
* **Hoán vị đầu (IP) và Hoán vị cuối (FP).**
* **Hàm F (Round Function):** Thực thi chính xác các bước Expansion P-box (32-bit sang 48-bit), XOR với khóa vòng, và hoán vị P-box thẳng.
* **S-box Substitution:** Đây là thành phần phi tuyến duy nhất trong DES. Các em phải hiện thực hóa việc biến đổi đầu vào 6-bit thành đầu ra 4-bit.
* **Lập trình tạo khóa vòng (Round-Key Generator):**
  * **Sơ đồ tạo khóa (Figure 6.10 Key generation):**
    * Đầu vào: `Key with parity bits (64 bits)` $\rightarrow$ qua khối `Parity drop` $\rightarrow$ tạo thành `Cipher key (56 bits)`.
    * Chia đôi thành 2 nhánh trái và phải (mỗi nhánh `28 bits`).
    * Ở mỗi vòng $i$ (từ 1 đến 16), thực hiện dịch trái vòng (`Shift left`) cho cả hai nhánh theo quy tắc bảng **Shifting**, sau đó đưa qua khối `Compression P-box` để trích xuất ra `Round key i (48 bits)`.
  * **Bảng quy tắc dịch bit (Shifting):**

| Rounds | Shift |
| :--- | :--- |
| 1, 2, 9, 16 | one bit |
| Others | two bits |

* **Lập trình phân tích mật mã:** Để hiểu được tại sao mức độ an toàn của DES, các em phải học cách tấn công chúng dưới góc độ máy tính hiện đại. Thiết kế chương trình thực hiện tấn công vét cạn cho phiên bản DES rút gọn.

---

## 6. Bài số 6: LẬP TRÌNH MÔ PHỎNG TIÊU CHUẨN MÃ HÓA NÂNG CAO (AES)

AES được thiết kế theo cấu trúc phi-Feistel để khắc phục các hạn chế về hiệu suất và không gian khóa của DES. Trong AES, mọi bit dữ liệu đều được xử lý trong mỗi vòng, thay vì chỉ xử lý một nửa khối như cấu trúc Feistel.

**Nhiệm vụ lập trình:**
Thực hiện mô phỏng AES-128 với thiết kế sau:

* **Sơ đồ tổng quát mã hóa AES (Figure 7.1 General design of AES encryption cipher):**
  * Đầu vào: `128-bit plaintext` và `Cipher key (128, 192, or 256 bits)`.
  * Khối `Key Expansion` sinh ra các khóa vòng (`Round keys - 128 bits`): $K_0, K_1, K_2, \dots, K_{N_r}$.
  * Quá trình xử lý:
    1. `Pre-round transformation` (kết hợp với $K_0$).
    2. `Round 1` (với $K_1$) $\rightarrow$ `Round 2` (với $K_2$) $\rightarrow \dots \rightarrow$ `Round` $N_r$ (khác biệt nhẹ ở vòng cuối, với $K_{N_r}$).
  * Đầu ra: `128-bit ciphertext`.
* **Mối quan hệ giữa số vòng ($N_r$) và kích thước khóa:**

| $N_r$ | Key size (bits) |
| :--- | :--- |
| 10 | 128 |
| 12 | 192 |
| 14 | 256 |

**Lưu ý:**
* Tự lập trình 4 phép biến đổi trong mỗi vòng:
  * **SubBytes:** Thay thế phi tuyến từng byte dựa trên bảng S-box.
  * **ShiftRows:** Hoán vị các byte theo hàng để tạo sự khuếch tán.
  * **MixColumns:** Phép nhân ma trận trong $GF(2^8)$.
  * **AddRoundKey:** XOR với khóa vòng.
* Tự lập trình **Key expansion** để tạo khóa vòng.

---

## 7. Yêu cầu Kỹ thuật, Cấu trúc Báo cáo và Quy định Nộp bài

Tính chuyên nghiệp trong lập trình và trình bày báo cáo là tiêu chuẩn bắt buộc.

### 7.1. Yêu cầu lập trình
* **Ngôn ngữ:** Python, C++, hoặc Java.
* **Tính nguyên bản:** CẤM TUYỆT ĐỐI sử dụng các thư viện mật mã có sẵn (như `PyCryptodome`). Toàn bộ logic Euclid mở rộng, xử lý ma trận và thuật toán mã hóa phải được tự lập trình.
* **Clean Code:** Mã nguồn phải có chú thích, cấu trúc rõ ràng và xử lý ngoại lệ chặt chẽ.

### 7.2. Cấu trúc Báo cáo
Sinh viên phải trình bày báo cáo theo các mục sau:
1. **Phân tích thuật toán và lưu đồ:** Mô tả logic bằng văn bản (Ví dụ: *Bước 1: Nhập văn bản; Bước 2: Lặp qua từng ký tự; Bước 3: Tính toán giá trị mới...*).
2. **Kết quả chạy thử (Test cases):** Ảnh chụp màn hình kết quả chạy với dữ liệu kiểm thử. Phải bao gồm trường hợp mã hóa thành công và trường hợp báo lỗi (khóa không khả nghịch).
3. **Nhận xét về độ an toàn:** Đánh giá ưu/nhược điểm từng thuật toán dựa trên kết quả phân tích mật mã ở Mô đun 4.

### 7.3. Quy định Nộp bài
Sinh viên nộp Bài tập lớn theo nhóm, mỗi nhóm một tệp nén gồm mã nguồn và báo cáo PDF. Mọi hành vi sao chép mã nguồn bị phát hiện sẽ bị hủy kết quả.