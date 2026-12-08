# UAV-IoT data collection

## 1. Giới thiệu

Dự án kế thừa mô hình bài toán và thiết kế thí nghiệm đã công bố [1], phát triển thêm một số hướng trong phạm vi nội dung môn Tính toán tiến hóa (IT4906).

Máy bay không người lái (Unmanned aerial vehicles - UAVs) thu thập dữ liệu từ các thiết bị Internet vạn vật (Internet of Things - IoT) trong ứng dụng nhạy cảm với thời gian. Độ tươi mới của dữ liệu được đo bằng tuổi thông tin (Age of Information - AoI), định nghĩa ở 2.5.

### Mục tiêu bài toán

Thu thập dữ liệu có bảo mật (mã hóa dựa trên thuộc tính, Attribute-Based Encryption - ABE), có tính chi phí độ trễ và năng lượng của mã hóa trên cả UAV lẫn thiết bị IoT, thỏa giới hạn pin của cả hai, với **mục tiêu phân cấp**:

1. **Tối thiểu số UAV $K$.**
2. **Với $K$ đó, tối thiểu AoI trung bình $\overline{X}$** (2.5.3).

Hai lời giải được so sánh theo $K$ trước; cùng $K$ thì so theo $\overline{X}$. Phát biểu đầy đủ ở 2.6.4.
- **Mục tiêu phân tích** (thí nghiệm): ảnh hưởng của phương pháp mã hóa (CP-ABE-BSW, KB-ABE-GPSW, KB-ABE-YCT, không mã hóa - NoEnc) và loại thiết bị (ESP32, RE-Mote; 2.4) lên $\overline{X}$, $K$ và số nút IoT cạn năng lượng theo số vòng.

