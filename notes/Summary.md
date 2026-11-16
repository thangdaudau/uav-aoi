# UAV-IoT data collection tối ưu AoI

## 1. Giới thiệu

Mô hình bài toán và các thí nghiệm trong dự án này dựa trên [1]. Dự án phát triển thêm một số hướng mở ra từ [1], trong phạm vi nội dung môn Tính toán tiến hóa (IT4906).

Máy bay không người lái (Unmanned aerial vehicles - UAVs) thu thập dữ liệu trong ứng dụng IoT nhạy cảm với thời gian, có **bảo mật**, có **độ trễ**, có tính đến **mức tiêu thụ năng lượng**, tối thiểu hóa AoI.

Tuổi dữ liệu (Age of Information - AoI) đo độ tươi mới của dữ liệu là thời gian trôi qua kể từ lần gần nhất dữ liệu được tạo ra ở nguồn của nó cho đến khi chiếc UAV cuối cùng trở về trạm sạc gốc.

### Mục tiêu bài toán

Mục tiêu đặt ra trong [1] là **tối thiểu hóa AoI trung bình $\overline{X}$ với số UAV tối thiểu $K$**, trong điều kiện thu thập dữ liệu có bảo mật (mã hóa ABE), có tính chi phí độ trễ và năng lượng của mã hóa trên cả UAV lẫn thiết bị IoT, và thỏa giới hạn pin của cả hai.

Cụ thể:

- **$\overline{X}$** (16) là hàm mục tiêu duy nhất được tối ưu (17a).
- **$K$** không xuất hiện trong hàm mục tiêu và không được tối ưu trực tiếp. $K$ là sản phẩm phụ của bước giải mã lời giải: mỗi hoán vị được chia thành các lộ trình bằng phép chia tham lam theo pin, số lộ trình chính là $K$ (xem 2.6.1). Vì vậy "số UAV tối thiểu" chỉ đúng theo nghĩa tối thiểu cho từng hoán vị.
- **Đánh giá**: $\overline{X}$ và $K$ được kết hợp trong chỉ số chuẩn hóa $\dfrac{\overline{X} \times K}{\max(\overline{X} \times K)}$ để so sánh các phương pháp mã hóa [1, Fig. 2c, 3c]. Tập lấy $\max$ không được định nghĩa tường minh trong [1]; có thể hiểu là giá trị lớn nhất trên các cấu hình được so sánh trong cùng một hình (các phương pháp mã hóa và các giá trị $M$). Chỉ số này chỉ dùng để đánh giá kết quả, không tham gia quá trình tối ưu.
- **Mục tiêu phân tích** (thí nghiệm): ảnh hưởng của phương pháp mã hóa (CP-ABE-BSW, KB-ABE-GPSW, KB-ABE-YCT, không mã hóa) và loại thiết bị (ESP32, RE-Mote) lên $\overline{X}$, $K$ và số nút IoT cạn năng lượng theo số vòng.