> Đánh số phương trình: các phương trình (1)–(17f) giữ số thứ tự gốc [1], riêng (5) được tách thành (5a), (5b); các phương trình (A.x) và (11') là phần bổ sung của nhóm.

## 2. Mô hình hóa

**Vòng (round)** [1, mục 4]: khoảng thời gian tất cả UAV đồng thời cất cánh từ trạm (tại $t = 0$), thăm các thiết bị IoT theo lộ trình được giao rồi quay về trạm. Giả thiết UAV được sạc đầy lại giữa các vòng.

Bài toán gồm hai tầng:

| Tầng                                                     | Nội dung                                                                                                                          | Mục / phương trình                                   |
| -------------------------------------------------------- | --------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| **Tối ưu trong một vòng** (phần được mô hình hóa tối ưu) | Cho tập nút còn sống và kích thước gói của vòng, tìm lộ trình các UAV dùng ít UAV nhất, rồi AoI trung bình nhỏ nhất, thỏa pin UAV | 2.1, 2.2, 2.3.1, 2.4, 2.5, 2.6; (1)–(10), (14)–(17e) |
| **Mô phỏng nhiều vòng**                                  | Vòng lặp ngoài: sinh lại kích thước gói, giải bài toán một vòng, trừ năng lượng IoT, loại nút cạn năng lượng                      | 2.3.2; (11)–(13), (17f)                              |

Vòng lặp mô phỏng:

```
lặp qua từng vòng:
    sinh ngẫu nhiên kích thước gói của mỗi nút
    tập nút còn sống ← các nút còn đủ pin cho vòng này
    giải bài toán một vòng trên tập nút còn sống → lộ trình, số UAV, AoI trung bình
    trừ năng lượng tiêu thụ trong vòng vào pin của mỗi nút còn sống
```

Năng lượng tiêu thụ của thiết bị IoT **không phụ thuộc lộ trình**: năng lượng truyền và năng lượng mã hóa của một nút chỉ phụ thuộc kích thước gói, thời gian mã hóa mỗi byte và tốc độ truyền (tốc độ truyền là hằng số vì UAV luôn lơ lửng ngay trên nút ở cùng một độ cao), và mỗi nút còn sống đều được thăm đúng một lần mỗi vòng. Do đó nút nào cạn năng lượng ở vòng nào đã được quyết định bởi chuỗi kích thước gói, bất kể bộ tối ưu chọn lộ trình nào. Ràng buộc pin của thiết bị IoT chỉ là bộ lọc đầu vào của mỗi vòng, không phải ràng buộc tối ưu; hai tầng chỉ liên kết với nhau qua tập nút còn sống.

### 2.1 Mô hình mạng

Một mạng IoT được hỗ trợ bởi nhiều UAV bao gồm $K$ UAV và $M$ thiết bị IoT. $\mathcal{D} = \{ 1, 2, \dots, K \}$ là tập UAV và $\mathcal{S} = \{ 1, 2, \dots, M \}$ là tập thiết bị IoT.

Các thiết bị IoT được đặt ngẫu nhiên trong một vùng hình vuông 1000 m x 1000 m.

- Tọa độ mỗi thiết bị IoT là $(x_i, y_i)$ trong đó $i \in \{ 1, 2, ..., M \}$.
- Tọa độ mỗi con UAV là $(x_u, y_u)$ trong đó $u \in \{ 1, 2, ..., K \}$.
- Trung tâm dữ liệu (data center) đặt ở vị trí gốc tọa độ $(0, 0)$, đồng thời là trạm sạc của UAV (nút $0$).

Mỗi UAV bay theo quỹ đạo của mình rồi quay lại trung tâm dữ liệu. Ví dụ $V_0 \to V_1 \to V_4 \to V_8 \to V_{15} \to V_{10} \to V_0$ là một quỹ đạo bay của UAV, với $V_0$ là trạm và $V_i$ là đỉnh chứa thiết bị IoT thứ $i$ trên đường bay.

UAV bay ở độ cao $h$ không đổi và bay ở tốc độ $v$ không đổi; năng lượng và thời gian cất cánh, hạ cánh không được tính.

Ở mỗi vòng, thiết bị $i$ sinh một gói dữ liệu có kích thước $L_{P,i}$ (byte) lấy ngẫu nhiên từ $L_P = \{ 16, 32, 64 \}$. Trạm biết $L_{P,i}$ của mọi thiết bị trước khi các UAV cất cánh; lộ trình của vòng được lập trước khi bay.

### 2.2 Mô hình kênh truyền dữ liệu

Khi UAV bay lơ lửng trực tiếp phía trên thiết bị IoT $i$, nó ngay lập tức thiết lập một liên kết truyền thông tầm nhìn thẳng (LOS) với thiết bị này. Tốc độ dữ liệu $R$ (bit/s) trên liên kết LOS giữa thiết bị IoT và UAV được cho bởi công thức Shannon:
$$R = B\log_{2}\left( 1 + \frac{\beta_{0}}{h^2\sigma^2}P_{tx} \right) \quad (1)$$
Trong đó:

- $B$ và $h$ lần lượt là băng thông và độ cao của UAV
- $\sigma^2$ là công suất nhiễu tại bộ thu của UAV
- $P_{tx}$ là công suất truyền tải của thiết bị IoT
- $\beta_0$ là độ lợi kênh (channel gain) giữa UAV và thiết bị IoT ở khoảng cách tham chiếu $1\ m$, biểu diễn bằng: $\beta_0 = \frac{1}{\eta}\left( \frac{4\pi f_c}{c} \right)^{-\alpha} \quad (2)$, với $\eta, f_c, c, \alpha$ lần lượt là hệ số suy hao đường truyền, tần số sóng mang, tốc độ ánh sáng trong chân không và số mũ suy hao đường truyền. Trong mô phỏng, $\beta_0 = -60$ dB được cho trực tiếp (xem 2.7).

### 2.3 Mô hình tiêu thụ năng lượng

#### 2.3.1 Mô hình tiêu thụ năng lượng cho UAV

Trong toàn bộ chu kỳ làm việc, năng lượng tiêu thụ của một UAV khi di chuyển và thu thập dữ liệu từ thiết bị IoT $i$ bao gồm ba thành phần chính: năng lượng bay thẳng (forward flight), năng lượng lơ lửng tại chỗ (hovering) và năng lượng thu nhận tín hiệu truyền thông (communication):

$$E_{i}^{\text{trc}} = E_{i-1}^{\text{trc}} + E_{i-1,i}^{\text{flg}} + E_{i}^{\text{hov}} + E_{i}^{\text{com}} \quad (3)$$

Trong đó ($i-1$ ký hiệu nút đứng ngay trước $i$ **trên cùng lộ trình** của UAV, không phải thiết bị có số thứ tự $i-1$; nút đầu tiên có nút trước là trạm $0$ với $E_0^{\text{trc}} = 0$):

- $E_{i-1,i}^{\text{flg}}$: Năng lượng tiêu hao khi UAV bay từ nút $i-1$ đến nút $i$.
- $E_{i}^{\text{hov}}$: Năng lượng tiêu hao trong thời gian UAV lơ lửng ngay phía trên nút $i$.
- $E_{i}^{\text{com}}$: Năng lượng của mạch thu/phát truyền thông trên UAV khi nhận dữ liệu từ nút $i$.

##### 1. Năng lượng bay thẳng ($E_{i-1,i}^{\text{flg}}$)

Dựa trên mô hình khí động học cánh quạt quay, công suất bay tiến của UAV ở vận tốc bay không đổi $v$ phụ thuộc vào công suất cản profin cánh (blade profile power), công suất cảm ứng (induced power) và công suất cản thân khí động học (parasitic drag power). Tổng năng lượng bay thẳng trên đoạn đường $d_{i-1,i}$ được tính bởi:

$$E_{i-1,i}^{\text{flg}} = \frac{d_{i-1,i}}{v} \left( P_0 \left( 1 + \frac{3v^2}{U_{\text{tip}}^2} \right) + \frac{P_{\text{ind}} v_0}{v} + \frac{1}{2} d_0 \rho s A v^3 \right) \quad (4)$$

Trong đó:

- $d_{i-1,i}$: Khoảng cách (theo phương ngang) giữa thiết bị $i-1$ và $i$.
- $v$: Vận tốc bay của UAV.
- $U_{\text{tip}}$: Tốc độ dài tại đầu mút cánh quạt (tip speed, m/s), $U_{\text{tip}} = \Omega r$ với $\Omega$ là vận tốc góc quay và $r$ là bán kính cánh.
- $v_0$: Vận tốc dòng khí cảm ứng trung bình qua đĩa cánh quạt khi bay lơ lửng.
- $d_0$: Hệ số cản thân vỏ khí động học (fuselage drag ratio).
- $s$: Độ đầy của đĩa rotor (rotor solidity).
- $\rho$: Mật độ không khí môi trường.
- $A$: Diện tích đĩa cánh quạt quét qua ($A = \pi r^2$).
- $P_0$ và $P_{\text{ind}}$ lần lượt là công suất tiêu hao do profin cánh và công suất cảm ứng khi lơ lửng, xác định theo các thông số vật lý:
    $$P_0 = \frac{\delta}{8} \rho s A \Omega^3 r^3 \quad (5a)$$
    $$P_{\text{ind}} = (1 + \kappa) \frac{W^{3/2}}{\sqrt{2\rho A}} \quad (5b)$$
    _(với $\delta$ là hệ số cản profin, $\kappa$ là hệ số hiệu chỉnh công suất cảm ứng, và $W$ là trọng lượng toàn phần của UAV)_.

##### 2. Năng lượng bay lơ lửng ($E_{i}^{\text{hov}}$)

Khi UAV đến đúng tọa độ phía trên nút IoT $i$, nó giữ trạng thái lơ lửng tại chỗ để duy trì kênh truyền tầm nhìn thẳng (LOS) trong khoảng thời gian $T_i^{\text{hov}}$:

$$E_{i}^{\text{hov}} = (P_0 + P_{\text{ind}}) \times T_i^{\text{hov}} \quad (6)$$
Trong đó:

- $P_0$ và $P_{\text{ind}}$  lần lượt là công suất tiêu hao do profin cánh và công suất cảm ứng khi lơ lửng, đã xác định ở mục năng lượng bay thẳng trên.

Thời gian lơ lửng $T_i^{\text{hov}}$ bao gồm tổng thời gian thiết bị IoT tiến hành mã hóa dữ liệu ($T_i^{\text{enc}}$) và thời gian truyền tải gói tin qua không gian vô tuyến ($T_i^{\text{com}}$):

$$T_i^{\text{hov}} = T_i^{\text{enc}} + T_i^{\text{com}} \quad (7)$$

$$T_i^{\text{enc}} = L_{P,i} \cdot \tau \quad (8)$$

$$T_i^{\text{com}} = \frac{8\,L_{P,i}}{R} \quad (9)$$

Trong đó:

- $\tau$ là thời gian mã hóa trên mỗi byte (s/byte; ký hiệu gốc là $t$ [1]), phụ thuộc thiết bị và phương pháp mã hóa; giá trị ở 2.4
- $R$ là tốc độ truyền dữ liệu (bit/s) tính theo (1). Công thức gốc là $T_i^{\text{com}} = L_{P,i}/R$ [1], với $L_{P,i}$ ngầm tính bằng bit; do $L_{P,i}$ tính bằng byte nên cần nhân 8. Với tham số ở 2.7, $R \approx 18{,}6$ Mbps nên $T_i^{\text{com}}$ chỉ cỡ µs, rất nhỏ so với $T_i^{\text{enc}}$ (từ 4 s đến 64 s theo bảng ở 2.4).

##### 3. Năng lượng mạch truyền thông vô tuyến ($E_{i}^{\text{com}}$)

Bên cạnh công suất cơ học từ các động cơ rotor, mạch RF của UAV tiêu hao một mức công suất $P_c$ trong toàn bộ thời gian nhận dữ liệu:

$$E_{i}^{\text{com}} = P_c \times T_i^{\text{com}} \quad (10)$$

##### 4. Ràng buộc dung lượng pin của UAV

Để đảm bảo khả năng hoàn thành nhiệm vụ và quay về trạm sạc an toàn, ràng buộc sau được kiểm tra mỗi khi UAV $u \in \mathcal{D}$ đang ở nút $i$ (nút cuối của lộ trình hiện tại) và cân nhắc ghé thêm nút $j$:

$$E_{u}^{\text{trc}} + E_{u}^{\text{rtn}} \le E_{\text{battery}}^{\text{UAV}}, \quad \forall u \in \mathcal{D} \quad (17e)$$

Trong đó $E_{\text{battery}}^{\text{UAV}}$ là dung lượng pin của UAV, $E_{u}^{\text{trc}}$ là năng lượng tích lũy theo (3) đến nút $i$, còn $E_{u}^{\text{rtn}}$ là phần năng lượng nhìn trước một bước:

$$E_{u}^{\text{rtn}} = E_{i,j}^{\text{flg}} + E_{j}^{\text{com}} + E_{j,0}^{\text{flg}}$$

gồm năng lượng bay từ $i$ đến nút kế tiếp $j$, năng lượng truyền thông tại $j$, và năng lượng bay từ $j$ về trạm. Nếu không thỏa, UAV $u$ quay về trạm và nút $j$ được giao cho một UAV mới (xem 2.6.1).

_(Ràng buộc gốc dùng dấu $<$ và $E_{u}^{\text{rtn}}$ không có năng lượng lơ lửng tại $j$ [1]; để chặt chẽ nên cộng thêm $E_j^{\text{hov}}$ vì UAV phải lơ lửng tại $j$.)_

#### 2.3.2 Mô hình tiêu thụ năng lượng cho thiết bị IoT

> Mục này thuộc tầng **mô phỏng nhiều vòng** (đầu mục 2): năng lượng IoT là trạng thái cộng dồn qua các vòng.

Tổng năng lượng tiêu thụ của thiết bị IoT $i$ ($E_i^{\text{tot}}$) trong suốt quá trình hoạt động bao gồm ba thành phần chính: năng lượng thu thập dữ liệu (data acquisition), năng lượng truyền tải dữ liệu vô tuyến lên UAV (transmission), và năng lượng phục vụ xử lý mã hóa bảo mật (encryption):

$$E_i^{\text{tot}} = \sum_{r=1}^{N} E^{\text{acq}} + E_i^{\text{tx}} + E_i^{\text{enc}} \quad (11)$$

Trong đó:

- $N$: Số chu kỳ (round/update) mà thiết bị $i$ thực hiện cập nhật và gửi dữ liệu.
- $E^{\text{acq}}$: Mức năng lượng cố định tiêu hao cho mỗi lần cảm biến đọc/thu thập dữ liệu từ môi trường.
- $E_i^{\text{tx}}$: Năng lượng tiêu hao trong quá trình phát sóng vô tuyến truyền gói tin từ thiết bị IoT $i$ lên UAV.
- $E_i^{\text{enc}}$: Năng lượng tiêu hao của vi điều khiển/vi xử lý khi thực hiện thuật toán mã hóa dữ liệu tại nút $i$.

> **Lưu ý:** (11) cộng $E^{\text{acq}}$ qua $N$ vòng nhưng $E_i^{\text{tx}}$ và $E_i^{\text{enc}}$ chỉ tính một lần, không nhất quán. Các thí nghiệm nhiều vòng, với nút cạn năng lượng dần [1], chỉ hợp lý khi năng lượng được cộng dồn, nên mô phỏng dùng:
> $$E_i^{\text{tot}} = \sum_{r=1}^{N} \left( E^{\text{acq}} + E_{i,r}^{\text{tx}} + E_{i,r}^{\text{enc}} \right) \quad (11')$$
> với $E_{i,r}^{\text{tx}}, E_{i,r}^{\text{enc}}$ tính theo kích thước gói $L_{P,i}$ sinh ra ở vòng $r$.

##### 1. Năng lượng truyền tải dữ liệu ($E_i^{\text{tx}}$)

Năng lượng truyền sóng của thiết bị IoT được xác định dựa trên công suất phát $P_{\text{tx}}$ và khoảng thời gian truyền dữ liệu lên UAV ($T_i^{\text{com}}$, theo (9)):

$$E_i^{\text{tx}} = P_{\text{tx}} \times T_i^{\text{com}} \quad (12)$$

Trong đó:

- $P_{\text{tx}}$: Công suất truyền tín hiệu của thiết bị IoT.
- $T_i^{\text{com}}$: Thời gian truyền gói tin của nút $i$ trên kênh LOS.

##### 2. Năng lượng xử lý mã hóa bảo mật ($E_i^{\text{enc}}$)

Năng lượng mã hóa phụ thuộc vào công suất xử lý của chip $P_{\text{proc}}$ và thời gian thực thi mã hóa $T_i^{\text{enc}}$ (theo (8)):

$$E_i^{\text{enc}} = P_{\text{proc}} \times T_i^{\text{enc}} = P_{\text{proc}} \times (L_{P,i} \cdot \tau) \quad (13)$$

Trong đó:

- $P_{\text{proc}}$: Công suất tiêu thụ khi vi xử lý của thiết bị IoT hoạt động xử lý thuật toán mã hóa. **Mô hình gốc không cho giá trị $P_{\text{proc}}$ [1].** Mô phỏng nhiều vòng lấy dòng điện CPU từ datasheet nhân điện áp: ESP32, chế độ Modem-sleep, CPU 240 MHz hai lõi, tối đa 68 mA [16], ở 3,3 V danh định: $P_{\text{proc}} = 0{,}2244$ W; RE-Mote (vi điều khiển TI CC2538), CPU 32 MHz, không dùng radio, 13 mA ở $V_{DD} = 3$ V [17]: $P_{\text{proc}} = 0{,}039$ W (`params.P_PROC`).

##### 3. Ràng buộc mức năng lượng khả dụng (Battery Constraint)

Để một thiết bị IoT $i \in \mathcal{S}$ có thể tiếp tục được lập lịch thu thập dữ liệu bởi UAV, năng lượng còn lại trong pin của nó phải lớn hơn một ngưỡng an toàn tối thiểu $E^{\text{th}}$:

$$E_{\text{battery}}^{\text{IoT}} - E_i^{\text{tot}} > E^{\text{th}}, \quad \forall i \in \mathcal{S} \quad (17f)$$

Trong đó:

- $E_{\text{battery}}^{\text{IoT}}$: Dung lượng pin ban đầu của thiết bị IoT.
- Ngưỡng $E^{\text{th}}$ được tính bằng tổng năng lượng mã hóa và truyền tin cần thiết cho chu kỳ tiếp theo ($E^{\text{th}} = E_i^{\text{enc}} + E_i^{\text{tx}}$) nhằm đảm bảo thiết bị không bị sập nguồn giữa chừng trong quá trình UAV đến thu thập. Các thiết bị không thỏa mãn điều kiện này sẽ bị coi là đã cạn kiệt năng lượng (dead node) và loại khỏi lịch trình bay.

### 2.4 Mô hình mã hóa dữ liệu thu thập

Để đảm bảo tính bảo mật và quyền riêng tư của dữ liệu thu thập từ các thiết bị IoT trước nguy cơ bị nghe lén (eavesdropping) hoặc tấn công trung gian (man-in-the-middle), hệ thống triển khai **ABE**.

ABE là một dạng mật mã hóa khóa công khai mở rộng, cho phép kiểm soát truy cập dữ liệu ở mức độ chi tiết (fine-grained access control) dựa trên các thuộc tính logic (ví dụ: vai trò, vị trí) thay vì dựa vào từng cặp khóa riêng lẻ. Việc giải mã chỉ thành công khi tập thuộc tính thỏa mãn một cấu trúc truy cập logic (access policy) định trước.

Trong mô hình này, ba phương pháp ABE tiêu biểu được xem xét đánh giá (giữ tên gọi gốc "KB-ABE" [1]; tên chuẩn của loại này là KP-ABE):

1. **KB-ABE-GPSW (Goyal-Pandey-Sahai-Waters):** Phương pháp mã hóa theo chính sách khóa (Key-Policy ABE - KP-ABE) kinh điển đầu tiên.
2. **KB-ABE-YCT (Yao-Chen-Tian):** Cơ chế KP-ABE trọng lượng nhẹ được tối ưu hóa đặc biệt cho các thiết bị nhúng IoT bị hạn chế tài nguyên tính toán.
3. **CP-ABE-BSW (Bethencourt-Sahai-Waters):** Lược đồ mã hóa theo chính sách bản mã (Ciphertext-Policy ABE - CP-ABE) đầu tiên được đề xuất.

#### Đặc trưng độ trễ và xử lý của ABE

Quá trình mã hóa chỉ được thiết bị IoT kích hoạt khi UAV bay đến và lơ lửng ngay phía trên đầu nút cảm biến. Do đó, độ phức tạp tính toán của thuật toán mã hóa trực tiếp đóng góp vào thời gian lơ lửng của UAV và làm gia tăng độ trễ thu thập.

Thời gian mã hóa theo (8) tỉ lệ tuyến tính với kích thước gói. Hai thiết bị được xét là ESP32 (vi điều khiển 240 MHz) và RE-Mote (vi điều khiển năng lượng thấp 32 MHz).

Giá trị $\tau$ (s/byte) [1, Table 3]:

| Thiết bị | CP-ABE-BSW | KB-ABE-GPSW | KB-ABE-YCT |
| -------- | ---------- | ----------- | ---------- |
| ESP32    | 0,625      | 0,275       | 0,25       |
| RE-Mote  | 1          | 0,535       | 0,45       |

### 2.5 Tuổi thông tin (Age of Information)

#### 2.5.1 Định nghĩa AoI cho từng thiết bị

AoI của thiết bị IoT $i$ được định nghĩa là khoảng thời gian tính từ lúc UAV lấy xong dữ liệu của thiết bị $i$ (thời điểm $T_i$, 2.5.2) cho đến thời điểm **UAV cuối cùng trong phi đội hoàn thành lộ trình và quay trở về trạm sạc gốc**.

Hàm trạng thái biến thiên AoI của thiết bị $i$ tại mốc thời gian $t$ trên hành trình bay được biểu diễn bởi:

$$X_i(t) = (t - T_i)^{+}, \quad \forall i \in \{1, 2, \dots, M\} \quad (14)$$

Trong đó:

- $(x)^{+} = \max\{0, x\}$.
- $X_i(t) = 0$ nếu tại thời điểm $t$ thiết bị $i$ vẫn chưa được UAV ghé thăm và lấy dữ liệu.
- $T_i$: Nhãn thời gian (timestamp) ghi nhận thời điểm hoàn tất lấy mẫu dữ liệu tại thiết bị $i$.

#### 2.5.2 Nhãn thời gian lấy mẫu ($T_i$)

Mốc thời gian lấy mẫu $T_i$ tại thiết bị thứ $i$ trên chuỗi hành trình được tính tích lũy từ điểm dừng trước đó ($i-1$, nút đứng trước trên cùng lộ trình) theo công thức:

$$T_i = T_{i-1} + T_{i-1,i}^{\text{flg}} + T_i^{\text{enc}} + T_i^{\text{com}} \quad (15)$$

Trong đó:

- $T_{i-1}$: Nhãn thời gian tại vị trí thiết bị trước đó ($i-1$). Với nút đầu tiên của lộ trình, nút trước là trạm và $T_0 = 0$.
- $T_{i-1,i}^{\text{flg}} = \dfrac{d_{i-1,i}}{v}$: Thời gian UAV bay từ nút $i-1$ đến nút $i$ với vận tốc không đổi $v$.
- $T_i^{\text{enc}}$: Thời gian thiết bị $i$ mã hóa gói tin, theo (8).
- $T_i^{\text{com}}$: Thời gian phát sóng truyền gói tin lên UAV, theo (9).

#### 2.5.3 Tuổi thông tin trung bình của toàn mạng ($\overline{X}$)

Tuổi thông tin trung bình ($\overline{X}$) của toàn bộ $M$ thiết bị IoT khi toàn bộ chu kỳ bay kết thúc:

$$\overline{X} = \frac{1}{M} \sum_{i=1}^{M} X_i(t_{\text{end}}) \quad (16)$$

_(với $t_{\text{end}}$ là mốc thời gian chiếc UAV cuối cùng hạ cánh thành công tại trạm sạc gốc)_. Nút đã cạn năng lượng không được thăm nên không có AoI; trong bài toán một vòng, trung bình chỉ lấy trên các nút còn sống (A.1), là mục tiêu thứ hai (2.6.4).

### 2.6 Thiết lập bài toán tối ưu

Mục này mô hình hóa bài toán **một vòng**, trên tập nút còn sống của vòng đó.

#### 2.6.1 Mô hình gốc

Mô hình quy hoạch nguyên hỗn hợp (Mixed Integer Programming - MIP) gốc [1]:

$$\min \quad \overline{X} \quad (17a)$$

$$\lambda_{i,u} \in \{0, 1\}, \quad \forall i \in \mathcal{S}, \; \forall u \in \mathcal{D} \quad (17b)$$

$$x_{\min} < x_u < x_{\max}, \quad y_{\min} < y_u < y_{\max} \quad (17c)$$

$$\sum_{u \in \mathcal{D}} \lambda_{i,u} = 1, \quad \forall i \in \mathcal{S} \quad (17d)$$

cùng với (17e) ở 2.3.1 và (17f) ở 2.3.2. Trong đó $\lambda_{i,u} = 1$ nếu thiết bị $i$ được UAV $u$ ghé thăm; (17c) giới hạn UAV trong vùng mạng; (17d) đảm bảo mỗi thiết bị được đúng một UAV ghé thăm.

Mô hình này không biểu diễn tường minh thứ tự ghé thăm, và không chứa $K$ trong hàm mục tiêu. Thứ tự và $K$ do thuật toán chọn lọc vô tính (Clonal Selection Algorithm - CSA) xác định [1].

**Cách sinh $K$ (chia tham lam) [1]:** mỗi cá thể là một hoán vị các thiết bị. Duyệt hoán vị từ đầu, UAV hiện tại nhận thêm nút kế tiếp chừng nào còn thỏa (17e); khi không thỏa, UAV quay về trạm và một UAV mới được mở cho nút đó. $K$ là số đoạn chia được, tức $K$ là **đầu ra** phụ thuộc hoán vị.

Mục tiêu ngầm của phép chia này là **dùng cạn pin của mỗi UAV trước khi mở UAV mới**, tức tối thiểu số UAV cho một thứ tự cho trước. (Một đoạn con của lộ trình khả thi vẫn khả thi, do bất đẳng thức tam giác, nên chia tham lam cho số đoạn ít nhất ứng với hoán vị đó.) Phép chia **không xét đến $\overline{X}$**.

**Phê bình.** Mô hình gốc sát thực tế: độ trễ mã hóa ABE lấy từ số đo trên thiết bị thật, năng lượng UAV theo mô hình rotor, giới hạn pin ở cả UAV lẫn thiết bị IoT, mô phỏng nhiều vòng đến khi nút cạn năng lượng [1]. Phần tối ưu thì sai so với chính mục tiêu đặt ra, "tối thiểu AoI với số UAV tối thiểu" [1]:

- $K$ không có trong mô hình (17) và không được tối ưu ở bất kỳ đâu. Hàm mục tiêu (17a) chỉ có $\overline{X}$.
- (17) không có biến thứ tự ghé thăm, nên không tính được $T_i$ theo (15). Đây không phải một mô hình tối ưu đầy đủ của chính bài toán được đặt ra; toàn bộ phần thứ tự và $K$ nằm ngầm trong thuật toán.
- $K$ là số đoạn mà phép chia tham lam cắt ra từ hoán vị có $\overline{X}$ tốt nhất: ít UAV nhất cho **một thứ tự**, không phải ít UAV nhất cho **bài toán**. Hàm mục tiêu vì vậy lấp lửng, không tối ưu $K$ mà cũng không tối ưu $\overline{X}$:
    - **Dùng thừa UAV mà AoI còn tệ hơn.** Ở pin 40 kJ, CP-ABE-BSW, $M = 7$, instance (bài toán một vòng sinh ngẫu nhiên, mục 4) $\ell = 8$, lời giải của **GA chỉ $\overline{X}$** (chia tham lam, fitness chỉ có $\overline{X}$ như CSA [1]; 3.1a) dùng 4 UAV với $\overline{X} = 78{,}0$ s, trong khi MIP chứng minh 3 UAV là ít nhất và tối ưu với 3 UAV là $72{,}2$ s.
    - **Chặn lời giải tốt.** Một hoán vị chỉ được đánh giá ở đúng số UAV ít nhất của nó; lời giải tốt nhất ở số UAV mà bộ tìm kiếm chọn có thể không bao giờ được xét. Ví dụ ở pin 40 kJ, NoEnc, $M = 5$, instance $\ell = 8$: hai lộ trình $0 \to 2 \to 4 \to 1 \to 0$ (20,8 kJ) và $0 \to 5 \to 3 \to 0$ (15,7 kJ) cho $\overline{X} = 52{,}1$ s, tối ưu với tối đa 2 UAV theo MIP. Hai hoán vị nối hai lộ trình này, $(2, 4, 1, 5, 3)$ và $(5, 3, 2, 4, 1)$, chỉ tốn 31,1 kJ và 31,7 kJ, một UAV bay hết được, nên phép chia chỉ cắt mỗi hoán vị thành 1 đoạn ($\overline{X} = 75{,}3$ s và $76{,}6$ s); lời giải 52,1 s không bao giờ được đánh giá.
- Các cặp $(K, \overline{X})$ trong các hình kết quả gốc [1, Fig. 2–5] vì vậy không cho biết số UAV cần thiết, cũng không cho biết AoI tốt nhất đạt được với số UAV đó.

Đồ án dùng mục tiêu phân cấp (2.6.4): $K$ nhỏ nhất trước, rồi $\overline{X}$ nhỏ nhất với $K$ đó; giải mã bằng phép chia tối ưu $\overline{X}$ (đóng góp), với phép chia tham lam làm baseline và phép chia cân bằng năng lượng làm đối chứng (mục 3).

Các mục 2.6.2–2.6.7 dưới đây là **phần bổ sung của nhóm**, không có trong mô hình gốc: phát biểu bài toán một vòng dưới dạng bài toán định tuyến nhiều phương tiện (Vehicle Routing Problem - VRP) hai chỉ số [2], làm rõ các ràng buộc thứ tự và thời gian. Mô hình (A.1)–(A.8) cho $\overline{X}$ nhỏ nhất với số UAV tối đa cho trước; mục tiêu phân cấp dùng mô hình này với $K$ nhỏ nhất khả thi (2.6.4).

#### 2.6.2 Tập hợp và tham số

- $\mathcal{S}_a = \{ i \in \mathcal{S} : E_{\text{battery}}^{\text{IoT}} - E_i^{\text{tot}} > E^{\text{th}} \}$: Tập các thiết bị IoT còn hoạt động ở vòng đang xét (đã lọc theo (17f)).
- Nút $0$: Đại diện cho trạm sạc trung tâm (Depot/Data center).
- $\mathcal{V} = \mathcal{S}_a \cup \{0\}$: Tập toàn bộ các đỉnh trong đồ thị bài toán.
- $\bar K$: Số UAV tối đa được phép dùng.
- $d_{ij}$: Khoảng cách giữa hai nút $i, j \in \mathcal{V}$, như trong (4).
- $T_{ij}^{\text{flg}} = \dfrac{d_{ij}}{v}$: Thời gian UAV bay từ nút $i$ đến nút $j$.
- $T_i^{\text{hov}}$: Thời gian lơ lửng tại nút $i$, theo (7).
- $c_{ij} = T_{ij}^{\text{flg}} + T_j^{\text{hov}}$: Thời gian từ lúc rời nút $i$ đến lúc xong nút $j$.
- $E_{ij}^{\text{flg}}$: Năng lượng UAV bay từ $i$ đến $j$, theo (4).
- $E_i^{\text{srv}} = E_i^{\text{hov}} + E_i^{\text{com}}$: Năng lượng lơ lửng và truyền thông của UAV tại nút $i$, theo (6), (10).
- $\mathbb{M}$: Hằng số đủ lớn (Big-M), ví dụ lớn hơn thời gian (hoặc năng lượng) của lộ trình dài nhất có thể.

#### 2.6.3 Biến quyết định (Decision Variables)

- $x_{ij} \in \{0, 1\}$: $x_{ij} = 1$ nếu một UAV bay thẳng từ nút $i$ đến nút $j$ ($i, j \in \mathcal{V}, i \ne j$). Các UAV giống nhau nên không cần chỉ số UAV: mỗi cung rời trạm mở một lộ trình, ứng với một UAV, và $\lambda_{i,u}$ của (17b) đọc ra từ lộ trình chứa $i$. Nhờ vậy mỗi lời giải có đúng một cách biểu diễn, không phụ thuộc cách đánh số UAV.
- $T_i$, $i \in \mathcal{S}_a$: Mốc thời gian hoàn thành thu thập dữ liệu tại nút $i$, như (15); trạm có $T_0 = 0$.
- $e_i$, $i \in \mathcal{S}_a$: Năng lượng UAV đã tiêu thụ khi xong nút $i$, tính từ lúc rời trạm.
- $t_{\text{end}}$: Mốc thời gian như ở (16).

#### 2.6.4 Hàm mục tiêu (Objective Function)

Mục tiêu phân cấp. Số UAV khả dụng được giả thiết là không giới hạn. Thứ nhất, số UAV nhỏ nhất để phục vụ hết $\mathcal{S}_a$:

$$K_{\min} = \min \big\{ \bar K : \text{(A.2)–(A.8) có nghiệm} \big\} \quad (A.0)$$

Thứ hai, với $\bar K = K_{\min}$, cực tiểu hóa tuổi thông tin trung bình ($\overline{X}$) của các thiết bị IoT còn hoạt động khi UAV cuối cùng hạ cánh về trạm sạc:

$$\min \quad \overline{X} = \frac{1}{|\mathcal{S}_a|} \sum_{i \in \mathcal{S}_a} (t_{\text{end}} - T_i) \quad (A.1)$$

#### 2.6.5 Các ràng buộc định tuyến luồng (Routing & Flow Conservation Constraints)

- **Bao phủ đơn:** mỗi nút IoT có đúng một cung vào và một cung ra, nên được đúng một UAV ghé đúng một lần, tương ứng (17d):
    $$\sum_{j \in \mathcal{V}, j \ne i} x_{ij} = \sum_{j \in \mathcal{V}, j \ne i} x_{ji} = 1, \quad \forall i \in \mathcal{S}_a \quad (A.2)$$

- **Số UAV:** tối đa $\bar K$ UAV rời trạm; số cung về trạm bằng số cung rời trạm theo (A.2):
    $$\sum_{j \in \mathcal{S}_a} x_{0j} \le \bar K \quad (A.3)$$

#### 2.6.6 Ràng buộc thời gian và nhãn thời điểm (Timing Constraints)

- **Tích lũy mốc thời gian dọc lộ trình** (hai chiều, nên đẳng thức xảy ra trên mỗi cung được dùng, đúng với (15); UAV không được chờ):
    $$T_i + c_{ij} - \mathbb{M} (1 - x_{ij}) \le T_j \le T_i + c_{ij} + \mathbb{M} (1 - x_{ij}), \quad \forall i \in \mathcal{V}, \; \forall j \in \mathcal{S}_a, \; i \ne j \quad (A.4)$$

    Vì $c_{ij} > 0$, mốc thời gian tăng ngặt dọc mỗi cung nên (A.4) loại mọi chu trình con không đi qua trạm, như ràng buộc Miller–Tucker–Zemlin [4]; không cần thêm ràng buộc khử chu trình con.

- **Thời điểm UAV cuối cùng về trạm:**
    $$t_{\text{end}} \ge T_i + T_{i0}^{\text{flg}}, \quad \forall i \in \mathcal{S}_a \quad (A.5)$$

    Ràng buộc không cần Big-M: theo bất đẳng thức tam giác, UAV ghé $i$ không về trạm sớm hơn $T_i + T_{i0}^{\text{flg}}$, và dấu bằng đạt tại nút cuối của lộ trình về muộn nhất.

#### 2.6.7 Ràng buộc năng lượng (Energy Constraints)

- **Năng lượng tích lũy dọc lộ trình:**
    $$e_j \ge e_i + E_{ij}^{\text{flg}} + E_j^{\text{srv}} - \mathbb{M} (1 - x_{ij}), \quad \forall i, j \in \mathcal{S}_a, \; i \ne j \quad (A.6)$$

- **Dung lượng pin của từng UAV:** năng lượng đến nút $i$ cộng chặng bay thẳng từ $i$ về trạm không vượt pin; cận dưới là năng lượng khi $i$ là nút đầu của lộ trình:
    $$E_{0i}^{\text{flg}} + E_i^{\text{srv}} \le e_i \le E_{\text{battery}}^{\text{UAV}} - E_{i0}^{\text{flg}}, \quad \forall i \in \mathcal{S}_a \quad (A.7)$$

    Năng lượng tích lũy tăng dọc lộ trình, và theo bất đẳng thức tam giác chặng bay thẳng từ một nút về trạm không dài hơn phần lộ trình còn lại cộng chặng về của nút cuối, nên (A.6), (A.7) tương đương với: năng lượng toàn lộ trình $0 \to \dots \to 0$ (bay, lơ lửng, truyền thông) không vượt $E_{\text{battery}}^{\text{UAV}}$. Đây là (17e) kiểm tra ở từng bước khi $E_u^{\text{rtn}}$ cộng thêm $E_j^{\text{hov}}$ (ghi chú ở 2.3.1).

- **Miền giá trị biến:**
    $$x_{ij} \in \{0, 1\}, \quad \forall i, j \in \mathcal{V}, \; i \ne j; \qquad T_i \ge 0, \; \forall i \in \mathcal{S}_a; \qquad t_{\text{end}} \ge 0 \quad (A.8)$$

### 2.7 Tham số mô phỏng

Tham số mô phỏng [1, Table 2]:

| Ký hiệu                           | Mô tả                              | Giá trị                      |
| --------------------------------- | ---------------------------------- | ---------------------------- |
| $h$                               | Độ cao bay                         | 50 m                         |
| $v$                               | Vận tốc UAV                        | 20 m/s                       |
| $B$                               | Băng thông                         | 1 MHz                        |
| $P_{tx}$                          | Công suất phát của nút IoT         | 0,1 W                        |
| $P_c$                             | Công suất truyền thông của UAV     | 5 W                          |
| $\sigma^2$                        | Công suất nhiễu                    | −130 dBm                     |
| $\beta_0$                         | Độ lợi kênh tại 1 m                | −60 dB                       |
| $L_P$                             | Kích thước gói                     | {16, 32, 64} byte            |
| $U_{\text{tip}}$                  | Tốc độ đầu cánh                    | 120 m/s                      |
| $d_0$                             | Hệ số cản thân                     | 0,6                          |
| $v_0$                             | Vận tốc cảm ứng khi lơ lửng        | 4,03 m/s                     |
| $\rho$                            | Mật độ không khí                   | 1,225 kg/m³                  |
| $A$                               | Diện tích đĩa rotor                | 0,503 m²                     |
| $r$                               | Bán kính rotor                     | 0,4 m                        |
| $\Omega$                          | Vận tốc góc cánh                   | 300 rad/s                    |
| $s$                               | Độ đầy rotor                       | 0,05                         |
| $\kappa$                          | Hệ số hiệu chỉnh công suất cảm ứng | 0,1                          |
| $\delta$                          | Hệ số cản profin                   | 0,012                        |
| $W$                               | Trọng lượng UAV                    | 20 N                         |
| $E_{\text{battery}}^{\text{UAV}}$ | Pin ban đầu của UAV                | 100 kJ                       |
| $E_{\text{battery}}^{\text{IoT}}$ | Pin ban đầu của nút IoT            | 10 kJ                        |
| $E^{\text{acq}}$                  | Năng lượng thu thập dữ liệu        | 600 µJ                       |

## 3. Đề xuất giải pháp

Các thuật toán tiến hóa được cài bằng thư viện DEAP [9].

### 3.1 Các bộ giải

#### a. GA

Thuật toán di truyền (Genetic Algorithm - GA) giải bài toán **một vòng** trên tập nút còn sống $\mathcal{S}_a$ ($n = |\mathcal{S}_a|$). Cài đặt ở `src/uavaoi/ga.py`, các thành phần ánh xạ trực tiếp sang API của DEAP:

| Thành phần | Lựa chọn                                                                                                                                                        | DEAP                                                                        |
| ---------- | --------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| Fitness    | $(V_{\bar K}, K^*, \overline{X})$ với mức $\bar K$ ($K^*$ ở mục giải mã, $V_{\bar K}$ ở mục phép chia cực tiểu phần vượt pin), cực tiểu hóa theo thứ tự từ điển | `creator.create("FitnessTarget", base.Fitness, weights=(-1.0, -1.0, -1.0))` |
| Cá thể     | hoán vị của $\mathcal{S}_a$                                                                                                                                     | `creator.Individual(list)`, `random.sample` + `tools.initIterate`           |
| Quần thể   | 60 cá thể khởi tạo ngẫu nhiên (bằng popSize của CSA [1, Alg. 1])                                                                                                | `tools.initRepeat`                                                          |
| Đánh giá   | giải mã hoán vị, xem bên dưới                                                                                                                                   | hàm đánh giá trả về `(V, K*, X̄)`                                           |
| Lai ghép   | Order crossover (OX), $p_c = 0{,}8$                                                                                                                             | `tools.cxOrdered`                                                           |
| Đột biến   | đảo đoạn (inversion), $p_m = 0{,}2$                                                                                                                             | `tools.mutInversion`                                                        |
| Chọn lọc   | tournament, kích thước 3                                                                                                                                        | `tools.selTournament(tournsize=3)`                                          |
| Thuật toán | GA thế hệ (generational), 1000 thế hệ (bằng maxIt của CSA [1, Alg. 1]); lưu lời giải tốt nhất từng gặp                                                          | thân vòng như `algorithms.eaSimple`: `algorithms.varAnd` + chọn lọc         |
| Ghi log    | mỗi thế hệ: $\overline{X}$ của lời giải tốt nhất đã gặp                                                                                                         |                                                                             |

Giải thích các lựa chọn:

- **Fitness.** Bộ ba $(V_{\bar K}, K^*, \overline{X})$ với trọng số $(-1, -1, -1)$, định nghĩa bên dưới; DEAP so sánh fitness nhiều giá trị theo thứ tự từ điển, nên ít UAV hơn thắng trước, cùng số UAV thì $\overline{X}$ nhỏ hơn thắng, đúng với (A.0), (A.1).
- **Biểu diễn.** Cá thể là một hoán vị, cùng kiểu với ví dụ bài toán người du lịch (Travelling Salesman Problem - TSP) của DEAP và với cá thể của CSA. Hoán vị chỉ mã hóa thứ tự; cách chia thành các lộ trình (từ đó có $K$) do phép chia quyết định khi giải mã.
- **Lai ghép OX** giữ một đoạn liên tiếp của cha và thứ tự tương đối của các nút còn lại theo mẹ. Phép chia cắt hoán vị thành các đoạn liên tiếp nên đoạn con được bảo toàn có thể giữ nguyên cả một lộ trình tốt.
- **Đột biến đảo đoạn** đảo ngược thứ tự giữa hai vị trí ngẫu nhiên, tương đương một bước 2-opt (thay hai cạnh của lộ trình bằng hai cạnh nối chéo); đây cũng là phép đột biến đảo ngược của CSA.
- **Vòng thế hệ** như `eaSimple`: thay toàn bộ quần thể mỗi thế hệ (không giữ cá thể ưu tú); lời giải được báo cáo là lời giải tốt nhất từng gặp ở mức $K$ nhỏ nhất đạt được.

**Giải mã (hàm đánh giá).** Mỗi cá thể được đánh giá qua chuỗi:

$$\text{hoán vị } \pi \;\xrightarrow{\text{phép chia}}\; \{\text{lộ trình}_1, \dots, \text{lộ trình}_K\} \;\xrightarrow{(15)}\; T_i, \; t_{\text{end}} \;\xrightarrow{(16)}\; \overline{X}$$

Có ba phép chia: **chia tham lam** [1] (2.6.1), **chia cân bằng năng lượng** và **chia tối ưu $\overline{X}$** (các mục dưới). Với cùng fitness, phần còn lại của GA giữ nguyên, nên khác biệt về kết quả giữa ba phép chia đến từ phép chia.

Cả ba phép chia dùng cùng một tiêu chí: năng lượng toàn lộ trình $0 \to \dots \to 0$ (bay, lơ lửng, truyền thông) không vượt $E_{\text{battery}}^{\text{UAV}}$, như (A.6), (A.7). $K^*$ của một hoán vị là số đoạn ít nhất khi cắt hoán vị thành các đoạn liên tiếp mà mỗi đoạn không vượt pin; giá trị này bằng số đoạn của phép chia tham lam (2.6.1).

##### Phép chia cân bằng năng lượng

Giữ $K^*$ đoạn, chỉ thay cách chia hoán vị thành các lộ trình.

Với hoán vị $\pi$ gồm $n$ nút, trong các cách chia thành đúng $K^*$ đoạn liên tiếp khả thi, chọn cách **tối đa năng lượng tiêu thụ nhỏ nhất của một UAV**:
    $$\max \; \min_{u = 1, \dots, K^*} E_u \quad \text{s.t.} \quad E_u \le E_{\text{battery}}^{\text{UAV}}, \; \forall u$$
    với $E_u$ là năng lượng của toàn bộ lộ trình $0 \to \dots \to 0$ của UAV $u$.

Ý nghĩa: phép chia tham lam nhồi đầy các UAV đầu và để UAV cuối nhận phần còn lại; phép chia cân bằng phân tải đều giữa $K^*$ UAV. Với tham số ở 2.7, công suất bay $P_{\text{flg}} \approx 178$ W (theo (4)) và công suất lơ lửng $P_{\text{hov}} = P_0 + P_{\text{ind}} \approx 168$ W gần bằng nhau, nên năng lượng của một UAV gần tỉ lệ với thời gian lộ trình và cân bằng năng lượng gần như là cân bằng thời gian.

**Vai trò: đối chứng.** Các lộ trình dài gần bằng nhau thì lộ trình dài nhất thường ngắn hơn khi chia tham lam, nên UAV cuối cùng về trạm sớm hơn: phép chia này kéo $t_{\text{end}}$ xuống nhưng không xét thời điểm lấy dữ liệu $T_i$ của từng nút, trong khi $\overline{X} = t_{\text{end}} - \frac{1}{n} \sum_i T_i$ (2.5). Đặt cạnh phép chia tối ưu $\overline{X}$, nó cho biết riêng việc chia đều tải đã đủ để giảm $\overline{X}$ hay phải tối ưu đúng $\overline{X}$ (kết quả ở 4.1).

Triển khai bằng quy hoạch động trên các đoạn liên tiếp của hoán vị (`balanced_split` trong `src/uavaoi/split.py`).

##### Phép chia tối ưu $\overline{X}$

Phép chia tối ưu đúng hàm mục tiêu của bài toán, như phép chia trong GA cho VRP [5] và cho bài toán tối thiểu tổng thời điểm đến [6]. Trong các cách chia thành đúng $K^*$ đoạn khả thi pin, chọn cách có $\overline{X}$ nhỏ nhất (`aoi_split`).

Triển khai bằng quy hoạch động trên các đoạn liên tiếp, kết hợp nhánh cận theo ngưỡng của $t_{\text{end}}$. Ở $M = 40$–$120$, một lần gọi mất 0,45–3,2 ms, chậm hơn phép chia cân bằng năng lượng 4,5–8 lần (`experiments/bench_split.py`).

**Khớp với mục tiêu phân cấp.** Mọi lời giải dùng $K_{\min}$ UAV đều biểu diễn được: nối các lộ trình của nó thành một hoán vị, hoán vị này cắt được thành $K_{\min}$ đoạn khả thi nên $K^* \le K_{\min}$, và $K^* \ge K_{\min}$ vì $K_{\min}$ nhỏ nhất trên toàn bài toán; vậy $K^* = K_{\min}$ và phép chia xét mọi cách cắt thành $K_{\min}$ đoạn, trong đó có cách cắt của lời giải này. Do đó $\min_\pi (K^*, \overline{X})$ theo thứ tự từ điển bằng đúng nghiệm của (A.0), (A.1); `tests/test_mip.py` đối chiếu điều này với MIP bằng cách duyệt mọi hoán vị.

##### Phép chia cực tiểu phần vượt pin

Phép chia này không sinh lộ trình để tính $\overline{X}$; nó chỉ tính fitness của hoán vị cần nhiều UAV hơn mức $\bar K$ đang xét (mục dưới), cài ở `src/uavaoi/split.py` (`min_excess`). Với $\bar K$ cho trước, cắt hoán vị thành đúng $\bar K$ đoạn liên tiếp, cho phép đoạn vượt pin, và chọn cách cắt có tổng phần vượt pin nhỏ nhất:
$$V_{\bar K} = \min \sum_{u=1}^{\bar K} \max\big(0, \, E_u - E_{\text{battery}}^{\text{UAV}}\big).$$
Triển khai bằng quy hoạch động. $V_{\bar K} = 0$ khi và chỉ khi $\bar K \ge K^*$; với $\bar K < K^*$, $V_{\bar K}$ đo hoán vị còn cách việc chia được thành $\bar K$ lộ trình đủ pin bao xa.

##### Tìm $K_{\min}$: hạ dần $\bar K$ và phần vượt pin

Bộ tìm kiếm giữ một mức $\bar K$ (số UAV tối đa được phép, như trong (A.3)) và đánh giá cả hoán vị cần nhiều UAV hơn $\bar K$ qua phần vượt pin, theo cách hybrid genetic search xét lời giải không khả thi [8]. Cài ở `src/uavaoi/ga.py` (`objective="target"`, mặc định).

- **Fitness với mức $\bar K$.** Hoán vị có $K^* \le \bar K$ được giải mã bằng phép chia như thường (cắt thành $K^*$ đoạn), fitness $(0, K^*, \overline{X})$. Hoán vị có $K^* > \bar K$ có fitness $(V_{\bar K}, K^*, 0)$, với $V_{\bar K}$ là tổng phần vượt pin nhỏ nhất khi cắt thành đúng $\bar K$ đoạn (phép chia cực tiểu phần vượt pin ở trên).
- **So sánh** theo thứ tự từ điển: vượt pin ít hơn thắng, rồi ít UAV hơn, rồi $\overline{X}$ nhỏ hơn. $V_{\bar K}$ chỉ đường cho bộ tìm kiếm tới hoán vị cắt được thành $\bar K$ đoạn đủ pin.
- **Vòng ngoài.** $\bar K$ khởi đầu bằng $K^*$ nhỏ nhất trong quần thể ban đầu và giảm dần mỗi khi quần thể đạt mức hiện tại; sau $G_{\text{stall}}$ thế hệ (mặc định 100) không đạt thì quay về mức đạt được gần nhất cùng quần thể đã lưu lúc đó, rồi tối ưu $\overline{X}$ trong các thế hệ còn lại (mã giả bên dưới).
- Khi vòng ngoài dừng ở $K_{\min}$, mọi hoán vị đạt mức có $K^* = K_{\min}$, nên theo đoạn **Khớp với mục tiêu phân cấp** (mục phép chia tối ưu $\overline{X}$) bộ tìm kiếm tìm trên đúng tập lời giải của (A.0), (A.1).
- Dùng chung cho cả ba phép chia; thuật toán đàn kiến (Ant Colony Optimization - ACO, 3.1c) sẽ dùng cùng cơ chế.
- Tham số `objective` của GA: `"target"` (cơ chế này, gọi là **GA**), `"lex"` (gọi là **GA ngây thơ**: fitness $(K^*, \overline{X})$, vẫn ưu tiên ít UAV trước nhưng không có mức $\bar K$, phần vượt pin và vòng hạ $\bar K$; dùng làm đối chứng), `"aoi"` (gọi là **GA chỉ $\overline{X}$**: fitness chỉ có $\overline{X}$).
- `tests/test_mip.py` đối chiếu với MIP phân cấp trên 5 bài 5–6 nút: GA đạt $K_{\min}$ và $\overline{X}$ tối ưu ở cả 5 bài, kể cả bài mà GA ngây thơ dừng ở $K = 2$ thay vì $K_{\min} = 1$ (chỉ 2/120 hoán vị cho $K^* = 1$).

##### Mã giả

`src/uavaoi/ga.py`, hàm `_evolve_target`; `chia` là một trong ba phép chia ở trên.

```
GA(S_a, chia):
    P ← 60 hoán vị ngẫu nhiên của S_a
    K̄ ← min K*(π) trên P;  đánh giá P
    K_ok ← K̄;  P_ok ← bản sao P;  xong ← (K̄ = 1);  stall ← 0
    nếu chưa xong:  K̄ ← K̄ − 1;  đánh giá lại P
    lặp 1000 thế hệ:
        O ← chọn 60 cá thể từ P bằng tournament kích thước 3
        với từng cặp liền kề của O:  với xác suất 0,8 lai ghép OX
        với từng cá thể của O:  với xác suất 0,2 đảo một đoạn ngẫu nhiên
        đánh giá các cá thể vừa bị thay đổi;  P ← O
        nếu chưa xong:
            nếu P có cá thể với V = 0:                ▷ đạt mức K̄
                K_ok ← K̄;  P_ok ← bản sao P;  stall ← 0
                nếu K̄ = 1:  xong
                ngược lại:  K̄ ← K̄ − 1;  đánh giá lại P
            ngược lại:
                stall ← stall + 1
                nếu stall ≥ G_stall:  K̄ ← K_ok;  P ← P_ok;  xong
    trả về best

đánh_giá(π):                                          ▷ fitness (V, K*, X̄), cực tiểu theo thứ tự từ điển
    K* ← số đoạn của phép chia tham lam trên π
    nếu K* > K̄:  trả về (V_K̄(π), K*, 0)
    lộ trình ← chia(π)                               ▷ đúng K* đoạn
    X̄ ← theo (15), (16)
    nếu (K*, X̄) nhỏ hơn (K*, X̄) của best theo thứ tự từ điển:  best ← π
    trả về (0, K*, X̄)
```

#### b. MIP

Mô hình (A.1)–(A.8) được giải bằng HiGHS [3] qua `scipy.optimize.milp` (`src/uavaoi/mip.py`, hàm `solve_mip`), với $\bar K$ cho trước. Trong lúc giải, HiGHS giữ lời giải tốt nhất đã tìm được và một cận dưới của $\overline{X}$; **gap của MIP** là $(\overline{X} - \text{cận dưới}) / \overline{X}$. HiGHS dừng và coi lời giải là tối ưu khi gap này không quá $10^{-4}$ (`mip_rel_gap`).

- **Big-M** tính riêng cho từng cung từ cận trên, cận dưới của thời điểm $T_i$ và năng lượng tích lũy $e_i$, thay vì một hằng số chung.
- Cung $(i, j)$ mà lộ trình $0 \to i \to j \to 0$ đã vượt pin bị loại khỏi mô hình.

**Đầu ra.** Các lộ trình đọc từ $x$ được đánh giá bằng cùng hàm `evaluate_routes` của GA. Khi hết giới hạn thời gian, hàm trả về lời giải tốt nhất cùng cận dưới của $\overline{X}$ và gap của MIP. `tests/test_mip.py` đối chiếu MIP với lời giải vét cạn (mọi hoán vị, mọi cách cắt thành tối đa $\bar K$ đoạn) trên bài toán 6 nút.

**Mục tiêu phân cấp.** Giải lần lượt $\bar K = 1, 2, \dots$; $\bar K$ đầu tiên có nghiệm là $K_{\min}$ (A.0), và nghiệm tối ưu ở $K_{\min}$ là nghiệm của (A.1).

#### c. ACO

##### Thiết lập

Đồ thị thành phần - kết nối: $G(\mathcal{S}, \{(i, j) | i, j \in \mathcal{S}\})$ với $\mathcal{S}=\{1, 2, \dots, M\}$ là tập các thiết bị IoT (nút). $(i, j)$ là cạnh từ nút $i$ đến nút $j$.

Xây dựng lời giải cho một con kiến: mỗi con kiến dựng một hoán vị của $\mathcal{S}$. Xuất phát từ trạm (nút $0$). Ở nút $i$, xác suất con kiến chọn nút $j$ là: $$p_{ij}=\dfrac{\tau_{ij}^\alpha \times \eta_{ij}^\beta}{\sum_{l\in \mathcal{N}_{i}}\tau_{il}^\alpha \times \eta_{il}^\beta}$$
	Trong đó:
	- $\mathcal{N}_i$ là tập các nút đến từ $i$ mà con kiến chưa dùng.
	- $\tau_{ij}$ là vết mùi pheromone ở cạnh $(i, j)$.
	- $\eta_{ij}$ là thông tin heuristic của cạnh $(i, j)$. Tính theo công thức $\eta_{ij}=\frac{1}{T^{flg}_{ij} + T^{hov}_{j}}$ với $T^{flg}_{ij}$ là thời gian UAV bay từ nút $i$ đến nút $j$, $T^{hov}_{j}$ là thời gian UAV lơ lửng tại nút $j$.
	- $\alpha, \beta$ là tham số để điều chỉnh mức độ ảnh hưởng của lần lượt vết mùi và thông tin heuristic.

Khởi tạo vết mùi: $\tau_{ij} = \tau_{0} = \tau_{max}$ trên mọi cạnh.

Cập nhật vết mùi theo hyper-cube framework: với $S_{upd}$ là tập lời giải được bồi đắp trong một lần lặp và $F(s)$ là chất lượng của lời giải $s$, mỗi lời giải $s \in S_{upd}$ bồi đắp lượng $F(s) / \sum_{s' \in S_{upd}} F(s')$ lên các cạnh của nó [12]. MMAS chỉ cho một lời giải $best$ bồi đắp, $S_{upd} = \{best\}$, nên lượng này bằng 1 và quy tắc cập nhật thành [14]
$$\tau_{ij} \leftarrow (1 - \rho)\, \tau_{ij} + \rho\, \mathbb{1}[(i, j) \in best]$$
với $\rho$ là tham số bay hơi, $\mathbb{1}[(i, j) \in best]$ bằng 1 nếu cạnh $(i, j)$ nằm trong hoán vị của $best$ và bằng 0 nếu không. Fitness chỉ dùng để chọn $best$. Trong đó:
	- $best$ là restart-best ($rb$, tốt nhất kể từ lần tái khởi tạo vết mùi gần nhất, xem bên dưới) hoặc iteration-best ($ib$, tốt nhất trong lần lặp này). Dùng luân phiên như sau:
		- Mỗi $f_{rb}$ lần lặp thì dùng $rb$, còn lại thì dùng $ib$. Với: $$f_{rb} = \begin{cases} 
\infty & \text{if } i \le 25 \\ 
5 & \text{if } 26 \le i \le 75 \\ 
3 & \text{if } 76 \le i \le 125 \\ 
2 & \text{if } 126 \le i \le 250 \\ 
1 & \text{otherwise} 
\end{cases}$$ trong đó $i$ là số lần lặp kể từ lần tái khởi tạo vết mùi gần nhất (từ đầu nếu chưa tái khởi tạo).
		- Khi đã qua hơn 250 lần lặp kể từ lần tái khởi tạo gần nhất và 25 lần lặp liền không có lời giải cải thiện, dùng best-so-far ($bs$, tốt nhất từ đầu) thay cho $rb$ [7].
	- $bs$, $rb$ và $ib$ được so bằng fitness $(V_{\bar K}, K^*, \overline{X})$ của GA (3.1a) ở mức $\bar K$ hiện tại; khi $\bar K$ đổi, fitness của $bs$ và $rb$ được tính lại ở mức mới.

Giới hạn vết mùi: $\tau_{ij}$ bị kẹp trong $[\tau_{min}, \tau_{max}]$ với $\tau_{max} = 1$ và $\tau_{min} = \frac{\tau_{max}}{2M}$ ($M$ là số nút IoT), tức $\tau_{max} / \tau_{min} = 2M$ như MMAS có local search [13].

Tái khởi tạo vết mùi: cứ 100 lần lặp, tính hệ số rẽ nhánh trung bình $b$ đo mức hội tụ của vết mùi [7]. Với mỗi nút $i \in \{0\} \cup \mathcal{S}$, đặt ngưỡng $c_i = \min_j \tau_{ij} + \varepsilon (\max_j \tau_{ij} - \min_j \tau_{ij})$ trên các nút $j \in \mathcal{S}$, $j \neq i$, với $\varepsilon = 0{,}05$; $b$ là số cạnh $(i, j)$ có $\tau_{ij} > c_i$ chia cho $M$, số cạnh của một hoán vị ($0 \to \pi_1 \to \dots \to \pi_M$). Khi chỉ một hoán vị được bồi đắp, các cạnh của nó tăng về $\tau_{max}$, mọi cạnh khác giảm đều về $\tau_{min}$; mỗi nút trừ $\pi_M$ còn đúng một cạnh ra vượt ngưỡng, $\pi_M$ không còn cạnh nào, nên $b = M / M = 1$. Nếu $b < 1{,}00001$ và $rb$ không cải thiện trong hơn 250 lần lặp thì đặt lại $\tau_{ij} = \tau_{max}$ trên mọi cạnh, xoá $rb$ và đếm lại số lần lặp của lịch $f_{rb}$ từ 0; $bs$ giữ nguyên [13].

Local search: áp cho lời giải của mọi con kiến, sau khi dựng và trước khi cập nhật vết mùi [7], [11]. Lời giải được cắt thành các lộ trình, rồi cải thiện bằng ba loại nước đi [15]:
- **2-opt** trong một lộ trình: đảo ngược thứ tự một đoạn liên tiếp của lộ trình.
- **Relocate** giữa hai lộ trình: chuyển nút $u$ sang lộ trình chứa nút $v$, chèn ngay trước hoặc ngay sau $v$.
- **Swap** giữa hai lộ trình: đổi chỗ hai nút $u$ và $v$ thuộc hai lộ trình khác nhau.

Relocate và Swap chỉ xét cặp $(u, v)$ với $v$ thuộc $\Gamma = 20$ nút gần $u$ nhất theo khoảng cách. Một nước Relocate hay Swap làm thời điểm đến $T$ (15) của mọi nút phía sau chỗ sửa trong cùng lộ trình dời cùng một lượng $\delta$, nên tổng $T$ mới bằng tổng cũ cộng thay đổi tại chỗ sửa cộng (số nút phía sau) $\times\, \delta$; thời điểm về trạm và năng lượng của lộ trình cũng tính được trong $O(1)$ từ giá trị cũ, và lộ trình chỉ được tính lại toàn bộ khi nước đi được nhận. Các cặp được duyệt theo thứ tự ngẫu nhiên; nhận ngay nước đầu tiên làm giảm chi phí (first-improvement) và lặp đến khi không còn nước nào làm giảm. Lộ trình và chi phí phụ thuộc vào việc con kiến đã đạt mức $\bar K$ chưa:
- Đạt mức ($K^* \le \bar K$): lộ trình là $K^*$ đoạn của phép chia đang dùng (`chia`); chi phí là cặp (số lộ trình khác rỗng, $\overline{X}$ theo (15), (16)), so theo thứ tự từ điển; bỏ qua nước đi làm lộ trình vượt pin. Relocate lấy đi nút cuối cùng của một lộ trình thì bớt được một UAV.
- Chưa đạt ($K^* > \bar K$): lộ trình là $\bar K$ đoạn của phép chia cực tiểu phần vượt pin; chi phí là cặp $\big(\sum_u \max(0, E_u - E_{\text{battery}}^{\text{UAV}}), \sum_u E_u\big)$ so theo thứ tự từ điển, với $E_u$ là năng lượng của lộ trình $u$: giảm phần vượt pin trước, rồi giảm tổng năng lượng. Tổng năng lượng lơ lửng và truyền thông không đổi qua các nước đi, nên thành phần thứ hai chỉ còn tổng quãng đường bay.

Nối các lộ trình sau local search thành hoán vị mới của con kiến, giải mã lại để lấy fitness; vết mùi được bồi đắp trên các cạnh của hoán vị mới này.

Giải mã: dùng module split như GA.

Tìm $K_{min}$ tương tự như giải pháp GA. Xem mã giả.

Bảng tham số. Mọi con kiến đều chạy local search, nên số kiến nhỏ để mỗi lần lặp tốn ít thời gian mà vẫn đủ số lần lặp cho vết mùi học [7]:

| Số kiến    | 5                       |
| ---------- | ----------------------- |
| Số lần lặp | 1000                    |
| $\alpha$   | 1                       |
| $\beta$    | 2                       |
| $\rho$     | 0.2                     |
| $\tau_{0}$ | $\tau_{max} = 1$        |
| $\varepsilon$ | 0.05                    |
| $\Gamma$   | 20                      |

##### Mã giả

```
MMAS(S_a, chia):
	đặt các tham số alpha, beta, rho
	P_nn ← chạy nearest-neighbor
	khởi tạo vết mùi tau_0 = tau_max = 1
	bs ← P_nn;  rb ← P_nn
	K̄ ← K*(P_nn)
	K_ok ← K̄;  tau_ok ← tau;  rb_ok ← rb;  bs_ok ← bs;  chốt ← (K̄ = 1)
	stall ← 0; G_stall ← 100
	nếu chưa chốt:  K̄ ← K̄ - 1
	tính fitness của bs, rb ở mức K̄
	lặp 1000 lần (dừng sớm nếu hết thời gian chạy cho trước):
		tạo lời giải cho 5 con kiến
		chạy local search, đánh giá lời giải          ▷ fitness (V_K̄, K*, X̄)
		cập nhật ib, rb, bs
		cập nhật vết mùi: best ← rb hoặc ib theo lịch f_rb (bs thay rb khi đủ điều kiện);
			bay hơi, bồi đắp lên các cạnh của best, kẹp trong [tau_min, tau_max]
		mỗi 100 lần lặp: nếu b < 1,00001 và rb không cải thiện trong hơn 250 lần lặp:
			tau ← tau_max trên mọi cạnh;  xoá rb;  đếm lại lịch f_rb
		cập nhật K̄ nếu chưa chốt:
			nếu có con kiến đạt K̄ (phần vượt pin bằng 0):
				K_ok ← K̄;  tau_ok ← tau;  rb_ok ← rb (bs nếu rb vừa bị xoá);  bs_ok ← bs;  stall ← 0
				nếu K̄ = 1:  chốt
				ngược lại:  K̄ ← K̄ - 1;  tính lại fitness của bs, rb ở mức K̄
			ngược lại:
				stall ← stall + 1
				nếu stall ≥ G_stall:
					K̄ ← K_ok;  tau ← tau_ok;  rb ← rb_ok;  bs ← bs_ok;  chốt
					tính lại fitness của bs, rb ở mức K̄
	trả về bs nếu bs đạt mức K̄ (phần vượt pin bằng 0), ngược lại bs_ok
```

### 3.2 Giải pháp khác: NSGA-II (Non-dominated Sorting Genetic Algorithm II) cho $(K, \overline{X})$

**Đánh đổi giữa số UAV và $\overline{X}$.** Hai mục tiêu là dùng ít UAV và có $\overline{X}$ thấp. Với cùng một hoán vị, mọi cách cắt thành tối đa $K$ lộ trình vẫn là một cách cắt hợp lệ khi được dùng tối đa $K + 1$ UAV, nên $\overline{X}$ tốt nhất khi cho thêm một UAV không cao hơn. Vì vậy bớt một UAV chỉ có thể giữ nguyên hoặc làm $\overline{X}$ tăng, còn muốn $\overline{X}$ thấp hơn thì phải dùng thêm UAV: hai mục tiêu ngược nhau. Ví dụ với instance CP-ABE-BSW, $M = 6$, pin 100 kJ, $\ell = 0$ (mục 4), giải bằng MIP (3.1b): tối đa 1 UAV cho $\overline{X} = 86{,}0$ s; tối đa 2 UAV cho $60{,}8$ s; tối đa 3 UAV vẫn cho $60{,}8$ s, vì lời giải tốt nhất chỉ dùng 2 UAV.

Do $K$ chỉ nhận vài giá trị nguyên, mặt Pareto $(K, \overline{X})$ chỉ gồm vài điểm $K_{\min}, K_{\min} + 1, \dots$, mỗi điểm đi với $\overline{X}$ tốt nhất ở số UAV đó, và dừng ở $K$ mà thêm UAV không làm $\overline{X}$ giảm nữa; ở ví dụ trên là hai điểm (1 UAV; 86,0 s) và (2 UAV; 60,8 s). Mục tiêu phân cấp (2.6.4) chỉ lấy điểm đầu, $K_{\min}$; mặt Pareto cho biết mỗi UAV thêm vào đổi được bao nhiêu $\overline{X}$.

Cài ở `src/uavaoi/nsgaii.py` (`run_nsga2`), bằng DEAP như GA:

- **Cá thể:** hoán vị (như 3.1a) cùng một gen số nguyên $k$: số UAV tối đa. Khởi tạo $k = K^*$ cộng một số ngẫu nhiên trong $\{0, \dots, k_{\text{extra}}\}$, với $k_{\text{extra}} = 6$.
- **Giải mã:** $k$ được kẹp vào $[K^*, \min(n, K^* + k_{\text{extra}})]$ và ghi lại vào cá thể; phép chia tối ưu $\overline{X}$ cắt hoán vị thành **tối đa** $k$ đoạn khả thi pin (`aoi_split(inst, perm, K)`). Không ép đúng $k$ đoạn: thêm một đoạn làm $T_i$ của các nút phía sau sớm hơn nên $\overline{X} = t_{\text{end}} - \overline{T}$ có thể tăng; với "tối đa $k$", $\overline{X}$ không tăng theo $k$, đúng lập luận ở đầu mục. Cài bằng cách cho phép đoạn rỗng trong quy hoạch động.
- **Mục tiêu:** cực tiểu $(K, \overline{X})$ với $K$ là số UAV thực dùng (có thể nhỏ hơn $k$), `weights=(-1.0, -1.0)`.
- **Toán tử:** OX và đảo đoạn cho phần hoán vị (như 3.1a); lai ghép đổi $k$ của hai cha mẹ với xác suất 0,5, đột biến cộng $\pm 1$ vào $k$ với xác suất 0,5. Chọn lọc `tools.selNSGA2`, thuật toán `algorithms.eaMuPlusLambda` với $\mu = \lambda = 60$, $p_c = 0{,}8$, $p_m = 0{,}2$, 1000 thế hệ.
- **Mặt trả về:** với mỗi $K$, lời giải có $\overline{X}$ nhỏ nhất trong mọi lần đánh giá; bỏ các điểm bị trội.
- NSGA-II không có vòng hạ $\bar K$ và phần vượt pin như GA (3.1a), nên điểm đầu của mặt có thể lớn hơn $K_{\min}$: ở bài 6 nút của `tests/test_nsgaii.py`, chỉ 12/720 hoán vị cắt được thành 1 lộ trình và NSGA-II dừng ở $K = 2$ như GA ngây thơ (mỗi điểm còn lại của mặt khớp tối ưu MIP ở $K$ đó). Tham số `seeds` đưa sẵn hoán vị có $K^*$ nhỏ (ví dụ lời giải của GA) vào quần thể ban đầu với $k = K^*$; khi đó mặt bắt đầu ở $K$ của hoán vị đó.

## 4. Các thí nghiệm

**Instance Solomon** (`src/uavaoi/instance.py`, hàm `load_solomon`). Bên cạnh instance sinh ngẫu nhiên, vị trí nút có thể lấy từ benchmark Solomon [10] (`experiments/solomon-100/In/`): trạm là khách 0, lấy $M$ khách đầu; tọa độ dời để trạm về gốc rồi co giãn để 101 điểm trải đúng 1000 m theo chiều rộng nhất. Nhu cầu và cửa sổ thời gian bị bỏ qua; kích thước gói sinh như dưới đây. Chạy bằng `python experiments/exp3_aco.py --solomon c101 r101 rc101 ...` (GA và ACO cùng thời gian như Thí nghiệm 3, kết quả ở `results/exp3_solomon/`).

Kết quả trên c101, r101, rc101, $M = 100$, ESP32, mỗi file một instance (seed theo thứ tự tên file):

| Phương pháp | File | $K$ GA | $K$ ACO | $\overline{X}$ GA (s) | $\overline{X}$ ACO (s) | Thời gian (s) |
| --- | --- | --- | --- | --- | --- | --- |
| CP-ABE-BSW | c101 | 6 | 5 | 238,4 | 253,9 | 106 |
| CP-ABE-BSW | r101 | 7 | 6 | 234,9 | 233,2 | 114 |
| CP-ABE-BSW | rc101 | 7 | 5 | 227,0 | 254,4 | 120 |
| KB-ABE-GPSW | c101 | 4 | 3 | 235,8 | 211,0 | 99 |
| KB-ABE-GPSW | r101 | 4 | 3 | 240,8 | 246,8 | 89 |
| KB-ABE-GPSW | rc101 | 4 | 3 | 230,8 | 212,3 | 105 |
| KB-ABE-YCT | c101 | 4 | 3 | 216,9 | 200,0 | 103 |
| KB-ABE-YCT | r101 | 4 | 3 | 237,4 | 232,4 | 82 |
| KB-ABE-YCT | rc101 | 4 | 3 | 222,5 | 208,8 | 96 |
| NoEnc | c101 | 2 | 1 | 163,6 | 117,6 | 86 |
| NoEnc | r101 | 2 | 1 | 191,1 | 197,7 | 78 |
| NoEnc | rc101 | 3 | 1 | 182,2 | 164,1 | 111 |

Như trên instance ngẫu nhiên (4.3), ACO dùng ít UAV hơn GA ở cả 12 bài (ít hơn 1–2 UAV). Dù ít UAV hơn, $\overline{X}$ của ACO thấp hơn ở 8/12 bài; cao hơn ở r101 với KB-ABE-GPSW và NoEnc, và ở c101, rc101 với CP-ABE-BSW. Vị trí nút gom cụm (c101) có lợi nhất cho ACO: NoEnc c101 chỉ cần 1 UAV và $\overline{X}$ thấp hơn GA 28%. Mỗi file chỉ có một instance nên không kiểm định thống kê.

**Sinh dữ liệu** (`src/uavaoi/instance.py`, hàm `make_instance`). Mỗi instance là một bài toán một vòng gồm:

- **Vị trí nút:** $M$ thiết bị IoT có tọa độ $(x_i, y_i)$ lấy ngẫu nhiên đều, độc lập trong vùng $[0, 1000] \times [0, 1000]$ m. Trạm (nút $0$) đặt tại $(0, 0)$. Khoảng cách giữa các nút là khoảng cách Euclid theo phương ngang.
- **Kích thước gói:** mỗi thiết bị nhận một $L_{P,i}$ lấy ngẫu nhiên đều từ $\{16, 32, 64\}$ byte [1, mục 4].
- **Thời gian mã hóa mỗi byte:** $\tau$ của ESP32 theo phương pháp mã hóa [1, Table 3]; với NoEnc, $\tau = 0$.
- **Các tham số còn lại** lấy theo mục 2.7. Từ đó tính trước $T_i^{\text{hov}}$ theo (7)–(9) và năng lượng phục vụ $E_i^{\text{hov}} + E_i^{\text{com}}$ theo (6), (10) cho từng nút.
- **Tất cả nút đều còn sống** ($\mathcal{S}_a = \mathcal{S}$), vì đây là bài toán một vòng.
- **Tái lập:** instance thứ $\ell$ ($\ell = 0, 1, \dots$) với $M$ thiết bị được sinh bằng `numpy.random.default_rng` với seed $1000M + \ell$. Vì seed không phụ thuộc phương pháp mã hóa, các instance cùng $(M, \ell)$ có cùng tọa độ và cùng kích thước gói ở cả 4 phương pháp; chỉ $\tau$ khác nhau. Các giá trị $M$ khác nhau cho các instance độc lập với nhau.

**Kịch bản.** Một kịch bản là một tổ hợp tham số của thí nghiệm: $(M, \text{phương pháp mã hóa})$ ở Thí nghiệm 1 và 3, $(\text{pin UAV}, \text{phương pháp mã hóa}, M)$ ở Thí nghiệm 2. Mỗi kịch bản gồm nhiều instance $\ell = 0, 1, \dots$; mỗi dòng của bảng kết quả là một kịch bản, số liệu tổng hợp trên các instance của nó.

**Phép chia.** Thí nghiệm 1 và 2 chạy GA với cả ba phép chia; từ Thí nghiệm 3 trở đi mọi bộ giải dùng phép chia tối ưu $\overline{X}$.

### 4.1 Thí nghiệm 1: so sánh phép chia

**Mục đích.** Đo tác dụng của việc hạ dần $\bar K$ (GA so với GA ngây thơ) lên số UAV, và của phép chia lên $\overline{X}$ ở $K$ đạt được, trên bài toán cỡ $M = 40$–$120$.

**Thiết lập.**

- Bài toán một vòng, ESP32, 4 phương pháp mã hóa, $M \in \{40, 60, 80, 100, 120\}$: $5 \times 4 = 20$ kịch bản, mỗi kịch bản 15 instance (seed như trên), tổng 300 instance. GA tham số như 3.1a.
- Năm cấu hình, ghép cặp cùng instance và cùng seed GA ($100000M + 1000 \cdot \text{chỉ số phương pháp} + \ell$):
    - GA, phép chia tham lam;
    - GA, phép chia cân bằng năng lượng;
    - GA, phép chia tối ưu $\overline{X}$;
    - GA ngây thơ, phép chia tối ưu $\overline{X}$;
    - GA chỉ $\overline{X}$, phép chia tham lam.
- Đo $K$, $\overline{X}$, thời gian; kiểm định Wilcoxon theo cặp cho $\overline{X}$ trên các cặp cùng $K$.
- Lệnh chạy: `python experiments/exp1_split.py --instances 15`. Kết quả ở `results/exp1_target/` (runs.csv, convergence.csv, summary.csv, aoi_K_vs_M.png).

**Kết quả: số UAV.** Trung bình trên 15 instance; GA ở bảng này dùng phép chia tối ưu $\overline{X}$. "Ít UAV hơn GA ngây thơ" là số instance GA dùng ít UAV hơn GA ngây thơ.

| Phương pháp | $M$ | $K$ GA chỉ $\overline{X}$ | $K$ GA ngây thơ | $K$ GA | $\overline{X}$ GA chỉ $\overline{X}$ (s) | $\overline{X}$ GA ngây thơ (s) | $\overline{X}$ GA (s) | Ít UAV hơn GA ngây thơ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CP-ABE-BSW | 40 | 4,20 | 3,80 | 3,00 | 202,5 | 197,6 | 223,6 | 12/15 |
| CP-ABE-BSW | 60 | 6,20 | 5,20 | 4,73 | 207,6 | 209,3 | 220,8 | 7/15 |
| CP-ABE-BSW | 80 | 8,20 | 7,13 | 6,20 | 214,9 | 211,9 | 226,6 | 12/15 |
| CP-ABE-BSW | 100 | 10,00 | 8,73 | 7,73 | 218,9 | 227,2 | 232,0 | 12/15 |
| CP-ABE-BSW | 120 | 12,33 | 10,33 | 9,53 | 222,5 | 229,7 | 232,1 | 12/15 |
| KB-ABE-GPSW | 40 | 3,27 | 2,47 | 2,00 | 192,3 | 190,5 | 207,5 | 7/15 |
| KB-ABE-GPSW | 60 | 4,73 | 3,87 | 3,00 | 201,0 | 197,1 | 218,8 | 13/15 |
| KB-ABE-GPSW | 80 | 6,27 | 5,00 | 4,00 | 208,6 | 200,3 | 221,7 | 15/15 |
| KB-ABE-GPSW | 100 | 7,53 | 6,00 | 5,07 | 213,8 | 217,6 | 226,7 | 14/15 |
| KB-ABE-GPSW | 120 | 9,13 | 7,33 | 6,07 | 219,9 | 224,1 | 233,5 | 14/15 |
| KB-ABE-YCT | 40 | 3,07 | 2,20 | 2,00 | 190,9 | 198,5 | 202,6 | 3/15 |
| KB-ABE-YCT | 60 | 4,80 | 3,47 | 3,00 | 200,7 | 203,7 | 212,2 | 7/15 |
| KB-ABE-YCT | 80 | 6,00 | 4,73 | 4,00 | 208,6 | 201,2 | 217,0 | 11/15 |
| KB-ABE-YCT | 100 | 7,20 | 5,87 | 5,00 | 212,8 | 215,1 | 224,0 | 12/15 |
| KB-ABE-YCT | 120 | 9,07 | 7,07 | 6,00 | 219,5 | 221,7 | 232,5 | 13/15 |
| NoEnc | 40 | 2,33 | 1,80 | 1,00 | 169,8 | 134,3 | 142,6 | 12/15 |
| NoEnc | 60 | 3,53 | 2,47 | 2,00 | 177,8 | 164,5 | 161,8 | 7/15 |
| NoEnc | 80 | 4,33 | 3,13 | 2,60 | 189,3 | 180,0 | 179,4 | 8/15 |
| NoEnc | 100 | 5,47 | 3,87 | 3,00 | 194,7 | 188,2 | 199,8 | 12/15 |
| NoEnc | 120 | 6,53 | 4,73 | 3,87 | 206,6 | 192,2 | 205,2 | 12/15 |

**Kết quả: phép chia ở cùng $K$.** Ở cả 300 instance, GA + chia tham lam, GA + chia cân bằng và GA + chia tối ưu $\overline{X}$ cho cùng $K$, nên $\overline{X}$ của ba cấu hình so trực tiếp được trên từng instance. Ba cột $\overline{X}$ ghi trung bình ± độ lệch chuẩn trên 15 instance của kịch bản. Sáu cột còn lại so GA + chia tối ưu $\overline{X}$ với GA + chia tham lam và với GA + chia cân bằng: "giảm" là mức giảm $\overline{X}$ tính theo % $\overline{X}$ của cấu hình đem so, trung bình trên 15 instance; "thắng" là số instance GA + chia tối ưu $\overline{X}$ cho $\overline{X}$ nhỏ hơn; "p" là p-value của kiểm định hạng có dấu Wilcoxon theo cặp, hai phía, trên 15 cặp $\overline{X}$.

| Phương pháp | $M$ | $\overline{X}$ GA + chia tham lam (s) | $\overline{X}$ GA + chia cân bằng (s) | $\overline{X}$ GA + chia tối ưu $\overline{X}$ (s) | Giảm so với chia tham lam | Thắng so với chia tham lam | p so với chia tham lam | Giảm so với chia cân bằng | Thắng so với chia cân bằng | p so với chia cân bằng |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CP-ABE-BSW | 40 | 224,8 ± 11,4 | 226,8 ± 8,8 | 223,6 ± 10,8 | 0,48% | 6/15 | 0,327 | 1,44% | 8/15 | 0,050 |
| CP-ABE-BSW | 60 | 222,5 ± 10,9 | 227,1 ± 9,5 | 220,8 ± 11,9 | 0,77% | 8/15 | 0,182 | 2,80% | 14/15 | 0,002 |
| CP-ABE-BSW | 80 | 230,1 ± 7,5 | 228,9 ± 9,2 | 226,6 ± 9,1 | 1,48% | 9/15 | 0,060 | 0,95% | 9/15 | 0,303 |
| CP-ABE-BSW | 100 | 232,8 ± 4,8 | 234,3 ± 5,0 | 232,0 ± 6,1 | 0,35% | 5/15 | 0,799 | 0,98% | 9/15 | 0,135 |
| CP-ABE-BSW | 120 | 234,5 ± 5,0 | 235,5 ± 4,5 | 232,1 ± 6,4 | 0,99% | 8/15 | 0,155 | 1,40% | 11/15 | 0,048 |
| KB-ABE-GPSW | 40 | 206,8 ± 6,2 | 208,9 ± 10,7 | 207,5 ± 7,0 | -0,37% | 7/15 | 0,683 | 0,56% | 8/15 | 0,978 |
| KB-ABE-GPSW | 60 | 219,6 ± 8,5 | 223,3 ± 7,6 | 218,8 ± 7,2 | 0,34% | 8/15 | 0,507 | 1,95% | 8/15 | 0,208 |
| KB-ABE-GPSW | 80 | 227,3 ± 6,5 | 225,6 ± 5,7 | 221,7 ± 8,8 | 2,48% | 9/15 | 0,008 | 1,75% | 8/15 | 0,074 |
| KB-ABE-GPSW | 100 | 230,3 ± 5,1 | 230,2 ± 5,9 | 226,7 ± 7,3 | 1,56% | 10/15 | 0,046 | 1,47% | 9/15 | 0,169 |
| KB-ABE-GPSW | 120 | 235,2 ± 6,0 | 239,4 ± 5,9 | 233,5 ± 7,3 | 0,71% | 6/15 | 0,530 | 2,43% | 12/15 | 0,005 |
| KB-ABE-YCT | 40 | 203,5 ± 11,3 | 199,2 ± 9,2 | 202,6 ± 12,3 | 0,19% | 7/15 | 0,978 | -1,97% | 8/15 | 0,454 |
| KB-ABE-YCT | 60 | 213,1 ± 5,6 | 213,2 ± 8,9 | 212,2 ± 9,2 | 0,38% | 9/15 | 0,510 | 0,43% | 6/15 | 0,890 |
| KB-ABE-YCT | 80 | 223,2 ± 5,0 | 221,6 ± 6,7 | 217,0 ± 10,5 | 2,79% | 10/15 | 0,048 | 2,05% | 10/15 | 0,121 |
| KB-ABE-YCT | 100 | 226,1 ± 8,2 | 231,0 ± 6,3 | 224,0 ± 8,8 | 0,86% | 8/15 | 0,347 | 3,01% | 14/15 | 0,004 |
| KB-ABE-YCT | 120 | 232,8 ± 7,1 | 236,3 ± 4,3 | 232,5 ± 6,6 | 0,10% | 7/15 | 0,875 | 1,65% | 11/15 | 0,003 |
| NoEnc | 40 | 142,6 ± 12,1 | 142,6 ± 12,1 | 142,6 ± 12,1 | 0,00% | 0/15 | – | 0,00% | 0/15 | – |
| NoEnc | 60 | 177,4 ± 10,6 | 169,2 ± 19,8 | 161,8 ± 10,3 | 8,36% | 11/15 | 0,005 | 2,99% | 11/15 | 0,229 |
| NoEnc | 80 | 195,0 ± 9,6 | 198,1 ± 15,4 | 179,4 ± 11,8 | 7,89% | 13/15 | 3,1e-04 | 9,29% | 15/15 | 6,1e-05 |
| NoEnc | 100 | 202,8 ± 6,5 | 207,9 ± 6,6 | 199,8 ± 8,3 | 1,42% | 9/15 | 0,277 | 3,82% | 12/15 | 0,018 |
| NoEnc | 120 | 211,0 ± 7,6 | 217,4 ± 6,0 | 205,2 ± 9,2 | 2,72% | 11/15 | 0,022 | 5,49% | 12/15 | 0,002 |

![X̄ và K theo M](../results/exp1_target/aoi_K_vs_M.png)

**Nhận xét.**

- **GA giảm số UAV.** GA dùng ít UAV hơn GA chỉ $\overline{X}$ ở 300/300 instance, trung bình ít hơn 1,1–3,1 UAV, tăng theo $M$; và ít UAV hơn GA ngây thơ ở 215/300 instance, trung bình ít hơn 0,2–1,3 UAV. Không instance nào GA dùng nhiều UAV hơn.
- **Ít UAV hơn thì $\overline{X}$ thường cao hơn.** Với ba phương pháp ABE, $\overline{X}$ của GA cao hơn GA chỉ $\overline{X}$ 4–10,5% trung bình; NoEnc $M = 100$ cao hơn 2,8%. NoEnc ở $M = 40, 60, 80, 120$ thì ngược lại: $\overline{X}$ thấp hơn dù dùng ít UAV hơn, trung bình 15,2%, 9,0%, 5,2%, 0,6%, ở 14/15, 15/15, 12/15 và 9/15 instance; ở $M = 40$, 1 UAV cho $\overline{X} = 142{,}6$ s so với $169{,}8$ s của 2,33 UAV trung bình. GA ngây thơ dùng nhiều UAV hơn và có $\overline{X}$ trung bình thấp hơn GA ở 18/20 kịch bản (trừ NoEnc $M = 60, 80$); trên 85 instance hai cấu hình cùng $K$, GA cho $\overline{X}$ thấp hơn ở 48, cao hơn ở 37, trung bình thấp hơn 2,9%.
- **Phép chia tối ưu $\overline{X}$ trong GA** (bảng phép chia ở cùng $K$).
    - **So với chia tham lam:** $\overline{X}$ trung bình giảm ở 18/20 kịch bản, nhiều nhất 8,4% (NoEnc, $M = 60$). Ở 6/20 kịch bản có $p < 0{,}05$: nếu hai phép chia thật sự cho $\overline{X}$ như nhau, xác suất gặp chênh lệch lớn cỡ này dưới 5%.
    - **So với chia cân bằng:** $\overline{X}$ trung bình giảm ở 18/20 kịch bản, nhiều nhất 9,3% (NoEnc, $M = 80$); $p < 0{,}05$ ở 8/20 kịch bản.
    - **Hiệu chỉnh cho 20 lần kiểm định.** Giả sử ở cả 20 kịch bản, chia tối ưu $\overline{X}$ thật ra không hơn phép chia đem so. Mỗi kịch bản vẫn có 5% khả năng cho $p < 0{,}05$ chỉ do may rủi, nên khi kiểm cả 20 kịch bản, khả năng có ít nhất một kịch bản "có ý nghĩa" mà thật ra không có gì là $1 - 0{,}95^{20} \approx 64\%$ (nếu 20 kiểm định độc lập). Vì vậy con số 6/20 hay 8/20 ở trên chưa đủ để tin từng kịch bản riêng lẻ. Hiệu chỉnh Bonferroni đòi mỗi kịch bản đạt $p < 0{,}05 / 20 = 0{,}0025$; khi đó khả năng có ít nhất một kịch bản có ý nghĩa giả không quá $20 \times 0{,}0025 = 5\%$. Với ngưỡng 0,0025, so với chia tham lam còn 1 kịch bản có ý nghĩa (NoEnc, $M = 80$, $p = 3{,}1 \times 10^{-4}$); so với chia cân bằng còn 3 kịch bản (CP-ABE-BSW $M = 60$, NoEnc $M = 80$, NoEnc $M = 120$).
    - **NoEnc, $M = 40$:** mọi instance chỉ cần 1 UAV. Với một UAV, cả hoán vị là một lộ trình, không có chỗ cắt, nên ba phép chia cho cùng lời giải; bảng ghi mức giảm 0% và không có p.
- **Chia cân bằng không hơn chia tham lam trong GA.** $\overline{X}$ của chia cân bằng cao hơn chia tham lam ở 13/20 kịch bản (có ý nghĩa ở CP-ABE-BSW $M = 60$ và KB-ABE-GPSW $M = 120$), thấp hơn ở 6/20 kịch bản, không kịch bản nào thấp hơn có ý nghĩa. Cùng với việc chia tối ưu $\overline{X}$ thấp hơn chia cân bằng ở 18/20 kịch bản, điều này cho thấy riêng việc chia đều tải không làm giảm $\overline{X}$; lợi ích của chia tối ưu $\overline{X}$ đến từ việc tối ưu đúng $\overline{X}$.
- **Thời gian.** Ba cấu hình GA chạy tuần tự trên cùng máy cho mỗi instance: một lượt GA trung bình 62 s (tham lam), 73 s (cân bằng), 139 s (tối ưu $\overline{X}$).

### 4.2 Thí nghiệm 2: GA so với MIP phân cấp

**Mục đích.** Đo GA có đạt $K_{\min}$ không và $\overline{X}$ của GA cách tối ưu bao xa ở $K_{\min}$.

**Thiết lập.**

- Bài toán một vòng, ESP32, CP-ABE-BSW và NoEnc, $M \in \{5, 6, 7, 8\}$, pin 100 kJ và 40 kJ: $2 \times 2 \times 4 = 16$ kịch bản, mỗi kịch bản 10 instance (seed $1000M + \ell$), tổng 160 instance.
- MIP phân cấp (3.1b): giải $\bar K = 1, 2, \dots$ đến $\bar K$ đầu tiên có lời giải; các $\bar K$ nhỏ hơn phải được chứng minh không khả thi. Giới hạn 600 s mỗi lần giải.
- GA (tham số như 3.1a, cùng seed cho mọi cấu hình trong một instance) với ba phép chia; đối chứng GA ngây thơ (3.1a), phép chia tối ưu $\overline{X}$.
- **Gap của GA** ở một instance: $\overline{X}$ của lời giải GA cao hơn $\overline{X}$ tối ưu ở $K_{\min}$ (do MIP tìm) bao nhiêu phần trăm, $(\overline{X}_{\text{GA}} - \overline{X}_{\text{MIP}}) / \overline{X}_{\text{MIP}}$. GA **đạt tối ưu** khi gap dưới 0,01%, tức nằm trong dung sai tối ưu của MIP (3.1b).
- Bảng kết quả, mỗi dòng là một kịch bản: $K_{\min}$ trung bình trên 10 instance; thời gian MIP là tổng thời gian các lần giải $\bar K = 1, \dots, K_{\min}$ của một instance, trung bình và lớn nhất trên 10 instance; bốn cột cuối là bốn cấu hình GA, mỗi giá trị ghi dạng "số instance đạt tối ưu / 10 (gap trung bình trên 10 instance)", ví dụ 8/10 (0,27%).
- Lệnh chạy: `python experiments/exp2_mip.py`. Kết quả ở `results/exp2_target/` (runs.csv, summary.csv, kmin_gap_time.png).

**Kết quả.** MIP giải 203 lần: 160 lần tối ưu ở $K_{\min}$, 43 lần chứng minh không khả thi, không lần nào hết giờ, nên $K_{\min}$ của cả 160 instance là chắc chắn. Mọi cấu hình GA đạt $K_{\min}$ ở cả 160 instance.

| Pin (kJ) | Phương pháp | $M$ | $K_{\min}$ trung bình | Thời gian MIP trung bình / lớn nhất (s) | GA + chia tham lam | GA + chia cân bằng | GA + chia tối ưu $\overline{X}$ | GA ngây thơ + chia tối ưu $\overline{X}$ |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 100 | CP-ABE-BSW | 5 | 1,0 | 0,39 / 0,50 | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) |
| 100 | CP-ABE-BSW | 6 | 1,0 | 1,94 / 2,51 | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) |
| 100 | CP-ABE-BSW | 7 | 1,0 | 15,78 / 19,32 | 8/10 (0,27%) | 8/10 (0,27%) | 8/10 (0,27%) | 8/10 (0,27%) |
| 100 | CP-ABE-BSW | 8 | 1,0 | 152,41 / 219,20 | 7/10 (0,44%) | 7/10 (0,44%) | 7/10 (0,44%) | 7/10 (0,44%) |
| 100 | NoEnc | 5 | 1,0 | 0,26 / 0,42 | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) |
| 100 | NoEnc | 6 | 1,0 | 1,05 / 1,61 | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) |
| 100 | NoEnc | 7 | 1,0 | 7,03 / 10,45 | 9/10 (0,49%) | 9/10 (0,49%) | 9/10 (0,49%) | 9/10 (0,49%) |
| 100 | NoEnc | 8 | 1,0 | 28,70 / 57,50 | 9/10 (2,02%) | 9/10 (2,02%) | 9/10 (2,02%) | 9/10 (2,02%) |
| 40 | CP-ABE-BSW | 5 | 1,8 | 0,55 / 0,77 | 9/10 (0,18%) | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) |
| 40 | CP-ABE-BSW | 6 | 2,0 | 1,63 / 2,32 | 10/10 (0,00%) | 9/10 (0,03%) | 10/10 (0,00%) | 8/10 (0,56%) |
| 40 | CP-ABE-BSW | 7 | 2,2 | 6,80 / 8,54 | 3/10 (2,14%) | 2/10 (3,28%) | 4/10 (1,71%) | 6/10 (1,10%) |
| 40 | CP-ABE-BSW | 8 | 2,3 | 24,36 / 48,30 | 6/10 (2,48%) | 5/10 (2,76%) | 4/10 (3,12%) | 6/10 (2,91%) |
| 40 | NoEnc | 5 | 1,0 | 0,34 / 0,56 | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) |
| 40 | NoEnc | 6 | 1,0 | 0,92 / 1,72 | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) | 10/10 (0,00%) |
| 40 | NoEnc | 7 | 1,0 | 5,82 / 8,27 | 8/10 (2,04%) | 8/10 (2,04%) | 8/10 (2,04%) | 9/10 (1,21%) |
| 40 | NoEnc | 8 | 1,0 | 18,08 / 39,12 | 8/10 (3,17%) | 8/10 (3,17%) | 8/10 (3,17%) | 10/10 (0,00%) |

**Nhận xét.**

- **$K$: chưa phân biệt được các cấu hình.** Ở $M \le 8$ cả bốn cấu hình đều đạt $K_{\min}$, kể cả GA ngây thơ; tác dụng của việc hạ dần $\bar K$ phải đo ở $M$ lớn (4.1).
- **Khi $K_{\min} = 1$ các phép chia trùng nhau.** Pin 100 kJ và NoEnc pin 40 kJ cho $K_{\min} = 1$: mọi phép chia cho cùng một lộ trình, nên ba cấu hình GA cho cùng kết quả; ở pin 100 kJ GA ngây thơ cũng cho cùng kết quả.
- **Khi $K_{\min} = 1$, gap còn lại là của bộ tìm kiếm.** Ở $M = 8$, NoEnc, một instance có gap 20,3% dù số lần giải mã của GA (khoảng 50 500 = 60 + 1000 thế hệ × 60 cá thể × 0,84; cá thể không bị lai ghép hay đột biến, xác suất $(1 - 0{,}8)(1 - 0{,}2) = 0{,}16$, không được đánh giá lại, 3.1a) lớn hơn số hoán vị ($8! = 40\,320$). Ở các kịch bản có $K_{\min} = 1$, gap tăng theo $M$ (0 ở $M \le 6$, tới 2–3% trung bình ở $M = 7, 8$).
- **Giữa các phép chia khi $K_{\min} \ge 2$** (CP-ABE-BSW, pin 40 kJ), chưa có phép chia nào hơn hẳn: thứ hạng theo số instance đạt tối ưu đổi giữa các $M$.
- **Thời gian MIP** tăng nhanh theo $M$: trung bình 0,3–0,6 s ở $M = 5$, tới 152 s (tối đa 219 s) ở $M = 8$, CP-ABE-BSW, pin 100 kJ.