> Đánh số phương trình: các phương trình (1)–(17f) giữ đúng số thứ tự trong [1]; các phương trình (A.x) và (11') là phần bổ sung của nhóm.

## 2. Mô hình hóa

**Vòng (round)** [1, mục 4]: khoảng thời gian tất cả UAV đồng thời cất cánh từ trạm, thăm các thiết bị IoT theo lộ trình được giao rồi quay về trạm. Giả thiết UAV được sạc đầy lại giữa các vòng.

Bài toán gồm hai tầng (trong [1], hai tầng này được trình bày lẫn với nhau):

| Tầng                                                     | Nội dung                                                                                                                      | Mục / phương trình                                   |
| -------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| **Tối ưu trong một vòng** (phần được mô hình hóa tối ưu) | Cho tập nút còn sống và kích thước gói của vòng, tìm lộ trình các UAV (từ đó có $K$) để $\overline{X}$ nhỏ nhất, thỏa pin UAV | 2.1, 2.2, 2.3.1, 2.4, 2.5, 2.6; (1)–(10), (14)–(17e) |
| **Mô phỏng nhiều vòng**                                  | Vòng lặp ngoài: sinh lại kích thước gói, giải bài toán một vòng, trừ năng lượng IoT, loại nút cạn năng lượng                  | 2.3.2; (11)–(13), (17f)                              |

Vòng lặp mô phỏng:

```
for r = 1..N_rnd:
    sinh ngẫu nhiên L_{P,i} cho mỗi nút
    S_a ← các nút thỏa (17f)
    giải bài toán một vòng trên S_a  → lộ trình, K_r, X̄_r
    cập nhật E_i^tot của mọi i ∈ S_a theo (11')
```

Năng lượng tiêu thụ của thiết bị IoT **không phụ thuộc lộ trình**: $E_i^{\text{tx}}$ và $E_i^{\text{enc}}$ chỉ phụ thuộc $L_{P,i}$, $\tau$ và $R$ ($R$ là hằng số vì UAV luôn lơ lửng ngay trên nút ở độ cao $h$), và mỗi nút còn sống đều được thăm đúng một lần mỗi vòng. Do đó nút nào cạn năng lượng ở vòng nào đã được quyết định bởi chuỗi kích thước gói, bất kể bộ tối ưu chọn lộ trình nào. (17f) chỉ là bộ lọc đầu vào của mỗi vòng, không phải ràng buộc tối ưu; hai tầng chỉ liên kết với nhau qua tập nút còn sống $\mathcal{S}_a$.

### 2.1 Mô hình mạng

Một mạng IoT được hỗ trợ bởi nhiều UAV bao gồm $K$ UAV và $M$ thiết bị IoT. $\mathcal{D} = \{ 1, 2, \dots, K \}$ là tập UAV và $\mathcal{S} = \{ 1, 2, \dots, M \}$ là tập thiết bị IoT (trong [1], phần tử được ký hiệu là $d_u$ và $s_i$).

Các thiết bị IoT được đặt ngẫu nhiên trong một vùng hình vuông 1000 m x 1000 m.

- Tọa độ mỗi thiết bị IoT là $(x_i, y_i)$ trong đó $i \in \{ 1, 2, ..., M \}$.
- Tọa độ mỗi con UAV là $(x_u, y_u)$ trong đó $u \in \{ 1, 2, ..., K \}$.
- Trung tâm dữ liệu (data center) đặt ở vị trí gốc tọa độ $(0, 0)$, đồng thời là trạm sạc của UAV (nút $0$).

Các UAV **xuất phát đồng thời** (tại $t = 0$) từ trung tâm dữ liệu, bay theo quỹ đạo của mình và quay lại trung tâm. Ví dụ $V_0 \to V_1 \to V_4 \to V_8 \to V_{15} \to V_{10} \to V_0$ là một quỹ đạo bay của UAV, với $V_0$ là trạm và $V_i$ là đỉnh chứa thiết bị IoT thứ $i$ trên đường bay.

UAV bay ở độ cao $h$ không đổi và bay ở tốc độ $v$ không đổi.

Mỗi thiết bị IoT sinh ngẫu nhiên ra các gói dữ liệu có kích thước $L_P \in \{ 16, 32, 64 \}$ byte (sinh lại ở mỗi vòng).

Số UAV $K$ **không cho trước**: số UAV khả dụng được giả thiết là không giới hạn; $K$ là đầu ra của bài toán một vòng (có thể khác nhau giữa các vòng), sinh ra bởi phép chia tham lam (xem 2.6.1).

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

Trong toàn bộ chu kỳ làm việc, năng lượng tiêu thụ của một phương tiện bay không người lái (UAV) khi di chuyển và thu thập dữ liệu từ thiết bị IoT $i$ bao gồm ba thành phần chính: năng lượng bay thẳng (forward flight), năng lượng lơ lửng tại chỗ (hovering) và năng lượng thu nhận tín hiệu truyền thông (communication):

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
- $d_0$: Hệ số cản thân vỏ khí động học (fuselage drag ratio). Không nhầm với khoảng cách $d_{0j}$ từ trạm đến nút $j$.
- $s$: Độ đầy của đĩa rotor (rotor solidity).
- $\rho$: Mật độ không khí môi trường.
- $A$: Diện tích đĩa cánh quạt quét qua ($A = \pi r^2$).
- $P_0$ và $P_{\text{ind}}$ lần lượt là công suất tiêu hao do profin cánh và công suất cảm ứng khi lơ lửng, xác định theo các thông số vật lý:
    $$P_0 = \frac{\delta}{8} \rho s A \Omega^3 r^3 \quad (5a)$$
    $$P_{\text{ind}} = (1 + \kappa) \frac{W^{3/2}}{\sqrt{2\rho A}} \quad (5b)$$
    _(với $\delta$ là hệ số cản profin, $\kappa$ là hệ số hiệu chỉnh công suất cảm ứng, và $W$ là trọng lượng toàn phần của UAV)_.

##### 2. Năng lượng bay lơ lửng ($E_{i}^{\text{hov}}$)

Khi UAV đến đúng tọa độ phía trên nút IoT $i$, nó giữ trạng thái lơ lửng tại chỗ ($v = 0$) để duy trì kênh truyền tầm nhìn thẳng (LOS) trong khoảng thời gian $T_i^{\text{hov}}$:

$$E_{i}^{\text{hov}} = (P_0 + P_{\text{ind}}) \times T_i^{\text{hov}} \quad (6)$$

Thời gian lơ lửng $T_i^{\text{hov}}$ bao gồm tổng thời gian thiết bị IoT tiến hành mã hóa dữ liệu ($T_i^{\text{enc}}$) và thời gian truyền tải gói tin qua không gian vô tuyến ($T_i^{\text{com}}$):

$$T_i^{\text{hov}} = T_i^{\text{enc}} + T_i^{\text{com}} \quad (7)$$

$$T_i^{\text{enc}} = L_{P,i} \cdot \tau \quad (8)$$

$$T_i^{\text{com}} = \frac{8\,L_{P,i}}{R} \quad (9)$$

Trong đó:

- $L_{P,i}$ là kích thước gói dữ liệu (byte)
- $\tau$ là thời gian mã hóa trên mỗi byte (s/byte; ký hiệu $t$ trong [1]), xem 2.4
- $R$ là tốc độ truyền dữ liệu (bit/s) tính theo (1). Công thức gốc trong [1] là $T_i^{\text{com}} = L_{P,i}/R$, với $L_{P,i}$ ngầm tính bằng bit; do $L_{P,i}$ tính bằng byte nên cần nhân 8. Với tham số ở 2.7, $R \approx 18.6$ Mbps nên $T_i^{\text{com}}$ chỉ cỡ µs, rất nhỏ so với $T_i^{\text{enc}}$ (cỡ chục giây).

##### 3. Năng lượng mạch truyền thông vô tuyến ($E_{i}^{\text{com}}$)

Bên cạnh công suất cơ học từ các động cơ rotor, mạch RF của UAV tiêu hao một mức công suất $P_c$ trong toàn bộ thời gian nhận dữ liệu:

$$E_{i}^{\text{com}} = P_c \times T_i^{\text{com}} \quad (10)$$

##### 4. Ràng buộc dung lượng pin của UAV

Để đảm bảo khả năng hoàn thành nhiệm vụ và quay về trạm sạc an toàn, ràng buộc sau được kiểm tra mỗi khi UAV $u \in \mathcal{D}$ đang ở nút $i$ (nút cuối của lộ trình hiện tại) và cân nhắc ghé thêm nút $j$:

$$E_{u}^{\text{trc}} + E_{u}^{\text{rtn}} \le E_{\text{battery}}^{\text{UAV}}, \quad \forall u \in \mathcal{D} \quad (17e)$$

Trong đó $E_{u}^{\text{trc}}$ là năng lượng tích lũy theo (3) đến nút $i$, còn $E_{u}^{\text{rtn}}$ là phần năng lượng nhìn trước một bước:

$$E_{u}^{\text{rtn}} = E_{i,j}^{\text{flg}} + E_{j}^{\text{com}} + E_{j,0}^{\text{flg}}$$

gồm năng lượng bay từ $i$ đến nút kế tiếp $j$, năng lượng truyền thông tại $j$, và năng lượng bay từ $j$ về trạm. Nếu không thỏa, UAV $u$ quay về trạm và nút $j$ được giao cho một UAV mới (xem 2.6.1).

_(Trong [1], ràng buộc dùng dấu $<$ và $E_{u}^{\text{rtn}}$ chỉ gồm năng lượng truyền thông tại $j$; để chặt chẽ nên cộng thêm $E_j^{\text{hov}}$ vì UAV phải lơ lửng tại $j$.)_

#### 2.3.2 Mô hình tiêu thụ năng lượng cho thiết bị IoT

> Mục này thuộc tầng **mô phỏng nhiều vòng**: năng lượng IoT là trạng thái cộng dồn qua các vòng, chỉ dùng để xác định tập nút còn sống ở đầu mỗi vòng theo (17f), không tham gia bài toán tối ưu một vòng.

Tổng năng lượng tiêu thụ của thiết bị IoT $i$ ($E_i^{\text{tot}}$) trong suốt quá trình hoạt động bao gồm ba thành phần chính: năng lượng thu thập dữ liệu (data acquisition), năng lượng truyền tải dữ liệu vô tuyến lên UAV (transmission), và năng lượng phục vụ xử lý mã hóa bảo mật (encryption):

$$E_i^{\text{tot}} = \sum_{r=1}^{N} E^{\text{acq}} + E_i^{\text{tx}} + E_i^{\text{enc}} \quad (11)$$

Trong đó:

- $N$: Số chu kỳ (round/update) mà thiết bị $i$ thực hiện cập nhật và gửi dữ liệu.
- $E^{\text{acq}}$: Mức năng lượng cố định tiêu hao cho mỗi lần cảm biến đọc/thu thập dữ liệu từ môi trường.
- $E_i^{\text{tx}}$: Năng lượng tiêu hao trong quá trình phát sóng vô tuyến truyền gói tin từ thiết bị IoT $i$ lên UAV.
- $E_i^{\text{enc}}$: Năng lượng tiêu hao của vi điều khiển/vi xử lý khi thực hiện thuật toán mã hóa dữ liệu tại nút $i$.

> **Lưu ý:** (11) cộng $E^{\text{acq}}$ qua $N$ vòng nhưng $E_i^{\text{tx}}$ và $E_i^{\text{enc}}$ chỉ tính một lần, không nhất quán. Các thí nghiệm nhiều vòng trong [1] (nút cạn năng lượng dần) chỉ hợp lý khi năng lượng được cộng dồn, nên khi cài đặt dùng:
> $$E_i^{\text{tot}} = \sum_{r=1}^{N} \left( E^{\text{acq}} + E_{i,r}^{\text{tx}} + E_{i,r}^{\text{enc}} \right) \quad (11')$$
> với $E_{i,r}^{\text{tx}}, E_{i,r}^{\text{enc}}$ tính theo kích thước gói $L_{P,i}$ sinh ra ở vòng $r$.

##### 1. Năng lượng truyền tải dữ liệu ($E_i^{\text{tx}}$)

Năng lượng truyền sóng của thiết bị IoT được xác định dựa trên công suất phát $P_{\text{tx}}$ và khoảng thời gian truyền dữ liệu lên UAV ($T_i^{\text{com}}$, theo (9)):

$$E_i^{\text{tx}} = P_{\text{tx}} \times T_i^{\text{com}} \quad (12)$$

Trong đó:

- $P_{\text{tx}}$: Công suất truyền tín hiệu của thiết bị IoT.
- $T_i^{\text{com}}$: Thời gian truyền gói tin của nút $i$ trên kênh LOS.

##### 2. Năng lượng xử lý mã hóa bảo mật ($E_i^{\text{enc}}$)

Để đảm bảo an toàn thông tin chống nghe lén, thiết bị IoT sử dụng các thuật toán mã hóa (như ABE) trước khi phát sóng. Năng lượng tính toán này phụ thuộc vào công suất xử lý của chip $P_{\text{proc}}$ và thời gian thực thi mã hóa $T_i^{\text{enc}}$ (theo (8)):

$$E_i^{\text{enc}} = P_{\text{proc}} \times T_i^{\text{enc}} = P_{\text{proc}} \times (L_{P,i} \cdot \tau) \quad (13)$$

Trong đó:

- $P_{\text{proc}}$: Công suất tiêu thụ khi vi xử lý của thiết bị IoT hoạt động xử lý thuật toán mã hóa. **Giá trị $P_{\text{proc}}$ không được nêu trong [1]**; cần tự chọn và ghi rõ nguồn.
- $\tau$: Thời gian cần thiết để mã hóa một byte dữ liệu (phụ thuộc vào kiến trúc phần cứng vi xử lý như ESP32 hay RE-Mote và cơ chế mã hóa cụ thể).

##### 3. Ràng buộc mức năng lượng khả dụng (Battery Constraint)

Để một thiết bị IoT $i \in \mathcal{S}$ có thể tiếp tục được lập lịch thu thập dữ liệu bởi UAV, năng lượng còn lại trong pin của nó phải lớn hơn một ngưỡng an toàn tối thiểu $E^{\text{th}}$:

$$E_{\text{battery}}^{\text{IoT}} - E_i^{\text{tot}} > E^{\text{th}}, \quad \forall i \in \mathcal{S} \quad (17f)$$

Trong đó:

- $E_{\text{battery}}^{\text{IoT}}$: Dung lượng pin ban đầu của thiết bị IoT.
- Ngưỡng $E^{\text{th}}$ được tính bằng tổng năng lượng mã hóa và truyền tin cần thiết cho chu kỳ tiếp theo ($E^{\text{th}} = E_i^{\text{enc}} + E_i^{\text{tx}}$) nhằm đảm bảo thiết bị không bị sập nguồn giữa chừng trong quá trình UAV đến thu thập. Các thiết bị không thỏa mãn điều kiện này sẽ bị coi là đã cạn kiệt năng lượng (dead node) và loại khỏi lịch trình bay.

### 2.4 Mô hình mã hóa dữ liệu thu thập

Để đảm bảo tính bảo mật và quyền riêng tư của dữ liệu thu thập từ các thiết bị IoT trước nguy cơ bị nghe lén (eavesdropping) hoặc tấn công trung gian (man-in-the-middle), hệ thống triển khai cơ chế **Mã hóa dựa trên thuộc tính (Attribute-Based Encryption - ABE)**.

ABE là một dạng mật mã hóa khóa công khai mở rộng, cho phép kiểm soát truy cập dữ liệu ở mức độ chi tiết (fine-grained access control) dựa trên các thuộc tính logic (ví dụ: vai trò, vị trí) thay vì dựa vào từng cặp khóa riêng lẻ. Việc giải mã chỉ thành công khi tập thuộc tính thỏa mãn một cấu trúc truy cập logic (access policy) định trước.

Trong mô hình này, ba phương pháp ABE tiêu biểu được xem xét đánh giá (giữ tên gọi "KB-ABE" như trong [1]; tên chuẩn của loại này là KP-ABE):

1. **KB-ABE-GPSW (Goyal-Pandey-Sahai-Waters):** Phương pháp mã hóa theo chính sách khóa (Key-Policy ABE - KP-ABE) kinh điển đầu tiên.
2. **KB-ABE-YCT (Yao-Chen-Tian):** Cơ chế KP-ABE trọng lượng nhẹ được tối ưu hóa đặc biệt cho các thiết bị nhúng IoT bị hạn chế tài nguyên tính toán.
3. **CP-ABE-BSW (Bethencourt-Sahai-Waters):** Lược đồ mã hóa theo chính sách bản mã (Ciphertext-Policy ABE - CP-ABE) đầu tiên được đề xuất.

#### Đặc trưng độ trễ và xử lý của ABE

Quá trình mã hóa chỉ được thiết bị IoT kích hoạt khi UAV bay đến và lơ lửng ngay phía trên đầu nút cảm biến. Do đó, độ phức tạp tính toán của thuật toán mã hóa trực tiếp đóng góp vào thời gian lơ lửng của UAV và làm gia tăng độ trễ thu thập.

Thời gian thực thi mã hóa $T_i^{\text{enc}}$ đối với gói tin có độ dài $L_{P,i}$ (bytes) tại thiết bị $i$ được mô hình hóa theo quan hệ tuyến tính (8): $T_i^{\text{enc}} = L_{P,i} \times \tau$.

Trong đó:

- $L_{P,i}$: Kích thước gói dữ liệu do thiết bị $i$ sinh ra (ví dụ: $16, 32, 64$ bytes).
- $\tau$: Thời gian tiêu hao để mã hóa trên mỗi byte dữ liệu (đơn vị: giây/byte). Tham số này phụ thuộc trực tiếp vào thuật toán ABE được chọn và kiến trúc phần cứng của vi điều khiển (như dòng chip tốc độ cao ESP32 240 MHz hoặc vi điều khiển năng lượng thấp RE-Mote 32 MHz).

Giá trị $\tau$ (s/byte) [1, Table 3]:

| Thiết bị | CP-ABE-BSW | KB-ABE-GPSW | KB-ABE-YCT |
| -------- | ---------- | ----------- | ---------- |
| ESP32    | 0.625      | 0.275       | 0.25       |
| RE-Mote  | 1          | 0.535       | 0.45       |

### 2.5 Tuổi thông tin (Age of Information)

Tuổi của thông tin (AoI) được sử dụng làm chỉ số định lượng độ tươi mới (data freshness) của dữ liệu thu thập từ các thiết bị IoT tại thời điểm trung tâm dữ liệu tiếp nhận.

#### 2.5.1 Định nghĩa AoI cho từng thiết bị

AoI của thiết bị IoT $i$ được định nghĩa là khoảng thời gian tính từ lúc gói dữ liệu được thiết bị $i$ cảm nhận/tạo ra cho đến thời điểm **UAV cuối cùng trong phi đội hoàn thành lộ trình và quay trở về trạm sạc gốc**.

Hàm trạng thái biến thiên AoI của thiết bị $i$ tại mốc thời gian $t$ trên hành trình bay được biểu diễn bởi:

$$X_i(t) = (t - T_i)^{+}, \quad \forall i \in \{1, 2, \dots, M\} \quad (14)$$

Trong đó:

- $(x)^{+} = \max\{0, x\}$.
- $M$: Tổng số thiết bị IoT cần thu thập trong mạng.
- $X_i(t) = 0$ nếu tại thời điểm $t$ thiết bị $i$ vẫn chưa được UAV ghé thăm và lấy dữ liệu.
- $T_i$: Nhãn thời gian (timestamp) ghi nhận thời điểm hoàn tất lấy mẫu dữ liệu tại thiết bị $i$.

#### 2.5.2 Nhãn thời gian lấy mẫu ($T_i$)

Mốc thời gian lấy mẫu $T_i$ tại thiết bị thứ $i$ trên chuỗi hành trình được tính tích lũy từ điểm dừng trước đó ($i-1$, nút đứng trước trên cùng lộ trình) theo công thức:

$$T_i = T_{i-1} + T_{i-1,i}^{\text{flg}} + T_i^{\text{enc}} + T_i^{\text{com}} \quad (15)$$

Trong đó:

- $T_{i-1}$: Nhãn thời gian tại vị trí thiết bị trước đó ($i-1$). Với nút đầu tiên của lộ trình, nút trước là trạm và $T_0 = 0$ (mọi UAV cất cánh đồng thời).
- $T_{i-1,i}^{\text{flg}} = \dfrac{d_{i-1,i}}{v}$: Thời gian UAV bay từ nút $i-1$ đến nút $i$ với vận tốc không đổi $v$.
- $T_i^{\text{enc}}$: Thời gian thiết bị $i$ mã hóa gói tin, theo (8).
- $T_i^{\text{com}}$: Thời gian phát sóng truyền gói tin lên UAV, theo (9).

#### 2.5.3 Tuổi thông tin trung bình của toàn mạng ($\overline{X}$)

Mục tiêu trọng tâm của bài toán điều phối lộ trình là cực tiểu hóa tuổi thông tin trung bình ($\overline{X}$) của toàn bộ $M$ thiết bị IoT trong toàn mạng khi toàn bộ chu kỳ bay kết thúc:

$$\overline{X} = \frac{1}{M} \sum_{i=1}^{M} X_i(t_{\text{end}}) \quad (16)$$

_(với $t_{\text{end}}$ là mốc thời gian chiếc UAV cuối cùng hạ cánh thành công tại trạm sạc gốc)_.

### 2.6 Thiết lập bài toán tối ưu

Mục này mô hình hóa bài toán **một vòng**, trên tập nút còn sống $\mathcal{S}_a$ của vòng đó.

#### 2.6.1 Mô hình gốc

Mô hình MIP trong [1]:

$$\min \quad \overline{X} \quad (17a)$$

$$\lambda_{i,u} \in \{0, 1\}, \quad \forall i \in \mathcal{S}, \; \forall u \in \mathcal{D} \quad (17b)$$

$$x_{\min} < x_u < x_{\max}, \quad y_{\min} < y_u < y_{\max} \quad (17c)$$

$$\sum_{u \in \mathcal{D}} \lambda_{i,u} = 1, \quad \forall i \in \mathcal{S} \quad (17d)$$

cùng với (17e) ở 2.3.1 và (17f) ở 2.3.2. Trong đó $\lambda_{i,u} = 1$ nếu thiết bị $i$ được UAV $u$ ghé thăm; (17c) giới hạn UAV trong vùng mạng; (17d) đảm bảo mỗi thiết bị được đúng một UAV ghé thăm.

Mô hình này không biểu diễn tường minh thứ tự ghé thăm, và không chứa $K$ trong hàm mục tiêu. Thứ tự và $K$ do thuật toán chọn lọc vô tính (Clonal Selection Algorithm - CSA) [1] xác định.

**Cách sinh $K$ trong [1] (chia tham lam):** mỗi cá thể là một hoán vị các thiết bị. Duyệt hoán vị từ đầu, UAV hiện tại nhận thêm nút kế tiếp chừng nào còn thỏa (17e); khi không thỏa, UAV quay về trạm và một UAV mới được mở cho nút đó. $K$ là số đoạn chia được, tức $K$ là **đầu ra** phụ thuộc hoán vị.

Mục tiêu ngầm của phép chia này là **dùng cạn pin của mỗi UAV trước khi mở UAV mới**, tức tối thiểu số UAV cho một thứ tự cho trước. (Một đoạn con của lộ trình khả thi vẫn khả thi, do bất đẳng thức tam giác, nên chia tham lam cho số đoạn ít nhất ứng với hoán vị đó.) Phép chia **không xét đến $\overline{X}$**:

- Với cùng $K$, các UAV đầu bị nhồi đầy còn UAV cuối có thể rất ngắn, nên các lộ trình lệch nhau. $t_{\text{end}}$ do lộ trình dài nhất quyết định nên lớn, làm $\overline{X}$ tăng. Một cách chia cân bằng hơn có thể cho $\overline{X}$ nhỏ hơn với cùng $K$.
- Đánh đổi giữa $\overline{X}$ và $K$ bị cố định cứng: không thể dùng thêm UAV để giảm $\overline{X}$, kể cả khi có lợi theo chỉ số $\overline{X} \times K$.
- $K$ được báo cáo trong [1] là $K$ của hoán vị có $\overline{X}$ tốt nhất, không đảm bảo là $K$ nhỏ nhất toàn cục.

Đồ án giữ nguyên mục tiêu chọn $K$ của [1] nhưng thay phép chia tham lam bằng phép chia cân bằng; đây là một đóng góp của đồ án (xem mục 3).

Các mục 2.6.2–2.6.7 dưới đây là **phần bổ sung của nhóm**, không có trong [1]: tái phát biểu bài toán một vòng dưới dạng bài toán định tuyến nhiều phương tiện (VRP) với $K$ cho trước, nhằm làm rõ các ràng buộc thứ tự và thời gian. Với $K$ cố định và chỉ tối thiểu $\overline{X}$, lời giải tối ưu có xu hướng dùng hết $K$ UAV; mô hình này hữu ích để đánh giá $\overline{X}$ tốt nhất ứng với từng giá trị $K$ (ví dụ so với $K$ của phép chia tham lam).

#### 2.6.2 Tập hợp và tham số

- $\mathcal{S}_a = \{ i \in \mathcal{S} : E_{\text{battery}}^{\text{IoT}} - E_i^{\text{tot}} > E^{\text{th}} \}$: Tập các thiết bị IoT còn hoạt động ở vòng đang xét (đã lọc theo (17f)). Ràng buộc pin IoT không chứa biến quyết định nên được áp dụng như bước lọc trước khi giải, không đưa vào mô hình.
- Nút $0$: Đại diện cho trạm sạc trung tâm (Depot/Data center).
- $\mathcal{V} = \mathcal{S}_a \cup \{0\}$: Tập toàn bộ các đỉnh trong đồ thị bài toán.
- $\mathcal{D} = \{1, 2, \dots, K\}$: Tập hợp các UAV.
- $d_{ij}$: Khoảng cách Euclid (theo phương ngang) giữa hai vị trí $i$ và $j$, với $i, j \in \mathcal{V}$.
- $T_{ij}^{\text{flg}} = \dfrac{d_{ij}}{v}$: Thời gian UAV bay từ nút $i$ đến nút $j$.
- $T_i^{\text{hov}} = T_i^{\text{enc}} + T_i^{\text{com}}$: Thời gian lơ lửng phục vụ xử lý và truyền tin tại nút $i$ (với $T_0^{\text{hov}} = 0$).
- $E_{ij}^{\text{flg}}$: Năng lượng UAV bay từ $i$ đến $j$.
- $E_i^{\text{hov}}, E_i^{\text{com}}$: Năng lượng lơ lửng và truyền thông của UAV tại nút $i$ (với $E_0^{\text{hov}} = E_0^{\text{com}} = 0$).
- $\mathbb{M}$: Hằng số đủ lớn (Big-M), ví dụ lớn hơn tổng thời gian của lộ trình dài nhất có thể.

#### 2.6.3 Biến quyết định (Decision Variables)

- $x_{ij}^u \in \{0, 1\}$: Biến nhị phân chỉ thị định tuyến. $x_{ij}^u = 1$ nếu UAV $u$ bay trực tiếp từ điểm $i$ sang điểm $j$ ($i, j \in \mathcal{V}, i \ne j$); ngược lại $x_{ij}^u = 0$.
- $t_i^u \ge 0$: Mốc thời gian UAV $u$ hoàn thành thu thập dữ liệu tại nút $i$ (bằng $0$ nếu $u$ không ghé $i$).
- $t_{\text{end}}^u \ge 0$: Mốc thời gian UAV $u$ hoàn tất lộ trình và quay trở về trạm sạc gốc $0$.
- $t_{\text{end}} = \max_{u \in \mathcal{D}} \{ t_{\text{end}}^u \}$: Mốc thời gian chiếc UAV cuối cùng quay về trạm sạc.

#### 2.6.4 Hàm mục tiêu (Objective Function)

Cực tiểu hóa tuổi thông tin trung bình ($\overline{X}$) của các thiết bị IoT còn hoạt động khi UAV cuối cùng hạ cánh về trạm sạc:

$$\min \quad \overline{X} = \frac{1}{|\mathcal{S}_a|} \sum_{i \in \mathcal{S}_a} (t_{\text{end}} - t_i) \quad (A.1)$$

_(Trong đó $t_i = \sum_{u \in \mathcal{D}} t_i^u$ là mốc thời gian thiết bị $i$ hoàn thành việc lấy mẫu dữ liệu; tổng này đúng nhờ ràng buộc (A.6) ép $t_i^u = 0$ với mọi UAV không ghé $i$)_.

#### 2.6.5 Các ràng buộc định tuyến luồng (Routing & Flow Conservation Constraints)

- **Bao phủ đơn (Mỗi IoT được ghé thăm đúng một lần bởi một UAV duy nhất):**
    $$\sum_{u \in \mathcal{D}} \sum_{j \in \mathcal{V}, j \ne i} x_{ij}^u = 1, \quad \forall i \in \mathcal{S}_a \quad (A.2)$$

- **Bảo toàn luồng tại trạm xuất phát (Mỗi UAV rời trạm tối đa một lần):**
    $$\sum_{j \in \mathcal{S}_a} x_{0j}^u \le 1, \quad \forall u \in \mathcal{D} \quad (A.3)$$

- **Bảo toàn luồng chuyển tiếp (Vào điểm nào thì phải rời điểm đó):**
    $$\sum_{j \in \mathcal{V}, j \ne i} x_{ji}^u - \sum_{j \in \mathcal{V}, j \ne i} x_{ij}^u = 0, \quad \forall i \in \mathcal{V}, \; \forall u \in \mathcal{D} \quad (A.4)$$

#### 2.6.6 Ràng buộc thời gian và nhãn thời điểm (Timing Constraints)

- **Tính tích lũy mốc thời gian dọc theo quỹ đạo bay** (hai chiều, nên đẳng thức xảy ra trên mỗi cung được dùng, đúng với (15); UAV không được chờ):
    $$t_j^u \ge t_i^u + T_{ij}^{\text{flg}} + T_j^{\text{hov}} - \mathbb{M} (1 - x_{ij}^u), \quad \forall i \in \mathcal{V}, \; \forall j \in \mathcal{S}_a, \; i \ne j, \; \forall u \in \mathcal{D} \quad (A.5a)$$
    $$t_j^u \le t_i^u + T_{ij}^{\text{flg}} + T_j^{\text{hov}} + \mathbb{M} (1 - x_{ij}^u), \quad \forall i \in \mathcal{V}, \; \forall j \in \mathcal{S}_a, \; i \ne j, \; \forall u \in \mathcal{D} \quad (A.5b)$$

    _(với $t_0^u = 0$ là thời điểm xuất phát tại trạm)_. Vì $T_{ij}^{\text{flg}} + T_j^{\text{hov}} > 0$, mốc thời gian tăng ngặt dọc mỗi cung nên (A.5a) đã loại mọi chu trình con không đi qua trạm; không cần thêm ràng buộc khử chu trình con.

- **Mốc thời gian bằng $0$ nếu UAV không ghé nút:**
    $$t_i^u \le \mathbb{M} \sum_{j \in \mathcal{V}, j \ne i} x_{ji}^u, \quad \forall i \in \mathcal{S}_a, \; \forall u \in \mathcal{D} \quad (A.6)$$

- **Thời điểm UAV quay về trạm sạc:**
    $$t_{\text{end}}^u \ge t_i^u + T_{i0}^{\text{flg}} - \mathbb{M} (1 - x_{i0}^u), \quad \forall i \in \mathcal{S}_a, \; \forall u \in \mathcal{D} \quad (A.7)$$
    $$t_{\text{end}} \ge t_{\text{end}}^u, \quad \forall u \in \mathcal{D} \quad (A.8)$$

#### 2.6.7 Ràng buộc năng lượng (Energy Constraints)

- **Dung lượng pin của từng UAV:** Tổng năng lượng bay (kể cả chặng về trạm), lơ lửng và truyền thông của UAV $u$ không được vượt quá dung lượng pin danh định $E_{\text{battery}}^{\text{UAV}}$. Ràng buộc này tính trên toàn bộ lộ trình nên tương đương với việc kiểm tra (17e) ở từng bước:
    $$\sum_{i \in \mathcal{V}} \sum_{j \in \mathcal{V}, j \ne i} x_{ij}^u E_{ij}^{\text{flg}} + \sum_{i \in \mathcal{S}_a} \left( \sum_{j \in \mathcal{V}, j \ne i} x_{ji}^u \right) (E_i^{\text{hov}} + E_i^{\text{com}}) \le E_{\text{battery}}^{\text{UAV}}, \quad \forall u \in \mathcal{D} \quad (A.9)$$

- **Dung lượng pin của thiết bị IoT:** đã xử lý bằng bước lọc $\mathcal{S}_a$ ở 2.6.2.

- **Miền giá trị biến:**
    $$x_{ij}^u \in \{0, 1\}, \quad \forall i, j \in \mathcal{V}, \; i \ne j, \; \forall u \in \mathcal{D} \quad (A.10)$$
    $$t_i^u \ge 0, \quad t_{\text{end}}^u \ge 0, \quad t_{\text{end}} \ge 0 \quad (A.11)$$

### 2.7 Tham số mô phỏng

Tham số mô phỏng [1, Table 2]:

| Ký hiệu                           | Mô tả                              | Giá trị                      |
| --------------------------------- | ---------------------------------- | ---------------------------- |
| $h$                               | Độ cao bay                         | 50 m                         |
| $v$                               | Vận tốc UAV                        | 20 m/s                       |
| $B$                               | Băng thông                         | 1 MHz                        |
| $P_{tx}$                          | Công suất phát của nút IoT         | 0.1 W                        |
| $P_c$                             | Công suất truyền thông của UAV     | 5 W                          |
| $\sigma^2$                        | Công suất nhiễu                    | −130 dBm                     |
| $\beta_0$                         | Độ lợi kênh tại 1 m                | −60 dB                       |
| $L_P$                             | Kích thước gói                     | {16, 32, 64} byte            |
| $U_{\text{tip}}$                  | Tốc độ đầu cánh                    | 120 m/s                      |
| $d_0$                             | Hệ số cản thân                     | 0.6                          |
| $v_0$                             | Vận tốc cảm ứng khi lơ lửng        | 4.03 m/s                     |
| $\rho$                            | Mật độ không khí                   | 1.225 kg/m³                  |
| $A$                               | Diện tích đĩa rotor                | 0.503 m²                     |
| $r$                               | Bán kính rotor                     | 0.4 m                        |
| $\Omega$                          | Vận tốc góc cánh                   | 300 rad/s                    |
| $s$                               | Độ đầy rotor                       | 0.05                         |
| $\kappa$                          | Hệ số hiệu chỉnh công suất cảm ứng | 0.1                          |
| $\delta$                          | Hệ số cản profin                   | 0.012                        |
| $W$                               | Trọng lượng UAV                    | 20 N                         |
| $E_{\text{battery}}^{\text{UAV}}$ | Pin ban đầu của UAV                | 100 kJ                       |
| $E_{\text{battery}}^{\text{IoT}}$ | Pin ban đầu của nút IoT            | 10 kJ                        |
| $E^{\text{acq}}$                  | Năng lượng thu thập dữ liệu        | 600 µJ                       |
| $P_{\text{proc}}$                 | Công suất xử lý của nút IoT        | **Không được nêu trong [1]** |

## 3. Đề xuất giải pháp

Sử dụng [DEAP](https://deap.readthedocs.io/en/master/) làm framework chính để lập trình giải quyết bài toán. Do đó trong trình bày lý thuyết của giải pháp cần bám sát cách mà framework thực sự triển khai.

### 3.1 Giải pháp baseline

#### a. GA

GA giải bài toán **một vòng** trên tập nút còn sống $\mathcal{S}_a$ ($n = |\mathcal{S}_a|$). Cài đặt ở `src/uavaoi/ga.py`, các thành phần ánh xạ trực tiếp sang API của DEAP:

| Thành phần          | Lựa chọn                                                                                         | DEAP                                                                     |
| ------------------- | ------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------ |
| Fitness             | $\overline{X}$ theo (16), cực tiểu hóa                                                           | `creator.create("FitnessMin", base.Fitness, weights=(-1.0,))`             |
| Cá thể              | hoán vị của $\mathcal{S}_a$                                                                      | `creator.Individual(list)`, `random.sample` + `tools.initIterate`         |
| Quần thể            | 60 cá thể khởi tạo ngẫu nhiên (bằng popSize của CSA [1, Alg. 1])                                  | `tools.initRepeat`                                                        |
| Đánh giá            | giải mã hoán vị, xem bên dưới                                                                    | `toolbox.evaluate` trả về `(X̄,)`                                          |
| Lai ghép            | Order crossover (OX), $p_c = 0.8$                                                                 | `tools.cxOrdered`                                                         |
| Đột biến            | đảo đoạn (inversion), $p_m = 0.2$                                                                 | `tools.mutInversion`                                                      |
| Chọn lọc            | tournament, kích thước 3                                                                         | `tools.selTournament(tournsize=3)`                                        |
| Thuật toán          | GA thế hệ (generational), 1000 thế hệ (bằng maxIt của [1]); lưu lời giải tốt nhất từng gặp        | `algorithms.eaSimple` + `tools.HallOfFame(1)`                             |
| Ghi log             | mỗi thế hệ: min, avg, std của $\overline{X}$ trong quần thể                                       | `tools.Statistics` + `tools.Logbook`                                      |

Giải thích các lựa chọn:

- **Fitness.** $\overline{X}$ được dùng trực tiếp làm fitness với trọng số $-1$; $K$ không tham gia fitness (đúng với (17a)). Vì fitness cực tiểu hóa nên không dùng chọn lọc quay số (`selRoulette` của DEAP chỉ đúng cho bài toán cực đại với fitness dương); tournament chỉ so sánh thứ tự nên không bị ảnh hưởng.
- **Biểu diễn.** Cá thể là một hoán vị, cùng kiểu với ví dụ TSP của DEAP và với antibody của CSA [1]. Hoán vị chỉ mã hóa thứ tự; cách chia thành các lộ trình (từ đó có $K$) do phép chia quyết định khi giải mã. Do `cxOrdered` dùng giá trị gen làm chỉ số mảng, cá thể là hoán vị của $0..n-1$, gen $g$ ứng với nút $g+1$ (nút $0$ là trạm).
- **Lai ghép OX** giữ một đoạn liên tiếp của cha và thứ tự tương đối của các nút còn lại theo mẹ. Phép chia cắt hoán vị thành các đoạn liên tiếp nên đoạn con được bảo toàn có thể giữ nguyên cả một lộ trình tốt.
- **Đột biến đảo đoạn** đảo ngược thứ tự giữa hai vị trí ngẫu nhiên, tương đương một bước 2-opt; đây cũng là phép "reverse mutation" của CSA [1].
- **`eaSimple`** thay toàn bộ quần thể mỗi thế hệ (không giữ cá thể ưu tú); `HallOfFame(1)` lưu lời giải tốt nhất từng gặp và đây là lời giải được báo cáo.

**Giải mã (hàm đánh giá).** Mỗi cá thể được đánh giá qua chuỗi:

$$\text{hoán vị } \pi \;\xrightarrow{\text{phép chia}}\; \{\text{lộ trình}_1, \dots, \text{lộ trình}_K\} \;\xrightarrow{(15)}\; T_i, \; t_{\text{end}} \;\xrightarrow{(16)}\; \overline{X}$$

Phép chia là chỗ duy nhất khác nhau giữa baseline và đóng góp: **chia tham lam** của [1] (2.6.1) hoặc **chia cân bằng** (mục dưới). Phần còn lại của GA giữ nguyên, nên mọi khác biệt về kết quả đến từ phép chia.

**Ràng buộc khả thi chung.** Cả hai phép chia dùng cùng một tiêu chí: năng lượng toàn lộ trình $0 \to \dots \to 0$ (bay, lơ lửng, truyền thông) không vượt $E_{\text{battery}}^{\text{UAV}}$, tức (A.9). Đây là (17e) đã bổ sung $E^{\text{hov}}$ như ghi chú ở 2.3.1. Năng lượng của mọi đoạn $\pi_{i+1..j}$ được tính một lần dưới dạng ma trận $E[i,j]$ bằng tổng tiền tố, rồi dùng chung cho cả hai phép chia.

##### Đóng góp: phép chia cân bằng thay cho phép chia tham lam

Giữ nguyên mục tiêu chọn $K$ của [1] (dùng ít UAV nhất cho một hoán vị), chỉ thay cách chia hoán vị thành các lộ trình. Phép chia là bài toán con bên trong hàm đánh giá, và $\overline{X}$ không tham gia bài toán con này.

Với hoán vị $\pi$ gồm $n$ nút, chỉ xét cách chia thành các đoạn liên tiếp:

1. $K^*$ là số đoạn ít nhất sao cho mọi đoạn thỏa pin (17e). Giá trị này bằng đúng $K$ của phép chia tham lam.
2. Trong các cách chia thành đúng $K^*$ đoạn khả thi, chọn cách **tối đa năng lượng tiêu thụ nhỏ nhất của một UAV**:
    $$\max \; \min_{u = 1, \dots, K^*} E_u \quad \text{s.t.} \quad E_u \le E_{\text{battery}}^{\text{UAV}}, \; \forall u$$
    với $E_u$ là năng lượng của toàn bộ lộ trình $0 \to \dots \to 0$ của UAV $u$.

Ý nghĩa: phép chia tham lam nhồi đầy các UAV đầu và để UAV cuối nhận phần còn lại; phép chia cân bằng phân tải đều giữa $K^*$ UAV. Vì công suất bay (~178 W) và công suất lơ lửng (~168 W) gần bằng nhau, năng lượng của một UAV gần tỉ lệ với thời gian lộ trình, nên cân bằng năng lượng gần như là cân bằng thời gian. Ảnh hưởng lên $\overline{X}$ là kết quả cần đo trong thí nghiệm, không phải mục tiêu của bài toán con.

Cài đặt bằng quy hoạch động trên các đoạn liên tiếp:
$$F[k][j] = \max_{\substack{i < j \\ E(i+1..j) \le E_{\text{battery}}^{\text{UAV}}}} \min\big( F[k-1][i], \; E(i+1..j) \big)$$
với $F[0][0] = +\infty$, các trạng thái không đạt được bằng $-\infty$, và đáp án là $F[K^*][n]$ (truy vết để lấy các điểm cắt). $E(i+1..j)$ là năng lượng lộ trình $0 \to \pi_{i+1} \to \dots \to \pi_j \to 0$, tính trong $O(1)$ bằng tổng tiền tố (năng lượng bay giữa các nút liên tiếp, năng lượng lơ lửng và truyền thông) cộng hai chặng ra/về trạm. Độ phức tạp $O(K^* n^2)$ cho mỗi lần đánh giá; vì được gọi trong mọi lần đánh giá nên được vector hóa bằng numpy: mỗi tầng $k$ là một phép $\min$/$\max$ trên ma trận $(n+1) \times (n+1)$ (`src/uavaoi/split.py`).

#### b. MIP

Mô hình (A.1)–(A.11) được giải bằng HiGHS [3] qua `scipy.optimize.milp` (`src/uavaoi/mip.py`, hàm `solve_mip`), với $K$ cho trước. Các UAV giống nhau nên mô hình được cài ở dạng hai chỉ số [2]: bỏ chỉ số UAV, $x_{ij} = 1$ nếu có một UAV bay thẳng từ $i$ đến $j$. Mỗi nút do đúng một UAV ghé nên mỗi nút chỉ cần một biến thời gian và một biến năng lượng, và mỗi lời giải có đúng một cách biểu diễn, không phụ thuộc cách đánh số UAV.

**Biến.** $x_{ij} \in \{0, 1\}$ với $i, j \in \mathcal{V}$, $i \ne j$; $t_i$ là mốc thời gian lấy mẫu tại nút $i$; $e_i$ là năng lượng UAV đã tiêu thụ khi xong nút $i$, tính từ lúc rời trạm; $t_{\text{end}}$.

**Mục tiêu.** (A.1), với $t_i$ là biến trực tiếp.

**Ràng buộc.** Ký hiệu $c_{ij} = T_{ij}^{\text{flg}} + T_j^{\text{hov}}$ và $E_j^{\text{srv}} = E_j^{\text{hov}} + E_j^{\text{com}}$.

$$\sum_{j \in \mathcal{V}} x_{ij} = \sum_{j \in \mathcal{V}} x_{ji} = 1, \quad \forall i \in \mathcal{S}_a \quad (B.1)$$

$$\sum_{j \in \mathcal{S}_a} x_{0j} \le K \quad (B.2)$$

$$t_i + c_{ij} - \mathbb{M}_{ij} (1 - x_{ij}) \le t_j \le t_i + c_{ij} + \mathbb{M}'_{ij} (1 - x_{ij}), \quad \forall i \in \mathcal{V}, \; j \in \mathcal{S}_a, \quad t_0 = 0 \quad (B.3)$$

$$e_j \ge e_i + E_{ij}^{\text{flg}} + E_j^{\text{srv}} - \mathbb{M}^e_{ij} (1 - x_{ij}), \quad E_{0i}^{\text{flg}} + E_i^{\text{srv}} \le e_i \le E_{\text{battery}}^{\text{UAV}} - E_{i0}^{\text{flg}}, \quad \forall i, j \in \mathcal{S}_a \quad (B.4)$$

$$t_{\text{end}} \ge t_i + T_{i0}^{\text{flg}}, \quad \forall i \in \mathcal{S}_a \quad (B.5)$$

- (B.1), (B.2) thay cho (A.2)–(A.4); (B.3) là (A.5a), (A.5b); (B.4) là (A.9) viết theo năng lượng tích lũy dọc lộ trình; (B.5) thay cho (A.7), (A.8). (A.6) không còn cần vì $t_i$ không tách theo UAV.
- (B.3): mốc thời gian tăng ngặt dọc mỗi cung nên loại mọi chu trình con không qua trạm, như ràng buộc Miller–Tucker–Zemlin [4].
- (B.5) không cần Big-M: theo bất đẳng thức tam giác, UAV ghé $i$ không về trạm sớm hơn $t_i + T_{i0}^{\text{flg}}$, và dấu bằng đạt tại nút cuối của lộ trình về muộn nhất.
- Big-M tính riêng cho từng cung từ cận của biến: $t_i \in [c_{0i}, \, T_{\max} - T_{i0}^{\text{flg}}]$, với $T_{\max} = \min\big(E_{\text{battery}}^{\text{UAV}} / \min(P_{\text{flg}}, P_{\text{hov}}), \; \sum_{i \in \mathcal{V}} \max_j T_{ij}^{\text{flg}} + \sum_i T_i^{\text{hov}}\big)$ là cận trên thời gian của một lộ trình; $\mathbb{M}_{ij} = \overline{t}_i + c_{ij} - \underline{t}_j$, $\mathbb{M}'_{ij} = \overline{t}_j - \underline{t}_i - c_{ij}$, $\mathbb{M}^e_{ij}$ tương tự với $e$. Cung $(i, j)$ mà lộ trình $0 \to i \to j \to 0$ đã vượt pin bị loại khỏi mô hình.

**Đầu ra.** Các lộ trình đọc từ $x$ được đánh giá bằng cùng hàm `evaluate_routes` của GA. Khi hết giới hạn thời gian, hàm trả về lời giải tốt nhất cùng cận dưới của $\overline{X}$ và gap. `tests/test_mip.py` đối chiếu MIP với lời giải vét cạn (mọi hoán vị, mọi cách cắt thành tối đa $K$ đoạn) trên bài toán 6 nút.

### 3.2 Giải pháp khác: NSGA-II cho $(\overline{X}, K)$

[1] đặt mục tiêu tối thiểu $\overline{X}$ với số UAV tối thiểu, nhưng không tối ưu $K$. Thí nghiệm 1 cho thấy chỉ số $\overline{X} \times K$ gần như hòa giữa hai phép chia. Mặt Pareto $(\overline{X}, K)$ cho thấy trực tiếp đánh đổi giữa hai đại lượng này.

TODO: Thiết kế và cài NSGA-II (DEAP) ở `src/uavaoi/nsga2.py`:

- **Cá thể:** hoán vị cùng một gen số nguyên $K$. Nếu $K < K^*$ của hoán vị thì sửa thành $K^*$.
- **Giải mã:** phép chia cân bằng thành đúng $K$ đoạn. Bài toán con vẫn là max-min năng lượng, $\overline{X}$ không tham gia; chỉ có $K$ do cá thể quyết định. Cần thêm tham số $K$ cho `balanced_split`.
- **Mục tiêu:** cực tiểu cả $\overline{X}$ và $K$, `weights=(-1.0, -1.0)`.
- **Toán tử:** OX và đảo đoạn cho phần hoán vị, đột biến $\pm 1$ cho $K$. Chọn lọc `tools.selNSGA2`, thuật toán `algorithms.eaMuPlusLambda`.

## 4. Các thí nghiệm

TODO (chung):

- Thêm topology lấy từ benchmark Solomon (tọa độ co giãn về vùng 1000 × 1000 m) bên cạnh topology ngẫu nhiên, để có dữ liệu benchmark đã công bố.
- Chép ảnh kết quả sang thư mục được commit (`results/` đang bị gitignore nên ảnh không đi theo repo).

### 4.1 Thí nghiệm 1: phép chia tham lam vs phép chia cân bằng

**Mục đích.** Đo ảnh hưởng của phép chia cân bằng (mục 3) lên $\overline{X}$ và $K$ so với phép chia tham lam của [1], khi dùng cùng một bộ tìm kiếm GA.

**Sinh dữ liệu** (`src/uavaoi/instance.py`, hàm `make_instance`). Mỗi bộ dữ liệu là một bài toán một vòng gồm:

- **Topology:** $M$ thiết bị IoT có tọa độ $(x_i, y_i)$ lấy ngẫu nhiên đều, độc lập trong vùng $[0, 1000] \times [0, 1000]$ m. Trạm (nút $0$) đặt tại $(0, 0)$. Khoảng cách giữa các nút là khoảng cách Euclid theo phương ngang.
- **Kích thước gói:** mỗi thiết bị nhận một $L_{P,i}$ lấy ngẫu nhiên đều từ $\{16, 32, 64\}$ byte [1, mục 4].
- **Thời gian mã hóa mỗi byte:** $\tau$ của ESP32 theo phương pháp mã hóa [1, Table 3]; với NoEnc, $\tau = 0$.
- **Các tham số còn lại** lấy theo mục 2.7. Từ đó tính trước $T_i^{\text{hov}}$ theo (7)–(9) và năng lượng phục vụ $E_i^{\text{hov}} + E_i^{\text{com}}$ theo (6), (10) cho từng nút.
- **Tất cả nút đều còn sống** ($\mathcal{S}_a = \mathcal{S}$), vì đây là bài toán một vòng.
- **Tái lập:** bộ dữ liệu thứ $t$ ($t = 0, \dots, 14$) với $M$ thiết bị được sinh bằng `numpy.random.default_rng` với seed $1000M + t$. Vì seed không phụ thuộc phương pháp mã hóa, cùng $(M, t)$ cho cùng tọa độ và cùng kích thước gói ở cả 4 phương pháp; chỉ $\tau$ khác nhau. Các giá trị $M$ khác nhau cho các topology độc lập với nhau.

**Thiết lập.**

- Bài toán một vòng, thiết bị ESP32, 4 phương pháp mã hóa (CP-ABE-BSW, KB-ABE-GPSW, KB-ABE-YCT, NoEnc), $M \in \{40, 60, 80, 100, 120\}$.
- 15 topology ngẫu nhiên cho mỗi giá trị $M$ (ít hơn 30 topology của [1] để rút ngắn thời gian chạy), dùng chung cho 4 phương pháp mã hóa. Tổng cộng $5 \times 4 \times 15 = 300$ ô.
- Ghép cặp: trong mỗi ô, hai lượt GA dùng chung bộ dữ liệu và chung seed của GA ($100000M + 1000 \cdot \text{chỉ số phương pháp} + t$); chỉ khác phép chia. Tham số GA theo mục 3.1a (quần thể 60, 1000 thế hệ).
- Thêm một cấu hình đối chứng (_resplit_): lấy hoán vị tốt nhất của GA + chia tham lam rồi chia lại bằng phép chia cân bằng, không tìm kiếm lại. Cấu hình này tách tác dụng của riêng phép chia khỏi tác dụng của quá trình tìm kiếm.
- Lệnh chạy: `python experiments/exp1_split.py --topologies 15`. Kết quả ở `results/exp1_split/` (runs.csv, summary.csv, convergence.csv, aoi_vs_M.png).

**Kết quả.** Trung bình trên 15 topology; "giảm" là mức giảm $\overline{X}$ trung bình theo cặp của GA + chia cân bằng so với GA + chia tham lam; "thắng" là số cặp có $\overline{X}$ nhỏ hơn; "p" là p-value của kiểm định hạng có dấu Wilcoxon theo cặp, hai phía, trên 15 cặp $\overline{X}$ (giả thuyết $H_0$: hai phép chia cho $\overline{X}$ như nhau).

| Phương pháp | $M$ | $\overline{X}$ tham lam (s) | $\overline{X}$ cân bằng (s) | Giảm | Thắng | p (Wilcoxon) | $K$ tham lam | $K$ cân bằng | $t_{\text{end}}$ tham lam (s) | $t_{\text{end}}$ cân bằng (s) |
| ----------- | --- | --------------------------- | --------------------------- | ----- | ----- | ------------ | ------------ | ------------ | ----------------------------- | ----------------------------- |
| CP-ABE-BSW  | 40  | 202.5 ± 9.0                 | 174.2 ± 5.5                 | 13.8% | 15/15 | 6.1e-05      | 4.20         | 5.00         | 522.0                         | 445.0                         |
| CP-ABE-BSW  | 60  | 207.6 ± 6.4                 | 190.8 ± 8.3                 | 8.1%  | 14/15 | 1.2e-04      | 6.20         | 6.60         | 536.3                         | 484.3                         |
| CP-ABE-BSW  | 80  | 214.9 ± 6.7                 | 198.0 ± 5.5                 | 7.8%  | 15/15 | 6.1e-05      | 8.20         | 8.67         | 547.7                         | 497.4                         |
| CP-ABE-BSW  | 100 | 218.9 ± 3.5                 | 207.2 ± 6.3                 | 5.3%  | 15/15 | 6.1e-05      | 10.00        | 10.53        | 551.3                         | 512.5                         |
| CP-ABE-BSW  | 120 | 222.5 ± 5.8                 | 213.5 ± 4.9                 | 4.0%  | 15/15 | 6.1e-05      | 12.33        | 12.73        | 551.2                         | 521.1                         |
| KB-ABE-GPSW | 40  | 192.3 ± 9.5                 | 165.4 ± 7.3                 | 13.8% | 15/15 | 6.1e-05      | 3.27         | 3.93         | 504.0                         | 416.7                         |
| KB-ABE-GPSW | 60  | 201.0 ± 7.1                 | 179.1 ± 8.2                 | 10.8% | 15/15 | 6.1e-05      | 4.73         | 5.07         | 516.7                         | 453.3                         |
| KB-ABE-GPSW | 80  | 208.6 ± 4.2                 | 189.4 ± 5.7                 | 9.2%  | 15/15 | 6.1e-05      | 6.27         | 6.53         | 529.9                         | 473.8                         |
| KB-ABE-GPSW | 100 | 213.8 ± 5.4                 | 202.8 ± 4.0                 | 5.1%  | 14/15 | 1.8e-04      | 7.53         | 8.00         | 543.0                         | 497.5                         |
| KB-ABE-GPSW | 120 | 219.9 ± 3.5                 | 208.4 ± 5.2                 | 5.2%  | 14/15 | 3.1e-04      | 9.13         | 9.53         | 542.4                         | 504.6                         |
| KB-ABE-YCT  | 40  | 190.9 ± 7.9                 | 165.6 ± 7.9                 | 13.1% | 15/15 | 6.1e-05      | 3.07         | 3.53         | 498.3                         | 418.4                         |
| KB-ABE-YCT  | 60  | 200.7 ± 8.8                 | 177.4 ± 7.3                 | 11.6% | 15/15 | 6.1e-05      | 4.80         | 5.00         | 513.8                         | 451.1                         |
| KB-ABE-YCT  | 80  | 208.6 ± 5.1                 | 189.5 ± 5.9                 | 9.2%  | 15/15 | 6.1e-05      | 6.00         | 6.20         | 529.9                         | 471.3                         |
| KB-ABE-YCT  | 100 | 212.8 ± 7.6                 | 199.0 ± 4.1                 | 6.4%  | 15/15 | 6.1e-05      | 7.20         | 7.87         | 538.6                         | 489.0                         |
| KB-ABE-YCT  | 120 | 219.5 ± 5.6                 | 207.7 ± 6.6                 | 5.3%  | 13/15 | 3.1e-04      | 9.07         | 9.20         | 544.5                         | 501.8                         |
| NoEnc       | 40  | 169.8 ± 14.9                | 144.3 ± 6.3                 | 14.5% | 14/15 | 1.8e-04      | 2.33         | 3.00         | 471.2                         | 377.6                         |
| NoEnc       | 60  | 177.8 ± 6.3                 | 161.1 ± 5.0                 | 9.3%  | 15/15 | 6.1e-05      | 3.53         | 4.00         | 497.2                         | 422.8                         |
| NoEnc       | 80  | 189.3 ± 6.3                 | 174.8 ± 7.2                 | 7.6%  | 15/15 | 6.1e-05      | 4.33         | 5.00         | 520.4                         | 451.0                         |
| NoEnc       | 100 | 194.7 ± 7.9                 | 186.0 ± 5.2                 | 4.4%  | 12/15 | 2.6e-03      | 5.47         | 6.00         | 519.2                         | 464.6                         |
| NoEnc       | 120 | 206.6 ± 5.1                 | 197.3 ± 5.4                 | 4.4%  | 12/15 | 8.5e-04      | 6.53         | 7.00         | 533.7                         | 488.5                         |

![X̄ theo M](../results/exp1_split/aoi_vs_M.png)

**Nhận xét.**

- **$\overline{X}$.** GA + chia cân bằng có $\overline{X}$ nhỏ hơn ở 288/300 cặp, giảm 4–14,5%. Mức giảm lớn nhất ở $M = 40$ và nhỏ dần khi $M$ tăng. $t_{\text{end}}$ giảm 30–94 s: các lộ trình đều hơn nên UAV về trạm cuối cùng về sớm hơn.
- **Kiểm định Wilcoxon.** Cả 20 ô đều có $p < 0{,}05$; p nhỏ nhất là $6{,}1 \times 10^{-5}$, mức nhỏ nhất có thể đạt được với 15 cặp khi phép chia cân bằng thắng cả 15. Nếu hiệu chỉnh Bonferroni cho 20 phép kiểm định (ngưỡng $0{,}05 / 20 = 0{,}0025$), 19/20 ô vẫn có ý nghĩa; ô duy nhất không đạt là NoEnc, $M = 100$ ($p = 2{,}6 \times 10^{-3}$, thắng 12/15). Gộp cả 300 cặp: $p = 5{,}2 \times 10^{-50}$.
- **$K$ không giữ nguyên.** Với một hoán vị cho trước, hai phép chia cho cùng $K$. Nhưng GA + chia cân bằng hội tụ về những hoán vị khác, có $K$ trung bình lớn hơn 0,13–0,8 UAV. Để tách phần lợi do dùng thêm UAV: xét riêng 145 cặp có cùng $K$, phép chia cân bằng vẫn thắng 140 cặp, $\overline{X}$ giảm trung bình 8,8%. Vậy phần lớn lợi ích đến từ việc chia đều, không chỉ từ việc dùng thêm UAV.
- **Chỉ số $\overline{X} \times K$** gần như hòa: phép chia cân bằng tốt hơn ở 151/300 cặp, trung bình kém hơn 1,0%. Theo chỉ số kết hợp này, phép chia cân bằng không cải thiện rõ.
- **Đối chứng _resplit_** không tốt hơn phép chia tham lam ở cặp nào: kém hơn ở 174 cặp, và bằng đúng ở 126 cặp còn lại (phép chia cân bằng trả về đúng cách chia của tham lam). Theo từng ô, $\overline{X}$ tăng trung bình 1,2–23,6%. Chia cân bằng lại một hoán vị vốn được tối ưu cho phép chia tham lam thì không có lợi. Lợi ích chỉ xuất hiện khi GA tìm kiếm cùng với phép chia cân bằng, tức là tìm được các hoán vị hợp với phép chia đó.
- **Hội tụ.** Trong 100 thế hệ cuối, $\overline{X}$ tốt nhất vẫn giảm thêm khoảng 0,35% với phép chia tham lam và 0,39% với phép chia cân bằng. GA chưa hội tụ hẳn, nhưng mức còn lại tương đương ở hai cấu hình, nên so sánh vẫn công bằng. Thời gian một lượt GA trung bình là 29 s (tham lam) và 43 s (cân bằng).

### 4.2 Thí nghiệm 2: MIP vs GA

**Mục đích.** Đo khoảng cách giữa $\overline{X}$ của GA (hai phép chia) và $\overline{X}$ tối ưu ở cùng $K$, cùng thời gian giải của MIP (mục 3.1b) theo $M$.

**Thiết lập.**

- Bài toán một vòng, ESP32, CP-ABE-BSW và NoEnc, $M \in \{5, 6, 7, 8\}$, 10 topology cho mỗi $M$, sinh như Thí nghiệm 1 (seed $1000M + t$).
- Hai mức pin UAV: 100 kJ (mục 2.7) và 40 kJ. Với 100 kJ, 158/160 lời giải GA ở $M \le 8$ dùng $K = 1$, khi đó hai phép chia cho cùng một lời giải; với 40 kJ, 124/160 lời giải dùng $K$ từ 2 đến 4, nên so được hai phép chia.
- Mỗi ô chạy GA + chia tham lam và GA + chia cân bằng (tham số và seed GA như Thí nghiệm 1), rồi giải MIP với $K$ bằng $K$ của từng lời giải GA (giới hạn 600 s, `mip_rel_gap` $= 10^{-4}$). Tổng cộng $2 \times 4 \times 2 \times 10 = 160$ ô.
- Gap $= (\overline{X}_{\text{GA}} - \overline{X}_{\text{MIP}}) / \overline{X}_{\text{MIP}}$; "đạt" là số topology có gap $< 0{,}01\%$ (dung sai của MIP).
- Lệnh chạy: `python experiments/exp2_mip.py`. Kết quả ở `results/exp2_mip/` (runs.csv, summary.csv, gap_time.png).

**Kết quả.** MIP chứng minh được tối ưu ở cả 175 lần giải. Gap ghi dạng trung bình (lớn nhất) trên 10 topology.

| Pin    | Phương pháp | $M$ | $K$ TB | Thời gian MIP TB / max (s) | Gap tham lam  | Đạt   | Gap cân bằng  | Đạt   |
| ------ | ----------- | --- | ------ | -------------------------- | ------------- | ----- | ------------- | ----- |
| 100 kJ | CP-ABE-BSW  | 5   | 1,00   | 0,24 / 0,31                | 0,00 (0,00)   | 10/10 | 0,00 (0,00)   | 10/10 |
| 100 kJ | CP-ABE-BSW  | 6   | 1,00   | 0,96 / 1,29                | 0,00 (0,00)   | 10/10 | 0,00 (0,00)   | 10/10 |
| 100 kJ | CP-ABE-BSW  | 7   | 1,00   | 9,37 / 10,23               | 0,27 (2,35)   | 8/10  | 0,27 (2,35)   | 8/10  |
| 100 kJ | CP-ABE-BSW  | 8   | 1,10   | 59,61 / 85,59              | 0,12 (0,81)   | 8/10  | 2,18 (13,84)  | 6/10  |
| 100 kJ | NoEnc       | 5   | 1,00   | 0,18 / 0,41                | 0,00 (0,00)   | 10/10 | 0,00 (0,00)   | 10/10 |
| 100 kJ | NoEnc       | 6   | 1,00   | 0,62 / 1,00                | 0,00 (0,00)   | 10/10 | 0,00 (0,00)   | 10/10 |
| 100 kJ | NoEnc       | 7   | 1,00   | 3,51 / 5,13                | 0,49 (4,87)   | 9/10  | 0,49 (4,87)   | 9/10  |
| 100 kJ | NoEnc       | 8   | 1,00   | 22,00 / 63,74              | 2,02 (20,25)  | 9/10  | 2,02 (20,25)  | 9/10  |
| 40 kJ  | CP-ABE-BSW  | 5   | 2,25   | 0,24 / 0,42                | 11,74 (53,00) | 5/10  | 1,98 (12,68)  | 7/10  |
| 40 kJ  | CP-ABE-BSW  | 6   | 2,45   | 0,80 / 1,26                | 4,48 (23,56)  | 5/10  | 3,79 (23,49)  | 6/10  |
| 40 kJ  | CP-ABE-BSW  | 7   | 3,10   | 2,85 / 5,87                | 5,78 (15,99)  | 3/10  | 3,78 (17,91)  | 3/10  |
| 40 kJ  | CP-ABE-BSW  | 8   | 3,65   | 7,62 / 18,17               | 6,28 (13,70)  | 2/10  | 4,13 (12,10)  | 2/10  |
| 40 kJ  | NoEnc       | 5   | 1,15   | 0,24 / 0,41                | 0,03 (0,31)   | 9/10  | 1,77 (17,36)  | 8/10  |
| 40 kJ  | NoEnc       | 6   | 1,45   | 0,75 / 1,37                | 7,38 (48,41)  | 7/10  | 4,19 (26,90)  | 6/10  |
| 40 kJ  | NoEnc       | 7   | 1,65   | 3,20 / 8,08                | 8,75 (27,74)  | 5/10  | 11,34 (24,19) | 2/10  |
| 40 kJ  | NoEnc       | 8   | 1,95   | 6,02 / 11,34               | 10,36 (21,78) | 0/10  | 6,31 (11,36)  | 0/10  |

![Gap và thời gian MIP theo M](../results/exp2_mip/gap_time.png)

**Nhận xét.**

- **$K = 1$ (pin 100 kJ).** GA đạt tối ưu ở 74/80 lượt với phép chia tham lam và 72/80 với phép chia cân bằng; gap trung bình không quá 2,2%. Với một UAV, bài toán chỉ còn là chọn thứ tự, và GA tìm thứ tự gần tối ưu.
- **$K \ge 2$ (pin 40 kJ).** Gap trung bình lên tới 11,7%, và số topology đạt tối ưu giảm theo $M$, đến 0/10 ở NoEnc, $M = 8$. Phép chia cân bằng có gap trung bình nhỏ hơn phép chia tham lam ở 6/8 ô (cả 4 ô CP-ABE-BSW); hai ô ngược lại là NoEnc với $M = 5$ và $M = 7$.
- **Nguồn của gap là phép chia.** Ở $M = 5$ (120 hoán vị), lời giải của GA trùng với lời giải tốt nhất trên mọi hoán vị với cùng phép chia ở 38/40 lượt, trong khi gap vẫn lên tới 53%. Mỗi phép chia chỉ sinh ra các lộ trình là đoạn liên tiếp của hoán vị, cắt theo tiêu chí năng lượng (nhồi đầy hoặc cân bằng) chứ không theo $\overline{X}$, nên lời giải tối ưu ở cùng $K$ có thể nằm ngoài tập lời giải mà GA biểu diễn được.
- **Thời gian giải MIP** tăng 3–10 lần cho mỗi nút thêm vào ở pin 100 kJ ($K = 1$, lộ trình dài) và 2–4 lần ở pin 40 kJ. Ở $M = 10$–$15$ với pin 100 kJ và giới hạn 60 s, MIP không chứng minh được tối ưu (cận dưới thấp hơn nghiệm 30–75%), nên lưới dừng ở $M = 8$.

### 4.3 Thí nghiệm 3: NSGA-II

TODO:

- Vẽ mặt Pareto $(\overline{X}, K)$ cho từng $(M, \text{phương pháp})$; đặt các lời giải của GA đơn mục tiêu (tham lam, cân bằng) lên cùng hình.
- Tính hypervolume; trả lời câu hỏi thêm một UAV thì $\overline{X}$ giảm được bao nhiêu.

### 4.4 Thí nghiệm 4: thiết bị RE-Mote

TODO: Lặp lại Thí nghiệm 1 với RE-Mote (tương ứng [1, Fig. 3]).

### 4.5 Thí nghiệm 5: mô phỏng nhiều vòng

TODO:

- $M = 100$, 100 vòng, ESP32 và RE-Mote (tương ứng [1, Fig. 4–6]). Đo $\overline{X}$, $K$ theo vòng và số nút cạn năng lượng.
- Cài `src/uavaoi/simulation.py`; chọn giá trị $P_{\text{proc}}$ kèm nguồn trích dẫn (không có trong [1], xem 2.3.2).
- Lưu kết quả sau mỗi vòng để chạy tiếp được khi bị ngắt. Khối lượng tính toán lớn: có thể giảm số thế hệ của GA, hoặc chỉ báo cáo các vòng 40, 60, 80, 100 như [1].

### 4.6 Thí nghiệm 6: độ nhạy

TODO:

- Tham số GA: kích thước quần thể, số thế hệ, $p_c$, $p_m$, toán tử (OX vs PMX, đảo đoạn vs `mutShuffleIndexes`); vẽ đường hội tụ.
- Tham số mô hình: $E_{\text{battery}}^{\text{UAV}}$, kích thước gói.

## Tài liệu tham khảo

[1] N. Tekin, "Age of Information minimization for secure data collection in multi UAV-assisted IoT applications," _Internet of Things_, vol. 33, p. 101672, 2025. doi: [10.1016/j.iot.2025.101672](https://doi.org/10.1016/j.iot.2025.101672). Bản PDF: [docs/paper](../docs/paper/Age%20of%20Information%20minimization%20for%20secure%20data%20collection%20in%20multi%20UAV-assisted%20IoT%20applications.pdf)

[2] P. Toth and D. Vigo (eds.), _The Vehicle Routing Problem_, SIAM Monographs on Discrete Mathematics and Applications, 2002. doi: [10.1137/1.9780898718515](https://doi.org/10.1137/1.9780898718515).

[3] Q. Huangfu and J. A. J. Hall, "Parallelizing the dual revised simplex method," _Mathematical Programming Computation_, vol. 10, no. 1, pp. 119–142, 2018. doi: [10.1007/s12532-017-0130-5](https://doi.org/10.1007/s12532-017-0130-5).

[4] C. E. Miller, A. W. Tucker, and R. A. Zemlin, "Integer programming formulation of traveling salesman problems," _Journal of the ACM_, vol. 7, no. 4, pp. 326–329, 1960. doi: [10.1145/321043.321046](https://doi.org/10.1145/321043.321046).