### 4.3 Thí nghiệm 3: so sánh bộ tìm kiếm

**Mục đích.** So sánh GA (3.1a) và ACO (3.1c) về $K$ và $\overline{X}$ khi hai bộ giải chạy cùng thời gian.

**Thiết lập.**

- Các kịch bản và instance của Thí nghiệm 1: ESP32, 4 phương pháp mã hóa, $M \in \{40, 60, 80, 100, 120\}$, mỗi kịch bản 15 instance, tổng 300 instance. Cả hai bộ giải dùng phép chia tối ưu $\overline{X}$ và cùng seed như Thí nghiệm 1.
- Trên mỗi instance, GA (tham số như 3.1a, 1000 thế hệ) chạy trước; ACO (tham số như 3.1c, tối đa 1000 lần lặp) chạy sau trong cùng tiến trình, dừng khi đã chạy hết thời gian GA vừa dùng trên instance đó. GA cho đúng $K$ và $\overline{X}$ của cấu hình GA + chia tối ưu $\overline{X}$ ở Thí nghiệm 1 trên cả 300 instance.
- Đo $K$, $\overline{X}$, thời gian, số lần lặp của ACO; kiểm định Wilcoxon theo cặp cho $\overline{X}$ trên các cặp cùng $K$.
- Lệnh chạy: `python experiments/exp3_aco.py` (chia job bằng `--insts`). Kết quả ở `results/exp3_aco/` (runs.csv, convergence.csv, summary.csv, aoi_K_vs_M.png).

**Kết quả: số UAV.** Trung bình trên 15 instance. $\overline{X}$ ghi trung bình ± độ lệch chuẩn. "Ít UAV hơn GA" là số instance ACO dùng ít UAV hơn GA. "Thời gian" là thời gian chạy trung bình của một bộ giải trên một instance, bằng nhau ở hai bộ giải. "Lần lặp ACO" là số lần lặp ACO chạy được trong thời gian đó, trung bình (nhỏ nhất–lớn nhất).

| Phương pháp | $M$ | $K$ GA | $K$ ACO | $\overline{X}$ GA (s) | $\overline{X}$ ACO (s) | Ít UAV hơn GA | Thời gian (s) | Lần lặp ACO |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CP-ABE-BSW | 40 | 3,00 | 2,93 | 223,6 ± 10,8 | 198,7 ± 15,2 | 1/15 | 69 | 511 (396–868) |
| CP-ABE-BSW | 60 | 4,73 | 3,87 | 220,8 ± 11,9 | 228,2 ± 16,9 | 13/15 | 97 | 372 (320–458) |
| CP-ABE-BSW | 80 | 6,20 | 4,80 | 226,6 ± 9,1 | 242,3 ± 13,3 | 15/15 | 127 | 300 (230–389) |
| CP-ABE-BSW | 100 | 7,73 | 5,80 | 232,0 ± 6,1 | 251,2 ± 12,3 | 15/15 | 168 | 259 (205–309) |
| CP-ABE-BSW | 120 | 9,53 | 6,80 | 232,1 ± 6,4 | 260,6 ± 7,3 | 15/15 | 250 | 284 (198–571) |
| KB-ABE-GPSW | 40 | 2,00 | 2,00 | 207,5 ± 7,0 | 168,6 ± 5,8 | 0/15 | 66 | 414 (306–544) |
| KB-ABE-GPSW | 60 | 3,00 | 2,00 | 218,8 ± 7,2 | 227,2 ± 16,1 | 15/15 | 83 | 466 (356–586) |
| KB-ABE-GPSW | 80 | 4,00 | 3,00 | 221,7 ± 8,8 | 205,3 ± 8,3 | 15/15 | 113 | 323 (228–441) |
| KB-ABE-GPSW | 100 | 5,07 | 3,00 | 226,7 ± 7,3 | 242,2 ± 6,4 | 15/15 | 154 | 330 (282–420) |
| KB-ABE-GPSW | 120 | 6,07 | 3,80 | 233,5 ± 7,3 | 240,5 ± 21,2 | 15/15 | 196 | 290 (219–475) |
| KB-ABE-YCT | 40 | 2,00 | 2,00 | 202,6 ± 12,3 | 161,9 ± 5,5 | 0/15 | 66 | 386 (297–461) |
| KB-ABE-YCT | 60 | 3,00 | 2,00 | 212,2 ± 9,2 | 214,0 ± 15,2 | 15/15 | 86 | 483 (376–588) |
| KB-ABE-YCT | 80 | 4,00 | 2,53 | 217,0 ± 10,5 | 229,0 ± 33,7 | 15/15 | 116 | 379 (271–534) |
| KB-ABE-YCT | 100 | 5,00 | 3,00 | 224,0 ± 8,8 | 227,7 ± 5,2 | 15/15 | 153 | 337 (266–399) |
| KB-ABE-YCT | 120 | 6,00 | 3,13 | 232,5 ± 6,6 | 261,7 ± 16,5 | 15/15 | 195 | 325 (263–442) |
| NoEnc | 40 | 1,00 | 1,00 | 142,6 ± 12,1 | 118,0 ± 7,1 | 0/15 | 60 | 187 (142–242) |
| NoEnc | 60 | 2,00 | 1,00 | 161,8 ± 10,3 | 140,9 ± 6,6 | 15/15 | 89 | 108 (82–136) |
| NoEnc | 80 | 2,60 | 1,00 | 179,4 ± 11,8 | 166,0 ± 8,8 | 15/15 | 123 | 148 (101–195) |
| NoEnc | 100 | 3,00 | 1,00 | 199,8 ± 8,3 | 180,8 ± 7,2 | 15/15 | 135 | 189 (100–289) |
| NoEnc | 120 | 3,87 | 1,00 | 205,2 ± 9,2 | 200,4 ± 4,7 | 15/15 | 198 | 436 (243–716) |

**Kết quả: $\overline{X}$ ở cùng $K$.** Chỉ gồm các kịch bản có instance mà GA và ACO cùng $K$. "Cùng $K$" là số instance như vậy; hai cột $\overline{X}$ ghi trung bình ± độ lệch chuẩn trên các instance đó. "Giảm" là mức giảm $\overline{X}$ của ACO tính theo % $\overline{X}$ của GA, trung bình trên các instance cùng $K$; "thắng" là số instance ACO cho $\overline{X}$ nhỏ hơn; "p" là p-value của kiểm định hạng có dấu Wilcoxon theo cặp, hai phía.

| Phương pháp | $M$ | Cùng $K$ | $\overline{X}$ GA (s) | $\overline{X}$ ACO (s) | Giảm | Thắng | p |
| --- | --- | --- | --- | --- | --- | --- | --- |
| CP-ABE-BSW | 40 | 14 | 224,7 ± 10,3 | 195,4 ± 9,0 | 12,96% | 14/14 | 1,2e-04 |
| CP-ABE-BSW | 60 | 2 | 241,6 ± 8,3 | 207,9 ± 4,8 | 13,92% | 2/2 | 0,5 |
| KB-ABE-GPSW | 40 | 15 | 207,5 ± 7,0 | 168,6 ± 5,8 | 18,67% | 15/15 | 6,1e-05 |
| KB-ABE-YCT | 40 | 15 | 202,6 ± 12,3 | 161,9 ± 5,5 | 19,93% | 15/15 | 6,1e-05 |
| NoEnc | 40 | 15 | 142,6 ± 12,1 | 118,0 ± 7,1 | 16,88% | 15/15 | 6,1e-05 |

![X̄ và K theo M, GA và ACO](../results/exp3_aco/aoi_K_vs_M.png)

**Nhận xét.**

- **ACO giảm số UAV.** ACO dùng ít UAV hơn GA ở 239/300 instance, không instance nào nhiều hơn. Từ $M = 80$ trở lên, ACO ít UAV hơn ở mọi instance, mỗi instance ít hơn 1–4 UAV; ở $M = 120$ trung bình ít hơn 2,3–2,9 UAV. Với NoEnc, ACO chỉ cần 1 UAV ở mọi instance từ $M = 40$ đến $120$, trong khi GA cần trung bình 2,0–3,87 UAV ở $M = 60$–$120$.
- **Cùng $K$ thì ACO cho $\overline{X}$ thấp hơn ở mọi instance.** Trên 61 instance cùng $K$ (bảng thứ hai), ACO thấp hơn ở cả 61. Ở $M = 40$, mức giảm trung bình 13,0–19,9% $\overline{X}$ của GA, $p \le 1{,}2 \times 10^{-4}$ ở cả bốn phương pháp, dưới ngưỡng Bonferroni $0{,}05 / 20 = 0{,}0025$ (4.1).
- **Ít UAV hơn thì $\overline{X}$ thường cao hơn, trừ NoEnc.** Trên 239 instance ACO ít UAV hơn, $\overline{X}$ của ACO cao hơn GA ở 135 và thấp hơn ở 104. CP-ABE-BSW ở $M = 60$–$120$ cao hơn 6,2–12,4% trung bình. NoEnc ở $M = 60$–$120$ thấp hơn 2,2–12,7% trung bình dù dùng 1 UAV; KB-ABE-GPSW $M = 80$ thấp hơn ở 15/15 instance, trung bình 7,4%.
- **Số lần lặp.** Trong thời gian GA chạy đủ 1000 thế hệ (trung bình 60–250 s mỗi instance), ACO chạy được trung bình 108–511 lần lặp, vì mọi con kiến đều chạy local search.
- **Kết quả so hai bộ giải nguyên gói.** ACO có local search cho mọi con kiến, bồi đắp vết mùi theo lời giải tốt nhất ($ib$, $rb$, $bs$) và khởi đầu từ lời giải nearest-neighbor; GA (3.1a) không có local search, thay toàn bộ quần thể mỗi thế hệ, không giữ cá thể tốt nhất, và khởi đầu từ quần thể ngẫu nhiên. Thí nghiệm này không tách riêng phần đóng góp của từng thành phần.

### 4.4 Thí nghiệm 4: NSGA-II

**Mục đích.** Vẽ mặt Pareto $(K, \overline{X})$ (3.2) và trả lời câu hỏi thêm một UAV thì $\overline{X}$ giảm được bao nhiêu; đặt lời giải của GA và ACO với mục tiêu phân cấp lên cùng hình.

**Thiết lập.**

- ESP32, 4 phương pháp mã hóa, $M \in \{40, 80, 120\}$, mỗi kịch bản 5 instance (instance và seed như Thí nghiệm 1), tổng 60 instance. NSGA-II tham số như 3.2 (1000 thế hệ), $k_{\text{extra}} = 12$.
- Trên mỗi instance, GA (3.1a, phép chia tối ưu $\overline{X}$, cùng seed nên cho đúng lời giải của Thí nghiệm 1) chạy trước; hoán vị của GA được đưa sẵn vào quần thể ban đầu của NSGA-II (`seeds`), vì tự NSGA-II không có vòng hạ $\bar K$ và chạy thử không có GA cho mặt luôn bắt đầu ở $K$ của GA cộng 1. Điểm ACO (Thí nghiệm 3) đọc từ `runs.csv` của thí nghiệm đó.
- Hypervolume tính riêng từng instance với điểm tham chiếu $(\max K + 1,\; 1{,}1 \max \overline{X})$ trên mọi điểm của instance (mặt NSGA-II, GA, ACO). "Thêm một UAV" là mức giảm $\overline{X}$ (s và %) từ điểm đầu đến điểm thứ hai của mặt, chia cho chênh lệch $K$. Cột `capped` đánh dấu mặt có điểm $K$ lớn nhất chạm trần $K^* + k_{\text{extra}}$; khi đó mặt có thể bị cắt cụt ở phía $K$ lớn.
- Lệnh chạy: `python experiments/exp4_nsgaii.py --k-extra 12`. Kết quả ở `results/exp4_nsgaii/` (fronts.csv, summary.csv, pareto_<phương pháp>.png).

**Kết quả.** Trung bình trên 5 instance. "$K_{\min}$" là $K$ nhỏ nhất trên mặt NSGA-II; "Số điểm" là số điểm của mặt; "Thêm một UAV" là mức giảm $\overline{X}$ từ điểm đầu sang điểm thứ hai của mặt; HV là hypervolume; "Chạm trần" là số instance có mặt chạm $K^* + k_{\text{extra}}$; "Thời gian" là thời gian NSGA-II trên một instance (không tính GA).

| Phương pháp | $M$ | $K_{\min}$ NSGA-II | $K$ GA | $K$ ACO | Số điểm | Thêm một UAV (s) | Thêm một UAV (%) | HV NSGA-II | HV GA | HV ACO | Chạm trần | Thời gian (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CP-ABE-BSW | 40 | 3,0 | 3,0 | 2,8 | 11,6 | 41,2 | 19,0% | 1801 | 399 | 553 | 1/5 | 265 |
| CP-ABE-BSW | 80 | 6,0 | 6,0 | 4,6 | 12,8 | 15,2 | 6,8% | 1797 | 698 | 385 | 3/5 | 717 |
| CP-ABE-BSW | 120 | 9,8 | 9,8 | 6,8 | 11,0 | 8,0 | 3,6% | 1565 | 803 | 438 | 2/5 | 1780 |
| KB-ABE-GPSW | 40 | 2,0 | 2,0 | 2,0 | 12,6 | 51,7 | 25,7% | 1812 | 277 | 814 | 2/5 | 321 |
| KB-ABE-GPSW | 80 | 4,0 | 4,0 | 3,0 | 12,6 | 30,3 | 13,8% | 1608 | 300 | 550 | 4/5 | 678 |
| KB-ABE-GPSW | 120 | 6,0 | 6,0 | 3,8 | 13,6 | 12,0 | 5,3% | 1727 | 533 | 444 | 5/5 | 1697 |
| KB-ABE-YCT | 40 | 2,0 | 2,0 | 2,0 | 11,6 | 50,7 | 25,9% | 1573 | 249 | 730 | 2/5 | 292 |
| KB-ABE-YCT | 80 | 4,0 | 4,0 | 2,4 | 13,0 | 23,0 | 10,8% | 1998 | 728 | 451 | 4/5 | 741 |
| KB-ABE-YCT | 120 | 6,0 | 6,0 | 3,2 | 12,8 | 12,1 | 5,3% | 1950 | 807 | 486 | 5/5 | 1451 |
| NoEnc | 40 | 1,0 | 1,0 | 1,0 | 6,6 | 50,7 | 37,7% | 614 | 102 | 292 | 0/5 | 208 |
| NoEnc | 80 | 2,6 | 2,6 | 1,0 | 12,2 | 31,1 | 18,5% | 1360 | 249 | 486 | 2/5 | 667 |
| NoEnc | 120 | 4,0 | 4,0 | 1,0 | 13,0 | 17,2 | 8,8% | 1479 | 303 | 429 | 3/5 | 1537 |

![Mặt Pareto, KB-ABE-YCT](../results/exp4_nsgaii/pareto_KB-ABE-YCT.png)

**Nhận xét.**

- **Thêm UAV giảm $\overline{X}$ mạnh ở UAV đầu, rồi chậm dần.** Thêm một UAV so với $K_{\min}$ giảm $\overline{X}$ 15–40% ở $M = 40$, 5–29% ở $M = 80$ và 2–12% ở $M = 120$ (theo từng instance). Mặt giảm đều đến $K$ lớn: KB-ABE-YCT $M = 40$ instance 0 đi từ 195,8 s ở $K = 2$ xuống 61,4 s ở $K = 12$; ở $M = 120$ instance 0 đi từ 221,4 s ở $K = 6$ xuống 101,1 s ở $K = 19$. Đánh đổi giữa số UAV và $\overline{X}$ vì vậy kéo dài trên cả khoảng $K$ khảo sát, không có điểm gãy rõ.
- **$K_{\min}$ của NSGA-II bằng $K$ của GA ở cả 60 instance**, nhờ đưa hoán vị GA vào quần thể ban đầu. Tại $K_{\min}$, $\overline{X}$ của NSGA-II bằng hoặc thấp hơn GA (nhiều nhất 18,6%, NoEnc $M = 40$ instance 0).
- **ACO trội hơn mặt NSGA-II ở phía $K$ nhỏ.** Ở 19 instance ACO cùng $K$ với $K_{\min}$ của NSGA-II (đều ở $M = 40$), và $\overline{X}$ của ACO thấp hơn điểm đầu của mặt 7–21%, tức điểm ACO trội hơn điểm đó. Ở 41 instance còn lại (cả 40 instance $M \in \{80, 120\}$ và 1 instance $M = 40$), ACO dùng ít UAV hơn $K_{\min}$ của NSGA-II, nên mặt NSGA-II không có điểm nào ở $K$ đó. Mặt NSGA-II vì thế chỉ đáng tin ở phía $K$ lớn; phía $K$ nhỏ nên ghép thêm lời giải ACO.
- **Trần $k_{\text{extra}} = 12$ bị chạm ở 33/60 instance**, nhiều hơn khi $M$ tăng (5/20 ở $M = 40$, 13/20 ở $M = 80$, 15/20 ở $M = 120$): ở các instance đó mặt có thể còn kéo dài. Hypervolume của NSGA-II lớn hơn GA và ACO nhiều lần chủ yếu vì mặt có trung bình 7–14 điểm còn GA và ACO mỗi bộ chỉ một điểm.
- Thời gian NSGA-II tăng nhanh theo $M$: khoảng 3–5 phút một instance ở $M = 40$, 11–12 phút ở $M = 80$ và 24–30 phút ở $M = 120$ (chạy song song 4 tiến trình trên Kaggle).

### 4.5 Thí nghiệm 5: thiết bị RE-Mote

**Mục đích.** Như Thí nghiệm 3 (GA và ACO cùng thời gian chạy) với RE-Mote [1, Fig. 3]: thời gian mã hóa mỗi byte lớn hơn ESP32 1,6–1,9 lần (2.4).

**Thiết lập.** Như 4.3, thay ESP32 bằng RE-Mote; cùng instance (tọa độ, kích thước gói) và seed, tổng 300 instance. Lệnh chạy: `python experiments/exp3_aco.py --device RE-Mote`. Kết quả ở `results/exp5_remote/` (runs.csv, summary.csv, aoi_K_vs_M.png).

**Kết quả: số UAV.** Các cột như bảng đầu của 4.3; cột cuối là $K$ của GA / ACO với ESP32 (Thí nghiệm 3) trên cùng instance.

| Phương pháp | $M$ | $K$ GA | $K$ ACO | $\overline{X}$ GA (s) | $\overline{X}$ ACO (s) | Ít UAV hơn GA | Thời gian (s) | Lần lặp ACO | $K$ ESP32 (GA / ACO) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| CP-ABE-BSW | 40 | 4,20 | 3,93 | 215,8 ± 9,2 | 212,2 ± 13,2 | 4/15 | 52 | 392 (352–523) | 3,00 / 2,93 |
| CP-ABE-BSW | 60 | 6,27 | 5,27 | 222,0 ± 9,0 | 247,4 ± 17,9 | 15/15 | 70 | 288 (253–358) | 4,73 / 3,87 |
| CP-ABE-BSW | 80 | 8,60 | 6,93 | 221,2 ± 7,5 | 249,5 ± 9,6 | 15/15 | 106 | 269 (219–356) | 6,20 / 4,80 |
| CP-ABE-BSW | 100 | 10,60 | 8,33 | 226,4 ± 5,7 | 258,7 ± 8,7 | 15/15 | 236 | 264 (215–349) | 7,73 / 5,80 |
| CP-ABE-BSW | 120 | 13,20 | 10,27 | 228,0 ± 5,5 | 260,9 ± 5,1 | 15/15 | 333 | 277 (207–454) | 9,53 / 6,80 |
| KB-ABE-GPSW | 40 | 3,00 | 2,27 | 209,4 ± 7,6 | 227,7 ± 27,2 | 11/15 | 50 | 554 (383–647) | 2,00 / 2,00 |
| KB-ABE-GPSW | 60 | 4,07 | 3,13 | 226,2 ± 12,8 | 243,1 ± 14,2 | 14/15 | 62 | 327 (253–377) | 3,00 / 2,00 |
| KB-ABE-GPSW | 80 | 5,73 | 4,07 | 225,7 ± 11,6 | 249,7 ± 9,6 | 15/15 | 90 | 271 (214–331) | 4,00 / 3,00 |
| KB-ABE-GPSW | 100 | 7,07 | 5,00 | 231,5 ± 6,5 | 252,6 ± 4,7 | 15/15 | 200 | 250 (217–330) | 5,07 / 3,00 |
| KB-ABE-GPSW | 120 | 8,73 | 6,00 | 234,4 ± 8,2 | 258,4 ± 5,4 | 15/15 | 261 | 243 (205–304) | 6,07 / 3,80 |
| KB-ABE-YCT | 40 | 2,60 | 2,00 | 210,7 ± 19,6 | 223,0 ± 9,6 | 9/15 | 49 | 564 (430–666) | 2,00 / 2,00 |
| KB-ABE-YCT | 60 | 3,93 | 3,00 | 218,2 ± 13,6 | 223,6 ± 17,7 | 14/15 | 66 | 358 (284–419) | 3,00 / 2,00 |
| KB-ABE-YCT | 80 | 5,07 | 3,80 | 226,3 ± 10,4 | 236,7 ± 16,9 | 15/15 | 83 | 268 (240–369) | 4,00 / 2,53 |
| KB-ABE-YCT | 100 | 6,27 | 4,13 | 232,5 ± 8,1 | 261,5 ± 14,4 | 15/15 | 183 | 282 (205–449) | 5,00 / 3,00 |
| KB-ABE-YCT | 120 | 7,80 | 5,00 | 234,5 ± 4,2 | 265,5 ± 10,5 | 15/15 | 240 | 256 (200–328) | 6,00 / 3,13 |
| NoEnc | 40 | 1,00 | 1,00 | 142,6 ± 12,1 | 118,0 ± 7,1 | 0/15 | 41 | 161 (141–222) | 1,00 / 1,00 |
| NoEnc | 60 | 2,00 | 1,00 | 161,8 ± 10,3 | 140,9 ± 6,6 | 15/15 | 62 | 89 (78–102) | 2,00 / 1,00 |
| NoEnc | 80 | 2,60 | 1,00 | 179,4 ± 11,8 | 166,1 ± 8,9 | 15/15 | 87 | 123 (95–163) | 2,60 / 1,00 |
| NoEnc | 100 | 3,00 | 1,00 | 199,8 ± 8,3 | 181,0 ± 7,5 | 15/15 | 159 | 186 (111–295) | 3,00 / 1,00 |
| NoEnc | 120 | 3,87 | 1,00 | 205,2 ± 9,2 | 200,9 ± 4,7 | 15/15 | 226 | 314 (201–449) | 3,87 / 1,00 |

**Kết quả: $\overline{X}$ ở cùng $K$.** Các cột như bảng thứ hai của 4.3.

| Phương pháp | $M$ | Cùng $K$ | Giảm | Thắng | p |
| --- | --- | --- | --- | --- | --- |
| CP-ABE-BSW | 40 | 11 | 5,39% | 10/11 | 2,9e-03 |
| KB-ABE-GPSW | 40 | 4 | 12,18% | 4/4 | 0,125 |
| KB-ABE-GPSW | 60 | 1 | 1,84% | 1/1 | – |
| KB-ABE-YCT | 40 | 6 | 7,05% | 6/6 | 0,031 |
| KB-ABE-YCT | 60 | 1 | 16,14% | 1/1 | – |
| NoEnc | 40 | 15 | 16,88% | 15/15 | 6,1e-05 |

![X̄ và K theo M, GA và ACO, RE-Mote](../results/exp5_remote/aoi_K_vs_M.png)

**Nhận xét.**

- **RE-Mote cần nhiều UAV hơn ESP32** ở mọi phương pháp có mã hóa, và chênh lệch tăng theo $M$: ở $M = 120$, GA cần 13,2 UAV với CP-ABE-BSW (ESP32: 9,53), ACO cần 10,27 (ESP32: 6,80). Mã hóa chậm hơn kéo dài thời gian UAV ở mỗi nút nên mỗi UAV phục vụ được ít nút hơn với cùng pin. NoEnc không mã hóa nên $K$ và $\overline{X}$ trùng với Thí nghiệm 3.
- **Kết luận của Thí nghiệm 3 giữ nguyên với RE-Mote.** ACO dùng ít UAV hơn GA ở 262/300 instance, không instance nào nhiều hơn. Trên 38 instance cùng $K$, ACO cho $\overline{X}$ thấp hơn ở 37. Mức giảm có ý nghĩa sau hiệu chỉnh Bonferroni ($0{,}0025$) chỉ ở NoEnc $M = 40$; CP-ABE-BSW $M = 40$ ($p = 0{,}0029$) sát ngưỡng.
- **Ít UAV hơn thì $\overline{X}$ thường cao hơn, rõ hơn ESP32.** Trên 262 instance ACO ít UAV hơn, $\overline{X}$ của ACO cao hơn GA ở 204 và thấp hơn ở 58 (ESP32: 135 và 104); 58 instance thấp hơn chủ yếu là NoEnc. Với RE-Mote ACO tiết kiệm nhiều UAV hơn (đến 2,9 UAV ở CP-ABE-BSW $M = 120$) và trả giá bằng $\overline{X}$ trung bình cao hơn 5–14% ở các phương pháp có mã hóa với $M \ge 80$.
- **ACO chạy được 89–564 lần lặp** trong thời gian GA chạy 1000 thế hệ (41–333 s mỗi instance, đo trên Kaggle).

### 4.6 Thí nghiệm 6: mô phỏng nhiều vòng

**Mục đích.** $\overline{X}$, $K$ theo vòng và số nút cạn năng lượng [1, Fig. 4–6].

**Thiết lập.**

- $M = 100$, 100 vòng, ESP32 và RE-Mote, 4 phương pháp mã hóa, 3 instance (tọa độ sinh bằng seed $1000M + \ell$, cố định qua các vòng; kích thước gói vòng $r$ sinh lại bằng seed $(1000M + \ell, r)$).
- Vòng lặp năng lượng (`src/uavaoi/simulation.py`): ở vòng $r$, nút còn sống nếu chưa chết và năng lượng còn lại lớn hơn $E^{\text{th}} = E^{\text{enc}} + E^{\text{tx}}$ của gói vòng $r$ (17f); nút đã chết thì chết vĩnh viễn; nút sống bị trừ năng lượng theo (11'). $P_{\text{proc}}$ ở 2.3.2.
- Năng lượng IoT không phụ thuộc lộ trình (đầu mục 2), nên vòng lặp năng lượng chạy cho cả 100 vòng, còn bài toán một vòng chỉ giải ở vòng 1, 20, 40, 60, 80, 100, bằng GA (1000 thế hệ) rồi ACO cùng thời gian như Thí nghiệm 3. Khi còn tối đa 3 nút thì vét cạn mọi hoán vị.
- **Với pin IoT 10 kJ không nút nào cạn năng lượng trong 100 vòng:** một vòng tốn nhiều nhất $P_{\text{proc}} \cdot 64 \cdot \tau \approx 9$ J (ESP32, CP-ABE-BSW), tức dưới 0,9 kJ cho 100 vòng. Chạy thêm kịch bản pin IoT 300 J để thấy ảnh hưởng của nút chết.
- Lệnh chạy: `python experiments/exp6_multiround.py` và `python experiments/exp6_multiround.py --e-bat-iot 300`. Kết quả ở `results/exp6_multiround/` (alive.csv, runs.csv, summary.csv, rounds_e<pin>.png).

**Kết quả: nút cạn năng lượng (pin 300 J).** Chỉ ESP32 + CP-ABE-BSW có nút chết: nút đầu tiên chết ở vòng 47–48, một nửa số nút ở vòng 58–59, toàn bộ ở vòng 69–73 (3 instance). Vòng 60 trung bình còn 25,3 nút, $K$ giảm còn 2,33 (GA) và 2,0 (ACO), $\overline{X}$ còn khoảng 180 s; từ vòng 80 không còn nút nào. Mọi kịch bản khác còn đủ 100 nút sau 100 vòng; năng lượng còn lại thấp nhất ở vòng 100 là 33–40 J (ESP32, KB-ABE-GPSW), 58–64 J (ESP32, KB-ABE-YCT), 131–226 J ở RE-Mote. RE-Mote tiêu thụ ít năng lượng hơn ESP32 dù mã hóa chậm hơn, vì $P_{\text{proc}}$ của CC2538 (0,039 W) nhỏ hơn ESP32 (0,224 W) gần 6 lần (2.3.2).

**Kết quả: $K$ và $\overline{X}$ theo vòng (pin 10 kJ, đủ 100 nút ở mọi vòng).** Trung bình trên 3 instance; "$K$" là khoảng giá trị qua 6 vòng giải; "$\overline{X}$" là trung bình qua 6 vòng (nhỏ nhất–lớn nhất). Với pin 300 J các số trùng bảng này, trừ ESP32 + CP-ABE-BSW từ vòng 60 (nêu trên) và vài sai khác dưới 2% ở ACO, vì ACO dừng theo thời gian chạy thực.

| Thiết bị | Phương pháp | $K$ GA | $K$ ACO | $\overline{X}$ GA (s) | $\overline{X}$ ACO (s) |
| --- | --- | --- | --- | --- | --- |
| ESP32 | CP-ABE-BSW | 7,0–8,0 | 5,0–6,0 | 231,9 (228,1–237,9) | 259,2 (249,3–268,1) |
| ESP32 | KB-ABE-GPSW | 5,0 | 3,0 | 228,0 (224,2–232,6) | 245,0 (233,3–252,6) |
| ESP32 | KB-ABE-YCT | 5,0 | 3,0 | 224,2 (220,9–227,1) | 229,5 (219,3–236,7) |
| ESP32 | NoEnc | 3,0 | 1,0 | 197,6 (187,6–203,9) | 178,6 (177,8–179,7) |
| RE-Mote | CP-ABE-BSW | 10,0–11,0 | 8,0–9,0 | 225,8 (218,7–231,2) | 254,9 (250,9–258,6) |
| RE-Mote | KB-ABE-GPSW | 7,0–7,3 | 5,0 | 230,1 (227,5–239,0) | 253,9 (239,9–267,3) |
| RE-Mote | KB-ABE-YCT | 6,0–6,3 | 4,0–4,3 | 233,4 (227,3–238,5) | 260,3 (247,8–273,7) |
| RE-Mote | NoEnc | 3,0 | 1,0 | 197,6 (187,6–203,9) | 178,8 (177,8–180,3) |

![K, X̄ và số nút sống theo vòng, pin 300 J](../results/exp6_multiround/rounds_e300.png)

**Nhận xét.**

- **Khi số nút sống không đổi, $K$ gần như không đổi qua các vòng:** $K$ trung bình trên 3 instance dao động không quá 1 UAV, do kích thước gói sinh lại mỗi vòng. $\overline{X}$ dao động trong khoảng ±6% quanh trung bình.
- **Nút chết làm bài toán nhỏ lại:** với ESP32 + CP-ABE-BSW pin 300 J, ở vòng 60 chỉ còn khoảng một phần tư số nút nên cần 2–3 UAV thay vì 5–8. Mạng sống được khoảng 70 vòng, nút đầu tiên chết ở khoảng vòng 48.
- **ACO luôn dùng ít UAV hơn GA 2–3 chiếc,** như Thí nghiệm 3 và 5 ở $M = 100$. $\overline{X}$ của ACO cao hơn GA ở mọi phương pháp có mã hóa (2–13%), nhưng thấp hơn ở NoEnc dù chỉ dùng 1 UAV.
- **RE-Mote cần nhiều UAV hơn ESP32** (ACO: 8–9 so với 5–6 ở CP-ABE-BSW, 4–5 so với 3 ở KB-ABE), khớp với Thí nghiệm 5. NoEnc không mã hóa nên hai thiết bị cho cùng kết quả (ACO sai khác nhỏ do dừng theo thời gian).

### 4.7 Thí nghiệm 7: độ nhạy

**Mục đích.** Ảnh hưởng của tham số GA và tham số mô hình lên $K$ và $\overline{X}$.

**Thiết lập.**

- ESP32, KB-ABE-YCT, $M = 80$, 10 instance (instance và seed như Thí nghiệm 1). Cấu hình gốc là GA của 3.1a; mỗi cấu hình khác chỉ đổi một yếu tố:
    - kích thước quần thể 30, 120; số thế hệ gấp đôi (2000; đường hội tụ cho cả 250/500/1000/2000);
    - $p_c \in \{0{,}6;\, 0{,}9;\, 1{,}0\}$, $p_m \in \{0{,}05;\, 0{,}1;\, 0{,}4\}$;
    - lai ghép PMX thay OX; đột biến `mutShuffleIndexes` (xác suất mỗi gen 0,05) thay đảo đoạn;
    - pin UAV 60, 80, 120, 150 kJ; mọi nút cùng kích thước gói 16, 32 hoặc 64 byte.
- Đo $K$, $\overline{X}$; so với cấu hình gốc trên các instance cùng $K$ (Wilcoxon theo cặp). Đường hội tụ là $\overline{X}$ của lời giải tốt nhất ở mức $K$ nhỏ nhất đã đạt, nên nhảy lên khi GA hạ được $K$: đọc $\overline{X}$ kèm $K$.
- Lệnh chạy: `python experiments/exp7_sensitivity.py` (mặc định $M = 80$, 10 instance; trên Kaggle chia hai nửa `--insts 0 1 2 3 4` và `--insts 5 6 7 8 9` rồi gộp `runs.csv`). Kết quả ở `results/exp7_sensitivity/` (runs.csv, summary.csv, convergence.png, model_params.png).

**Kết quả.** Trung bình trên 10 instance. "Chênh $\overline{X}$" là chênh lệch so với cấu hình gốc, tính theo % $\overline{X}$ gốc, trung bình trên các instance cùng $K$ với gốc; "Cùng $K$" là số instance đó; p-value của Wilcoxon theo cặp trên các instance đó.

| Cấu hình | $K$ | $\overline{X}$ (s) | Cùng $K$ | Chênh $\overline{X}$ | p-value | Thời gian (s) |
| --- | --- | --- | --- | --- | --- | --- |
| gốc (quần thể 60, 1000 thế hệ, $p_c = 0{,}8$, $p_m = 0{,}2$, OX, đảo đoạn) | 4,00 | 216,0 ± 9,5 | – | – | – | 115 |
| quần thể 30 | 4,00 | 228,6 ± 9,5 | 10 | +5,9% | 0,004 | 55 |
| quần thể 120 | 4,00 | 208,2 ± 12,2 | 10 | −3,6% | 0,049 | 234 |
| 2000 thế hệ | 4,00 | 212,4 ± 9,9 | 10 | −1,7% | 0,002 | 249 |
| $p_c = 0{,}6$ | 3,90 | 222,4 ± 7,6 | 9 | +2,0% | 0,426 | 87 |
| $p_c = 0{,}9$ | 4,00 | 214,9 ± 7,9 | 10 | −0,4% | 0,557 | 121 |
| $p_c = 1{,}0$ | 4,00 | 236,4 ± 11,7 | 10 | +9,6% | 0,006 | 80 |
| $p_m = 0{,}05$ | 3,90 | 231,8 ± 6,7 | 9 | +6,5% | 0,004 | 115 |
| $p_m = 0{,}1$ | 4,00 | 223,7 ± 7,0 | 10 | +3,7% | 0,027 | 118 |
| $p_m = 0{,}4$ | 4,00 | 225,7 ± 11,7 | 10 | +4,6% | 0,064 | 92 |
| PMX | 4,00 | 225,1 ± 5,2 | 10 | +4,4% | 0,049 | 115 |
| `mutShuffleIndexes` | 4,00 | 229,7 ± 11,5 | 10 | +6,5% | 0,027 | 108 |
| pin UAV 60 kJ | 6,20 | 140,6 ± 2,6 | 0 | – | – | 120 |
| pin UAV 80 kJ | 5,00 | 178,5 ± 8,3 | 0 | – | – | 121 |
| pin UAV 120 kJ | 3,00 | 269,1 ± 10,4 | 0 | – | – | 100 |
| pin UAV 150 kJ | 3,00 | 295,4 ± 18,9 | 0 | – | – | 127 |
| gói 16 byte | 3,00 | 207,1 ± 8,5 | 0 | – | – | 112 |
| gói 32 byte | 3,80 | 220,0 ± 14,8 | 8 | −0,8% | 1,000 | 119 |
| gói 64 byte | 5,00 | 238,2 ± 5,6 | 0 | – | – | 109 |

![Đường hội tụ](../results/exp7_sensitivity/convergence.png)

![Ảnh hưởng của pin UAV và kích thước gói](../results/exp7_sensitivity/model_params.png)

**Nhận xét.**

- **Tham số GA hầu như không đổi $K$** ở $M = 80$: cấu hình gốc cho $K = 4$ ở cả 10 instance; chỉ $p_c = 0{,}6$ và $p_m = 0{,}05$ mỗi cấu hình hạ được $K$ xuống 3 ở 1 instance. Chênh lệch chủ yếu ở $\overline{X}$.
- **Quần thể lớn và nhiều thế hệ có lợi, nhưng ít.** Quần thể 120 giảm $\overline{X}$ 3,6% (p = 0,049) và tốn gấp đôi thời gian; 2000 thế hệ giảm 1,7% (p = 0,002), cũng gấp đôi thời gian. Quần thể 30 tăng 5,9% (p = 0,004).
- **Cấu hình gốc tốt hơn hoặc ngang mọi biến thể toán tử.** $p_c = 1{,}0$ tệ nhất (+9,6%, p = 0,006), có thể vì mọi cá thể đều bị lai và mất hoán vị tốt. $p_m = 0{,}05$ (+6,5%), $p_m = 0{,}1$ (+3,7%), PMX (+4,4%) và `mutShuffleIndexes` (+6,5%) đều làm $\overline{X}$ tăng với p < 0,05. $p_c = 0{,}6$, $p_c = 0{,}9$ và $p_m = 0{,}4$ không khác gốc có ý nghĩa (p > 0,05).
- **Tham số mô hình ảnh hưởng mạnh hơn tham số GA.** Pin UAV quyết định $K$: 60 kJ cần 6,2 UAV và $\overline{X}$ giảm còn 141 s; 120 và 150 kJ chỉ cần 3 UAV nhưng $\overline{X}$ tăng lên 269 và 295 s. Đây là đánh đổi giữa $K$ và $\overline{X}$ của Thí nghiệm 4 nhìn từ phía pin. Kích thước gói tác động lên thời gian mã hóa, truyền và năng lượng: gói 16 byte chỉ cần 3 UAV với $\overline{X}$ 207 s (thấp hơn gốc dù ít UAV hơn), gói 64 byte cần 5 UAV với $\overline{X}$ 238 s. Gói 32 byte gần với gốc (kích thước gói gốc thay đổi theo nút): 8/10 instance giữ $K = 4$ và $\overline{X}$ không khác gốc (p = 1,0).

## Tài liệu tham khảo

[1] N. Tekin, "Age of Information minimization for secure data collection in multi UAV-assisted IoT applications," _Internet of Things_, vol. 33, p. 101672, 2025. doi: [10.1016/j.iot.2025.101672](https://doi.org/10.1016/j.iot.2025.101672). Bản PDF: [docs/paper](../docs/paper/Age%20of%20Information%20minimization%20for%20secure%20data%20collection%20in%20multi%20UAV-assisted%20IoT%20applications.pdf)

[2] P. Toth and D. Vigo (eds.), _The Vehicle Routing Problem_, SIAM Monographs on Discrete Mathematics and Applications, 2002. doi: [10.1137/1.9780898718515](https://doi.org/10.1137/1.9780898718515).

[3] Q. Huangfu and J. A. J. Hall, "Parallelizing the dual revised simplex method," _Mathematical Programming Computation_, vol. 10, no. 1, pp. 119–142, 2018. doi: [10.1007/s12532-017-0130-5](https://doi.org/10.1007/s12532-017-0130-5).

[4] C. E. Miller, A. W. Tucker, and R. A. Zemlin, "Integer programming formulation of traveling salesman problems," _Journal of the ACM_, vol. 7, no. 4, pp. 326–329, 1960. doi: [10.1145/321043.321046](https://doi.org/10.1145/321043.321046).

[5] C. Prins, "A simple and effective evolutionary algorithm for the vehicle routing problem," _Computers & Operations Research_, vol. 31, no. 12, pp. 1985–2002, 2004. doi: [10.1016/S0305-0548(03)00158-8](https://doi.org/10.1016/S0305-0548(03)00158-8).

[6] S. U. Ngueveu, C. Prins, and R. Wolfler Calvo, "An effective memetic algorithm for the cumulative capacitated vehicle routing problem," _Computers & Operations Research_, vol. 37, no. 11, pp. 1877–1885, 2010. doi: [10.1016/j.cor.2009.06.014](https://doi.org/10.1016/j.cor.2009.06.014).

[7] T. Stützle and H. H. Hoos, "MAX–MIN Ant System," _Future Generation Computer Systems_, vol. 16, no. 8, pp. 889–914, 2000. doi: [10.1016/S0167-739X(00)00043-1](https://doi.org/10.1016/S0167-739X(00)00043-1).

[8] T. Vidal, T. G. Crainic, M. Gendreau, N. Lahrichi, and W. Rei, "A hybrid genetic algorithm for multidepot and periodic vehicle routing problems," _Operations Research_, vol. 60, no. 3, pp. 611–624, 2012. doi: [10.1287/opre.1120.1048](https://doi.org/10.1287/opre.1120.1048).

[9] F.-A. Fortin, F.-M. De Rainville, M.-A. Gardner, M. Parizeau, and C. Gagné, "DEAP: Evolutionary algorithms made easy," _Journal of Machine Learning Research_, vol. 13, pp. 2171–2175, 2012. [https://deap.readthedocs.io](https://deap.readthedocs.io/en/master/)

[10] M. M. Solomon, "Algorithms for the vehicle routing and scheduling problems with time window constraints," _Operations Research_, vol. 35, no. 2, pp. 254–265, 1987. doi: [10.1287/opre.35.2.254](https://doi.org/10.1287/opre.35.2.254).

[11] B. Bullnheimer, R. F. Hartl, and C. Strauss, "Applying the Ant System to the Vehicle Routing Problem," in S. Voß, S. Martello, I. H. Osman, and C. Roucairol (eds.), _Meta-Heuristics: Advances and Trends in Local Search Paradigms for Optimization_, Kluwer, 1999, pp. 285–296. doi: [10.1007/978-1-4615-5775-3_20](https://doi.org/10.1007/978-1-4615-5775-3_20).

[12] C. Blum and M. Dorigo, "The hyper-cube framework for ant colony optimization," _IEEE Transactions on Systems, Man, and Cybernetics, Part B_, vol. 34, no. 2, pp. 1161–1172, 2004. doi: [10.1109/TSMCB.2003.821450](https://doi.org/10.1109/TSMCB.2003.821450).

[13] T. Stützle, _ACOTSP: A software package of various ant colony optimization algorithms applied to the symmetric traveling salesman problem_, version 1.03, 2004. [https://iridia.ulb.ac.be/dorigo/ACO/aco-code/public-software.html](https://iridia.ulb.ac.be/dorigo/ACO/aco-code/public-software.html)

[14] C. Blum, C. Cotta, A. J. Fernández, J. E. Gallardo, and M. Mastrolilli, "Hybridizations of metaheuristics with branch & bound derivates," in C. Blum, M. J. Blesa Aguilera, A. Roli, and M. Sampels (eds.), _Hybrid Metaheuristics_, Studies in Computational Intelligence, vol. 114, Springer, 2008, pp. 85–116. doi: [10.1007/978-3-540-78295-7_4](https://doi.org/10.1007/978-3-540-78295-7_4).

[15] T. Vidal, "Hybrid genetic search for the CVRP: Open-source implementation and SWAP* neighborhood," _Computers & Operations Research_, vol. 140, p. 105643, 2022. doi: [10.1016/j.cor.2021.105643](https://doi.org/10.1016/j.cor.2021.105643).

[16] Espressif Systems, _ESP32 Series Datasheet_, version 5.3, Table 4-2 "Power Consumption by Power Modes". [https://documentation.espressif.com/esp32_datasheet_en.pdf](https://documentation.espressif.com/esp32_datasheet_en.pdf)

[17] Texas Instruments, _CC2538 Powerful Wireless Microcontroller System-On-Chip for 2.4-GHz IEEE 802.15.4, 6LoWPAN, and ZigBee Applications_, SWRS096D, 2015, mục 5.4 "Electrical Characteristics". [https://www.ti.com/lit/ds/symlink/cc2538.pdf](https://www.ti.com/lit/ds/symlink/cc2538.pdf)

