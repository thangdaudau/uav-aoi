# UAV-IoT data collection tối ưu AoI

## 1. Giới thiệu

Mô hình bài toán và các thí nghiệm trong dự án này dựa trên [1]. Dự án phát triển thêm một số hướng mở ra từ [1], trong phạm vi nội dung môn Tính toán tiến hóa (IT4906).

Máy bay không người lái (Unmanned aerial vehicles - UAVs) thu thập dữ liệu trong ứng dụng IoT nhạy cảm với thời gian, có **bảo mật**, có **độ trễ**, có tính đến **mức tiêu thụ năng lượng**, tối thiểu hóa AoI.

Tuổi dữ liệu (Age of Information - AoI) đo độ tươi mới của dữ liệu là thời gian trôi qua kể từ lần gần nhất dữ liệu được tạo ra ở nguồn của nó cho đến khi chiếc UAV cuối cùng trở về trạm sạc gốc.

### Mục tiêu bài toán

Thu thập dữ liệu có bảo mật (mã hóa ABE), có tính chi phí độ trễ và năng lượng của mã hóa trên cả UAV lẫn thiết bị IoT, thỏa giới hạn pin của cả hai, với **mục tiêu phân cấp**:

1. **Tối thiểu số UAV $K$.**
2. **Với $K$ đó, tối thiểu AoI trung bình $\overline{X}$** (16).

Hai lời giải được so sánh theo $K$ trước; cùng $K$ thì so theo $\overline{X}$. Phát biểu đầy đủ ở 2.6.4.
- **Đánh giá**: $\overline{X}$ và $K$ được kết hợp trong chỉ số chuẩn hóa $\dfrac{\overline{X} \times K}{\max(\overline{X} \times K)}$ để so sánh các phương pháp mã hóa [1, Fig. 2c, 3c]. Tập lấy $\max$ không được định nghĩa tường minh trong [1]; có thể hiểu là giá trị lớn nhất trên các cấu hình được so sánh trong cùng một hình (các phương pháp mã hóa và các giá trị $M$). Chỉ số này chỉ dùng để đánh giá kết quả, không tham gia quá trình tối ưu.
- **Mục tiêu phân tích** (thí nghiệm): ảnh hưởng của phương pháp mã hóa (CP-ABE-BSW, KB-ABE-GPSW, KB-ABE-YCT, không mã hóa) và loại thiết bị (ESP32, RE-Mote) lên $\overline{X}$, $K$ và số nút IoT cạn năng lượng theo số vòng.

> Đánh số phương trình: các phương trình (1)–(17f) giữ đúng số thứ tự trong [1]; các phương trình (A.x) và (11') là phần bổ sung của nhóm.

## 2. Mô hình hóa

**Vòng (round)** [1, mục 4]: khoảng thời gian tất cả UAV đồng thời cất cánh từ trạm, thăm các thiết bị IoT theo lộ trình được giao rồi quay về trạm. Giả thiết UAV được sạc đầy lại giữa các vòng.

Bài toán gồm hai tầng (trong [1], hai tầng này được trình bày lẫn với nhau):

| Tầng                                                     | Nội dung                                                                                                                      | Mục / phương trình                                   |
| -------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------- |
| **Tối ưu trong một vòng** (phần được mô hình hóa tối ưu) | Cho tập nút còn sống và kích thước gói của vòng, tìm lộ trình các UAV với $K$ nhỏ nhất, rồi $\overline{X}$ nhỏ nhất, thỏa pin UAV | 2.1, 2.2, 2.3.1, 2.4, 2.5, 2.6; (1)–(10), (14)–(17e) |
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

Số UAV $K$ **không cho trước**: số UAV khả dụng được giả thiết là không giới hạn; $K$ là đầu ra của bài toán một vòng (có thể khác nhau giữa các vòng) và là mục tiêu thứ nhất (2.6.4).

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

Với cùng $K$, các UAV đầu bị nhồi đầy còn UAV cuối có thể rất ngắn, nên các lộ trình lệch nhau; $t_{\text{end}}$ do lộ trình dài nhất quyết định nên lớn, làm $\overline{X}$ tăng.

**Phê bình.** [1] có công mô hình hóa bài toán sát thực tế: độ trễ và năng lượng mã hóa ABE đo trên thiết bị thật, năng lượng UAV theo mô hình rotor, giới hạn pin ở cả UAV lẫn thiết bị IoT, mô phỏng nhiều vòng đến khi nút cạn năng lượng. Phần tối ưu thì sai so với chính mục tiêu [1] tuyên bố, "tối thiểu AoI với số UAV tối thiểu":

- $K$ không có trong mô hình (17) và không được tối ưu ở bất kỳ đâu. Hàm mục tiêu (17a) chỉ có $\overline{X}$.
- (17) không có biến thứ tự ghé thăm, nên không tính được $T_i$ theo (15). Đây không phải một mô hình tối ưu đầy đủ của chính bài toán được đặt ra; toàn bộ phần thứ tự và $K$ nằm ngầm trong thuật toán.
- $K$ là số đoạn mà phép chia tham lam cắt ra từ hoán vị có $\overline{X}$ tốt nhất: ít UAV nhất cho **một thứ tự**, không phải ít UAV nhất cho **bài toán**. Hàm mục tiêu vì vậy lấp lửng, không tối ưu $K$ mà cũng không tối ưu $\overline{X}$:
    - **Dùng thừa UAV mà AoI còn tệ hơn.** Với cấu hình như [1] (chia tham lam, fitness chỉ có $\overline{X}$), có topology lời giải dùng 4 UAV với $\overline{X} = 78{,}0$ s, trong khi 3 UAV là đủ và tối ưu với 3 UAV là $72{,}2$ s (5.2).
    - **Chặn lời giải tốt.** Một hoán vị chỉ được đánh giá ở đúng số UAV ít nhất của nó; lời giải tốt nhất ở số UAV mà GA chọn có thể không bao giờ được xét (ví dụ ở 5.2).
- Các cặp $(K, \overline{X})$ trong bảng kết quả của [1] vì vậy không cho biết số UAV cần thiết, cũng không cho biết AoI tốt nhất đạt được với số UAV đó.

Đồ án dùng mục tiêu phân cấp (2.6.4): $K$ nhỏ nhất trước, rồi $\overline{X}$ nhỏ nhất với $K$ đó; giải mã bằng phép chia tối ưu $\overline{X}$ (đóng góp), với phép chia tham lam làm baseline và phép chia cân bằng năng lượng làm cấu hình so sánh (mục 3).

Các mục 2.6.2–2.6.7 dưới đây là **phần bổ sung của nhóm**, không có trong [1]: phát biểu bài toán một vòng dưới dạng bài toán định tuyến nhiều phương tiện (VRP), làm rõ các ràng buộc thứ tự và thời gian. Mô hình (A.1)–(A.11) cho $\overline{X}$ nhỏ nhất với tối đa $K$ UAV; mục tiêu phân cấp dùng mô hình này với $K$ nhỏ nhất khả thi (2.6.4).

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

Mục tiêu phân cấp. Thứ nhất, số UAV nhỏ nhất để phục vụ hết $\mathcal{S}_a$:

$$K_{\min} = \min \big\{ K : \text{(A.2)–(A.11) có nghiệm với } \mathcal{D} = \{1, \dots, K\} \big\} \quad (A.0)$$

Thứ hai, với $\mathcal{D} = \{1, \dots, K_{\min}\}$, cực tiểu hóa tuổi thông tin trung bình ($\overline{X}$) của các thiết bị IoT còn hoạt động khi UAV cuối cùng hạ cánh về trạm sạc:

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
| Fitness             | $(K, \overline{X})$, cực tiểu hóa theo thứ tự từ điển                                            | `creator.create("FitnessLex", base.Fitness, weights=(-1.0, -1.0))`        |
| Cá thể              | hoán vị của $\mathcal{S}_a$                                                                      | `creator.Individual(list)`, `random.sample` + `tools.initIterate`         |
| Quần thể            | 60 cá thể khởi tạo ngẫu nhiên (bằng popSize của CSA [1, Alg. 1])                                  | `tools.initRepeat`                                                        |
| Đánh giá            | giải mã hoán vị, xem bên dưới                                                                    | `toolbox.evaluate` trả về `(K, X̄)`                                        |
| Lai ghép            | Order crossover (OX), $p_c = 0.8$                                                                 | `tools.cxOrdered`                                                         |
| Đột biến            | đảo đoạn (inversion), $p_m = 0.2$                                                                 | `tools.mutInversion`                                                      |
| Chọn lọc            | tournament, kích thước 3                                                                         | `tools.selTournament(tournsize=3)`                                        |
| Thuật toán          | GA thế hệ (generational), 1000 thế hệ (bằng maxIt của [1]); lưu lời giải tốt nhất từng gặp        | `algorithms.eaSimple` + `tools.HallOfFame(1)`                             |
| Ghi log             | mỗi thế hệ: $(K, \overline{X})$ của cá thể tốt nhất, avg và std của $\overline{X}$               | `tools.Statistics` + `tools.Logbook`                                      |

Giải thích các lựa chọn:

- **Fitness.** Cặp $(K, \overline{X})$ với trọng số $(-1, -1)$; DEAP so sánh fitness nhiều giá trị theo thứ tự từ điển, nên ít UAV hơn luôn thắng, cùng số UAV thì $\overline{X}$ nhỏ hơn thắng, đúng với (A.0), (A.1). Cơ chế tìm $K_{\min}$ (mục dưới) thay cặp này bằng $(V_K, \overline{X})$ với $K$ mục tiêu. Vì fitness cực tiểu hóa nên không dùng chọn lọc quay số (`selRoulette` của DEAP chỉ đúng cho bài toán cực đại với fitness dương); tournament chỉ so sánh thứ tự nên không bị ảnh hưởng.
- **Biểu diễn.** Cá thể là một hoán vị, cùng kiểu với ví dụ TSP của DEAP và với antibody của CSA [1]. Hoán vị chỉ mã hóa thứ tự; cách chia thành các lộ trình (từ đó có $K$) do phép chia quyết định khi giải mã. Do `cxOrdered` dùng giá trị gen làm chỉ số mảng, cá thể là hoán vị của $0..n-1$, gen $g$ ứng với nút $g+1$ (nút $0$ là trạm).
- **Lai ghép OX** giữ một đoạn liên tiếp của cha và thứ tự tương đối của các nút còn lại theo mẹ. Phép chia cắt hoán vị thành các đoạn liên tiếp nên đoạn con được bảo toàn có thể giữ nguyên cả một lộ trình tốt.
- **Đột biến đảo đoạn** đảo ngược thứ tự giữa hai vị trí ngẫu nhiên, tương đương một bước 2-opt; đây cũng là phép "reverse mutation" của CSA [1].
- **`eaSimple`** thay toàn bộ quần thể mỗi thế hệ (không giữ cá thể ưu tú); `HallOfFame(1)` lưu lời giải tốt nhất từng gặp và đây là lời giải được báo cáo.

**Giải mã (hàm đánh giá).** Mỗi cá thể được đánh giá qua chuỗi:

$$\text{hoán vị } \pi \;\xrightarrow{\text{phép chia}}\; \{\text{lộ trình}_1, \dots, \text{lộ trình}_K\} \;\xrightarrow{(15)}\; T_i, \; t_{\text{end}} \;\xrightarrow{(16)}\; \overline{X}$$

Phép chia là chỗ duy nhất khác nhau giữa các cấu hình: **chia tham lam** của [1] (2.6.1), **chia cân bằng năng lượng** và **chia tối ưu $\overline{X}$** (các mục dưới). Phần còn lại của GA giữ nguyên, nên mọi khác biệt về kết quả đến từ phép chia.

**Ràng buộc khả thi chung.** Cả ba phép chia dùng cùng một tiêu chí: năng lượng toàn lộ trình $0 \to \dots \to 0$ (bay, lơ lửng, truyền thông) không vượt $E_{\text{battery}}^{\text{UAV}}$, tức (A.9). Đây là (17e) đã bổ sung $E^{\text{hov}}$ như ghi chú ở 2.3.1. Năng lượng của mọi đoạn $\pi_{i+1..j}$ được tính một lần dưới dạng ma trận $E[i,j]$ bằng tổng tiền tố, rồi dùng chung cho cả ba phép chia.

##### Phép chia cân bằng năng lượng

Dùng cùng số đoạn với phép chia tham lam (ít UAV nhất cho hoán vị), chỉ thay cách chia hoán vị thành các lộ trình. Phép chia là bài toán con bên trong hàm đánh giá, và $\overline{X}$ không tham gia bài toán con này.

Với hoán vị $\pi$ gồm $n$ nút, chỉ xét cách chia thành các đoạn liên tiếp:

1. $K^*$ là số đoạn ít nhất sao cho mọi đoạn thỏa pin (17e). Giá trị này bằng đúng $K$ của phép chia tham lam.
2. Trong các cách chia thành đúng $K^*$ đoạn khả thi, chọn cách **tối đa năng lượng tiêu thụ nhỏ nhất của một UAV**:
    $$\max \; \min_{u = 1, \dots, K^*} E_u \quad \text{s.t.} \quad E_u \le E_{\text{battery}}^{\text{UAV}}, \; \forall u$$
    với $E_u$ là năng lượng của toàn bộ lộ trình $0 \to \dots \to 0$ của UAV $u$.

Ý nghĩa: phép chia tham lam nhồi đầy các UAV đầu và để UAV cuối nhận phần còn lại; phép chia cân bằng phân tải đều giữa $K^*$ UAV. Vì công suất bay (~178 W) và công suất lơ lửng (~168 W) gần bằng nhau, năng lượng của một UAV gần tỉ lệ với thời gian lộ trình, nên cân bằng năng lượng gần như là cân bằng thời gian. Ảnh hưởng lên $\overline{X}$ là kết quả cần đo trong thí nghiệm, không phải mục tiêu của bài toán con.

Cài đặt bằng quy hoạch động trên các đoạn liên tiếp:
$$F[k][j] = \max_{\substack{i < j \\ E(i+1..j) \le E_{\text{battery}}^{\text{UAV}}}} \min\big( F[k-1][i], \; E(i+1..j) \big)$$
với $F[0][0] = +\infty$, các trạng thái không đạt được bằng $-\infty$, và đáp án là $F[K^*][n]$ (truy vết để lấy các điểm cắt). $E(i+1..j)$ là năng lượng lộ trình $0 \to \pi_{i+1} \to \dots \to \pi_j \to 0$, tính trong $O(1)$ bằng tổng tiền tố (năng lượng bay giữa các nút liên tiếp, năng lượng lơ lửng và truyền thông) cộng hai chặng ra/về trạm. Độ phức tạp $O(K^* n^2)$ cho mỗi lần đánh giá; vì được gọi trong mọi lần đánh giá nên được vector hóa bằng numpy: mỗi tầng $k$ là một phép $\min$/$\max$ trên ma trận $(n+1) \times (n+1)$ (`src/uavaoi/split.py`).

##### Đóng góp: phép chia tối ưu $\overline{X}$

Phép chia tối ưu đúng hàm mục tiêu của bài toán, như phép chia trong GA cho VRP [5] và cho bài toán tối thiểu tổng thời điểm đến [6]. $K^*$ giữ như trên (số đoạn ít nhất, bằng $K$ của phép chia tham lam); trong các cách chia thành đúng $K^*$ đoạn khả thi pin, chọn cách có $\overline{X}$ nhỏ nhất (`aoi_split`).

Với đoạn $\pi_{i+1..j}$ làm một lộ trình, ký hiệu $D(i, j)$ là thời điểm UAV về trạm và $S(i, j)$ là tổng $T_k$ theo (15) của các nút trong đoạn. Mọi UAV xuất phát lúc $t = 0$ nên $T_k$ chỉ phụ thuộc lộ trình chứa nó, và
$$\overline{X} = \max_{u} D_u - \frac{1}{n} \sum_{u} S_u .$$
$D$ và $S$ của mọi đoạn tính một lần dưới dạng ma trận bằng tổng tiền tố, như $E[i, j]$.

Số hạng thứ hai tách được theo lộ trình, số hạng thứ nhất thì không. Với mỗi ngưỡng $\tau$ của $t_{\text{end}}$:
$$G(\tau) = \max \sum_u S_u \quad \text{trên các cách chia thành } K^* \text{ đoạn khả thi pin có mọi } D_u \le \tau,$$
tính bằng quy hoạch động $F[k][j] = \max_{i < j,\, D(i,j) \le \tau} \big(F[k-1][i] + S(i, j)\big)$ trong $O(K^* n^2)$. Khi đó $\overline{X}^* = \min_\tau \big(\tau - G(\tau)/n\big)$, với $\tau$ chạy trên các giá trị $D(i, j)$, và cách chia đạt $G$ tại $\tau$ tối ưu là lời giải.

$G$ không giảm theo $\tau$, nên trên một khoảng ứng viên $(a, b)$ mọi $\tau$ đều có $\tau - G(\tau)/n \ge a - G(b)/n$. Phép chia duyệt các khoảng theo nhánh cận: tính $G$ ở hai đầu, bỏ khoảng nếu cận dưới không nhỏ hơn $\overline{X}$ tốt nhất đã có, ngược lại chia đôi. Ứng viên giới hạn trong $[\tau_{\min}, \; \tau_{\min} + (G(\infty) - G(\tau_{\min}))/n]$, với $\tau_{\min}$ là giá trị nhỏ nhất của $\max_u D_u$ trên các cách chia khả thi (quy hoạch động min–max). Ở $M = 40$–$120$, một lần gọi mất 0,7–4 ms, chậm hơn phép chia cân bằng năng lượng 4–6,6 lần.

**Khớp với mục tiêu phân cấp.** Mọi lời giải dùng $K_{\min}$ UAV đều biểu diễn được: nối các lộ trình của nó thành một hoán vị, hoán vị này cắt được thành $K_{\min}$ đoạn khả thi nên $K^* \le K_{\min}$, và $K^* \ge K_{\min}$ vì $K_{\min}$ nhỏ nhất trên toàn bài toán; vậy $K^* = K_{\min}$ và phép chia xét mọi cách cắt thành $K_{\min}$ đoạn, trong đó có cách cắt của lời giải này. Do đó $\min_\pi (K^*, \overline{X})$ theo thứ tự từ điển bằng đúng nghiệm của (A.0), (A.1); `tests/test_mip.py` đối chiếu điều này với MIP bằng cách duyệt mọi hoán vị.

##### Tìm $K_{\min}$: $K$ mục tiêu và phần vượt pin

Bộ tìm kiếm giữ một $K$ mục tiêu và đánh giá cả hoán vị cần nhiều UAV hơn $K$ qua phần vượt pin, theo cách HGS xét lời giải không khả thi [8]. Cài ở `src/uavaoi/ga.py` (`objective="target"`, mặc định) và `src/uavaoi/split.py` (`min_excess`).

- **Fitness với $K$ mục tiêu.** Hoán vị có $K^* \le K$ được giải mã bằng phép chia như thường (cắt thành $K^*$ đoạn), fitness $(0, K^*, \overline{X})$. Hoán vị có $K^* > K$ có fitness $(V_K, K^*, 0)$, với $V_K$ là tổng phần vượt pin nhỏ nhất khi cắt thành đúng $K$ đoạn:
    $$V_K = \min \sum_{u=1}^{K} \max\big(0, \, E_u - E_{\text{battery}}^{\text{UAV}}\big),$$
    tính bằng quy hoạch động $F[k][j] = \min_{i < j} \big(F[k-1][i] + \max(0, E(i+1..j) - E_{\text{battery}}^{\text{UAV}})\big)$ trên năng lượng của mọi đoạn (kể cả đoạn vượt pin). $V_K = 0$ khi và chỉ khi $K \ge K^*$.
- **So sánh** theo thứ tự từ điển: vượt pin ít hơn thắng, rồi ít UAV hơn, rồi $\overline{X}$ nhỏ hơn. $V_K$ chỉ đường cho bộ tìm kiếm tới hoán vị cắt được thành $K$ đoạn đủ pin.
- **Vòng thế hệ.** Thân vòng như `eaSimple` (`algorithms.varAnd`, chọn lọc tournament), viết lại để đổi $K$ giữa chừng; tổng số thế hệ giữ nguyên.
- **Vòng ngoài.** $K$ khởi đầu bằng $K^*$ nhỏ nhất trong quần thể ban đầu. Khi quần thể có hoán vị với $K^* \le K$: lưu lời giải tốt nhất của mức $K$ đó, giảm $K$ đi 1 và đánh giá lại quần thể. Sau $G_{\text{stall}}$ thế hệ (mặc định 100) chưa có hoán vị nào đạt mức $K$ hiện tại thì trả $K$ về mức đạt được gần nhất, khôi phục quần thể đã lưu lúc đạt mức đó, và dùng các thế hệ còn lại để tối ưu $\overline{X}$. Kết quả là lời giải tốt nhất ở mức $K$ nhỏ nhất đạt được.
- Khi vòng ngoài dừng ở $K_{\min}$, mọi hoán vị đạt mức có $K^* = K_{\min}$, nên theo lập luận trên bộ tìm kiếm tìm trên đúng tập lời giải của (A.0), (A.1).
- Dùng chung cho cả ba phép chia và cho GA, ACO (3.1c), GA memetic (3.3).
- `tests/test_mip.py` đối chiếu với MIP phân cấp trên 5 bài 5–6 nút: GA đạt $K_{\min}$ và $\overline{X}$ tối ưu ở cả 5 bài, kể cả bài mà fitness $(K^*, \overline{X})$ không có $K$ mục tiêu dừng ở $K = 2$ thay vì $K_{\min} = 1$ (chỉ 2/120 hoán vị cho $K^* = 1$).
- Tham số `objective` của GA: `"target"` (cơ chế này), `"lex"` (fitness $(K^*, \overline{X})$, không có $K$ mục tiêu, dùng làm đối chứng), `"aoi"` (chỉ $\overline{X}$, như [1]).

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

**Mục tiêu phân cấp.** Giải lần lượt $K = 1, 2, \dots$; $K$ đầu tiên có nghiệm là $K_{\min}$ (A.0), và nghiệm tối ưu ở $K_{\min}$ là nghiệm của (A.1).

#### c. ACO

TODO: Cài MAX–MIN Ant System (MMAS) [7] ở `src/uavaoi/aco.py`, làm baseline thứ hai bên cạnh GA:

- **Dựng lời giải:** mỗi con kiến dựng một hoán vị của $\mathcal{S}_a$, xuất phát từ trạm. Ở nút $i$, nút kế tiếp $j$ được chọn với xác suất tỉ lệ $\tau_{ij}^{\alpha} \eta_{ij}^{\beta}$, với $\eta_{ij} = 1 / (T_{ij}^{\text{flg}} + T_j^{\text{hov}})$.
- **Giải mã:** hoán vị đi qua cùng các phép chia của GA (`SPLITS`), nên ACO và GA chỉ khác bộ tìm kiếm.
- **Cập nhật pheromone:** bay hơi với hệ số $\rho$; chỉ kiến tốt nhất theo fitness của 3.1a (của vòng lặp hoặc từ đầu) được gia cố, lượng gia cố $1/\overline{X}$ trên các cạnh của hoán vị; $\tau$ bị kẹp trong $[\tau_{\min}, \tau_{\max}]$ để tránh hội tụ sớm.
- **Ngân sách:** cùng số lần giải mã với GA ($60 \times 1000$), cùng topology và seed như Thí nghiệm 1.

### 3.2 Giải pháp khác: NSGA-II cho $(\overline{X}, K)$

Mục tiêu phân cấp ưu tiên tuyệt đối số UAV. Mặt Pareto $(\overline{X}, K)$ cho thấy phần đánh đổi mà mục tiêu phân cấp không xét: thêm một UAV thì $\overline{X}$ giảm được bao nhiêu.

TODO: Thiết kế và cài NSGA-II (DEAP) ở `src/uavaoi/nsga2.py`:

- **Cá thể:** hoán vị cùng một gen số nguyên $K$. Nếu $K < K^*$ của hoán vị thì sửa thành $K^*$; $K$ không vượt $n$.
- **Giải mã:** phép chia tối ưu $\overline{X}$ thành đúng $K$ đoạn, với $K$ do cá thể quyết định thay cho $K^*$. Cần thêm tham số $K$ cho `aoi_split`.
- **Mục tiêu:** cực tiểu cả $\overline{X}$ và $K$, `weights=(-1.0, -1.0)`.
- **Toán tử:** OX và đảo đoạn cho phần hoán vị, đột biến $\pm 1$ cho $K$. Chọn lọc `tools.selNSGA2`, thuật toán `algorithms.eaMuPlusLambda`.

### 3.3 GA nâng cấp: memetic

TODO: Cài GA memetic theo khung hybrid genetic search [8, 9] ở `src/uavaoi/memetic.py`:

- **Khung:** cá thể là hoán vị, lai OX, giải mã bằng phép chia tối ưu $\overline{X}$ [5], fitness và $K$ mục tiêu như 3.1a.
- **Thay thế từng cá thể (steady-state):** mỗi bước sinh một con, đưa vào quần thể; quần thể vượt kích thước thì loại cá thể kém nhất theo biased fitness. Cá thể tốt nhất không bị loại.- **Khởi tạo:** một phần quần thể sinh bằng sweep: sắp các nút theo góc quanh trạm, cắt ngẫu nhiên điểm bắt đầu; phần còn lại ngẫu nhiên.
- **Tìm kiếm cục bộ theo $\overline{X}$:** trên các lộ trình đã giải mã, dùng relocate, swap, 2-opt trong lộ trình và 2-opt* giữa hai lộ trình, chấp nhận bước đầu tiên làm giảm $\overline{X}$.
    - Mỗi bước chỉ đổi một hoặc hai lộ trình: tính lại $D_u$, $S_u$ của chúng trong $O(\text{độ dài lộ trình})$, giữ sẵn $\max D$ của các lộ trình còn lại để có $t_{\text{end}}$ mới.
    - Bước nào vi phạm pin (A.9) hoặc làm đổi số lộ trình thì bỏ.
    - Duyệt lộ trình về trạm muộn nhất trước, vì nó quyết định $t_{\text{end}}$.
    - Ghép các lộ trình sau tìm kiếm cục bộ thành hoán vị và ghi đè vào cá thể.
- **Quản lý đa dạng:** khoảng cách giữa hai cá thể là broken-pairs distance (tỉ lệ cạnh không chung); biased fitness kết hợp hạng theo $(K, \overline{X})$ với hạng đóng góp đa dạng (khoảng cách trung bình tới các cá thể gần nhất). Sau một số bước không cải thiện thì khởi tạo lại quần thể, giữ cá thể tốt nhất.

## 4. Các thí nghiệm

TODO (chung):

- Thêm topology lấy từ benchmark Solomon (tọa độ co giãn về vùng 1000 × 1000 m) bên cạnh topology ngẫu nhiên, để có dữ liệu benchmark đã công bố.
- Chép ảnh kết quả sang thư mục được commit (`results/` đang bị gitignore nên ảnh không đi theo repo).

**Sinh dữ liệu** (`src/uavaoi/instance.py`, hàm `make_instance`). Mỗi bộ dữ liệu là một bài toán một vòng gồm:

- **Topology:** $M$ thiết bị IoT có tọa độ $(x_i, y_i)$ lấy ngẫu nhiên đều, độc lập trong vùng $[0, 1000] \times [0, 1000]$ m. Trạm (nút $0$) đặt tại $(0, 0)$. Khoảng cách giữa các nút là khoảng cách Euclid theo phương ngang.
- **Kích thước gói:** mỗi thiết bị nhận một $L_{P,i}$ lấy ngẫu nhiên đều từ $\{16, 32, 64\}$ byte [1, mục 4].
- **Thời gian mã hóa mỗi byte:** $\tau$ của ESP32 theo phương pháp mã hóa [1, Table 3]; với NoEnc, $\tau = 0$.
- **Các tham số còn lại** lấy theo mục 2.7. Từ đó tính trước $T_i^{\text{hov}}$ theo (7)–(9) và năng lượng phục vụ $E_i^{\text{hov}} + E_i^{\text{com}}$ theo (6), (10) cho từng nút.
- **Tất cả nút đều còn sống** ($\mathcal{S}_a = \mathcal{S}$), vì đây là bài toán một vòng.
- **Tái lập:** bộ dữ liệu thứ $t$ ($t = 0, 1, \dots$) với $M$ thiết bị được sinh bằng `numpy.random.default_rng` với seed $1000M + t$. Vì seed không phụ thuộc phương pháp mã hóa, cùng $(M, t)$ cho cùng tọa độ và cùng kích thước gói ở cả 4 phương pháp; chỉ $\tau$ khác nhau. Các giá trị $M$ khác nhau cho các topology độc lập với nhau.

### 4.1 Thí nghiệm 1: so sánh phép chia

TODO:

- Bài toán một vòng, ESP32, 4 phương pháp mã hóa, $M \in \{40, 60, 80, 100, 120\}$, 15 topology mỗi $M$ (seed như trên), GA tham số như 3.1a.
- Cấu hình: phép chia tham lam, cân bằng năng lượng và tối ưu $\overline{X}$, cùng `objective="target"`; đối chứng `objective="lex"` (không có $K$ mục tiêu) với phép chia tối ưu $\overline{X}$; thêm cấu hình như [1] (chia tham lam, `objective="aoi"`), lấy lại từ 5.1 vì cùng topology, cùng seed cho đúng kết quả đó. Ghép cặp cùng topology và cùng seed GA.
- Đo $K$, $\overline{X}$, thời gian; kiểm định Wilcoxon theo cặp cho $\overline{X}$ trên các cặp cùng $K$.
- Lệnh chạy: `python experiments/exp1_split.py --topologies 15`. Kết quả ở `results/exp1_target/`.

### 4.2 Thí nghiệm 2: GA so với MIP phân cấp

**Mục đích.** Đo GA có đạt $K_{\min}$ không và $\overline{X}$ của GA cách tối ưu bao xa ở $K_{\min}$.

**Thiết lập.**

- Bài toán một vòng, ESP32, CP-ABE-BSW và NoEnc, $M \in \{5, 6, 7, 8\}$, 10 topology mỗi $M$ (seed $1000M + t$), pin 100 kJ và 40 kJ. Tổng $2 \times 2 \times 4 \times 10 = 160$ ô.
- MIP phân cấp (3.1b): giải $K = 1, 2, \dots$ đến $K$ đầu tiên có lời giải; các $K$ nhỏ hơn phải được chứng minh không khả thi. Giới hạn 600 s mỗi lần giải.
- GA (tham số như 3.1a, cùng seed cho mọi cấu hình trong một ô) với ba phép chia và `objective="target"`; đối chứng `lex`: fitness $(K^*, \overline{X})$, phép chia tối ưu $\overline{X}$.
- Mỗi ô gồm số topology GA đạt $\overline{X}$ tối ưu (trong dung sai 0,01% của MIP) trên 10, kèm gap $\overline{X}$ trung bình so với MIP.
- Lệnh chạy: `python experiments/exp2_mip.py`. Kết quả ở `results/exp2_target/` (runs.csv, summary.csv, kmin_gap_time.png).

**Kết quả.** MIP giải 203 lần: 160 lần tối ưu ở $K_{\min}$, 43 lần chứng minh không khả thi, không lần nào hết giờ, nên $K_{\min}$ của cả 160 ô là chắc chắn. Mọi cấu hình GA đạt $K_{\min}$ ở cả 160 ô.

| Pin (kJ) | Phương pháp | $M$ | $K_{\min}$ TB | MIP TB / max (s) | tham lam | cân bằng | tối ưu $\overline{X}$ | `lex` |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 100 | CP-ABE-BSW | 5 | 1,0 | 0,39 / 0,5 | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) |
| 100 | CP-ABE-BSW | 6 | 1,0 | 1,94 / 2,51 | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) |
| 100 | CP-ABE-BSW | 7 | 1,0 | 15,78 / 19,32 | 8/10 (0,27%) | 8/10 (0,27%) | 8/10 (0,27%) | 8/10 (0,27%) |
| 100 | CP-ABE-BSW | 8 | 1,0 | 152,41 / 219,2 | 7/10 (0,44%) | 7/10 (0,44%) | 7/10 (0,44%) | 7/10 (0,44%) |
| 100 | NoEnc | 5 | 1,0 | 0,26 / 0,42 | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) |
| 100 | NoEnc | 6 | 1,0 | 1,05 / 1,61 | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) |
| 100 | NoEnc | 7 | 1,0 | 7,03 / 10,45 | 9/10 (0,49%) | 9/10 (0,49%) | 9/10 (0,49%) | 9/10 (0,49%) |
| 100 | NoEnc | 8 | 1,0 | 28,7 / 57,5 | 9/10 (2,02%) | 9/10 (2,02%) | 9/10 (2,02%) | 9/10 (2,02%) |
| 40 | CP-ABE-BSW | 5 | 1,8 | 0,55 / 0,77 | 9/10 (0,18%) | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) |
| 40 | CP-ABE-BSW | 6 | 2,0 | 1,63 / 2,32 | 10/10 (0,0%) | 9/10 (0,03%) | 10/10 (0,0%) | 8/10 (0,56%) |
| 40 | CP-ABE-BSW | 7 | 2,2 | 6,8 / 8,54 | 3/10 (2,14%) | 2/10 (3,28%) | 4/10 (1,71%) | 6/10 (1,1%) |
| 40 | CP-ABE-BSW | 8 | 2,3 | 24,36 / 48,3 | 6/10 (2,48%) | 5/10 (2,76%) | 4/10 (3,12%) | 6/10 (2,91%) |
| 40 | NoEnc | 5 | 1,0 | 0,34 / 0,56 | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) |
| 40 | NoEnc | 6 | 1,0 | 0,92 / 1,72 | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) | 10/10 (0,0%) |
| 40 | NoEnc | 7 | 1,0 | 5,82 / 8,27 | 8/10 (2,04%) | 8/10 (2,04%) | 8/10 (2,04%) | 9/10 (1,21%) |
| 40 | NoEnc | 8 | 1,0 | 18,08 / 39,12 | 8/10 (3,17%) | 8/10 (3,17%) | 8/10 (3,17%) | 10/10 (0,0%) |

**Nhận xét.**

- **$K$: chưa phân biệt được các cấu hình.** Ở $M \le 8$ cả bốn cấu hình đều đạt $K_{\min}$, kể cả `lex`; tác dụng của $K$ mục tiêu phải đo ở $M$ lớn (4.1).
- **Khi $K_{\min} = 1$ các phép chia trùng nhau.** Pin 100 kJ và NoEnc pin 40 kJ cho $K_{\min} = 1$: mọi phép chia cho cùng một lộ trình, nên ba cấu hình `target` cho cùng kết quả; ở pin 100 kJ `lex` cũng cho cùng kết quả.
- **Gap còn lại là của bộ tìm kiếm.** Ở $M = 8$, NoEnc, $K_{\min} = 1$, một topology có gap 20,3% dù ngân sách GA ($60 \times 1000$ lần giải mã) lớn hơn số hoán vị ($8! = 40\,320$). Gap tăng theo $M$ (0 ở $M \le 6$, tới 2–3% trung bình ở $M = 7, 8$), là lý do cho tìm kiếm cục bộ của GA memetic (3.3).
- **Giữa các phép chia khi $K_{\min} \ge 2$** (CP-ABE-BSW, pin 40 kJ), chênh lệch nhỏ hơn độ dao động giữa các topology; chưa có phép chia nào hơn hẳn.
- **Thời gian MIP** tăng nhanh theo $M$: trung bình 0,3–0,6 s ở $M = 5$, tới 152 s (tối đa 219 s) ở $M = 8$, CP-ABE-BSW, pin 100 kJ.

### 4.3 Thí nghiệm 3: so sánh bộ tìm kiếm

TODO:

- GA (3.1a), ACO (3.1c) và GA memetic (3.3), cùng phép chia, trên lưới $M$ của Thí nghiệm 1 (ESP32, 4 phương pháp mã hóa, cùng topology và seed).
- Cùng ngân sách theo hai cách: cùng số lần giải mã, và cùng thời gian chạy; báo cáo $\overline{X}$, $K$, thời gian.
- Ablation GA memetic: lần lượt thêm thay thế từng cá thể và khởi tạo sweep → tìm kiếm cục bộ → quản lý đa dạng, đo $\overline{X}$ sau mỗi bước.
- So với MIP phân cấp trên các instance của Thí nghiệm 2, cùng các phép đo như 4.2.

### 4.4 Thí nghiệm 4: NSGA-II

TODO:

- Vẽ mặt Pareto $(\overline{X}, K)$ cho từng $(M, \text{phương pháp})$; đặt các lời giải của GA đơn mục tiêu (tham lam, cân bằng) lên cùng hình.
- Tính hypervolume; trả lời câu hỏi thêm một UAV thì $\overline{X}$ giảm được bao nhiêu.

### 4.5 Thí nghiệm 5: thiết bị RE-Mote

TODO: Lặp lại Thí nghiệm 1 với RE-Mote (tương ứng [1, Fig. 3]).

### 4.6 Thí nghiệm 6: mô phỏng nhiều vòng

TODO:

- $M = 100$, 100 vòng, ESP32 và RE-Mote (tương ứng [1, Fig. 4–6]). Đo $\overline{X}$, $K$ theo vòng và số nút cạn năng lượng.
- Cài `src/uavaoi/simulation.py`; chọn giá trị $P_{\text{proc}}$ kèm nguồn trích dẫn (không có trong [1], xem 2.3.2).
- Lưu kết quả sau mỗi vòng để chạy tiếp được khi bị ngắt. Khối lượng tính toán lớn: có thể giảm số thế hệ của GA, hoặc chỉ báo cáo các vòng 40, 60, 80, 100 như [1].

### 4.7 Thí nghiệm 7: độ nhạy

TODO:

- Tham số GA: kích thước quần thể, số thế hệ, $p_c$, $p_m$, toán tử (OX vs PMX, đảo đoạn vs `mutShuffleIndexes`); vẽ đường hội tụ.
- Tham số mô hình: $E_{\text{battery}}^{\text{UAV}}$, kích thước gói.

## 5. Legacy: kết quả với fitness chỉ có $\overline{X}$

Các kết quả dưới đây chạy với fitness chỉ có $\overline{X}$ (mục tiêu của [1]), trước khi đổi sang mục tiêu phân cấp. Chúng là số liệu cho cách làm của [1] và cho các phản ví dụ ở 2.6.1; tái lập bằng mã ở commit `7621a2a`.

### 5.1 Phép chia tham lam vs phép chia cân bằng

**Mục đích.** Đo ảnh hưởng của phép chia cân bằng (mục 3) lên $\overline{X}$ và $K$ so với phép chia tham lam của [1], khi dùng cùng một bộ tìm kiếm GA.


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

### 5.2 GA vs MIP ở cùng $K$

**Mục đích.** Đo khoảng cách giữa $\overline{X}$ của GA (ba phép chia) và $\overline{X}$ tối ưu ở cùng $K$, cùng thời gian giải của MIP (mục 3.1b) theo $M$.


**Thiết lập.**

- Bài toán một vòng, ESP32, CP-ABE-BSW và NoEnc, $M \in \{5, 6, 7, 8\}$, 10 topology cho mỗi $M$, sinh như mục 4 (seed $1000M + t$).
- Hai mức pin UAV: 100 kJ (mục 2.7) và 40 kJ. Với 100 kJ, 236/240 lời giải GA ở $M \le 8$ dùng $K = 1$, khi đó các phép chia cho cùng một lời giải; với 40 kJ, 188/240 lời giải dùng $K$ từ 2 đến 4, nên so được các phép chia.
- Mỗi ô chạy GA với phép chia tham lam, cân bằng năng lượng và tối ưu $\overline{X}$ (tham số và seed GA như 5.1), rồi giải MIP với $K$ bằng $K$ của từng lời giải GA (giới hạn 600 s, `mip_rel_gap` $= 10^{-4}$). Tổng cộng $2 \times 4 \times 2 \times 10 = 160$ ô.
- Gap $= (\overline{X}_{\text{GA}} - \overline{X}_{\text{MIP}}) / \overline{X}_{\text{MIP}}$; "đạt" là số topology có gap $< 0{,}01\%$ (dung sai của MIP).
- Lệnh chạy: `python experiments/exp2_mip.py`. Kết quả ở `results/exp2_mip/` (runs.csv, summary.csv, gap_time.png).

**Kết quả.** MIP chứng minh được tối ưu ở cả 177 lần giải. Gap ghi dạng trung bình (lớn nhất) trên 10 topology.

| Pin | Phương pháp | $M$ | $K$ TB | MIP TB / max (s) | Gap tham lam | Đạt | Gap cân bằng | Đạt | Gap tối ưu $\overline{X}$ | Đạt |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 100 kJ | CP-ABE-BSW | 5 | 1,00 | 0,24 / 0,31 | 0,00 (0,00) | 10/10 | 0,00 (0,00) | 10/10 | 0,00 (0,00) | 10/10 |
| 100 kJ | CP-ABE-BSW | 6 | 1,00 | 0,96 / 1,29 | 0,00 (0,00) | 10/10 | 0,00 (0,00) | 10/10 | 0,00 (0,00) | 10/10 |
| 100 kJ | CP-ABE-BSW | 7 | 1,00 | 9,37 / 10,23 | 0,27 (2,35) | 8/10 | 0,27 (2,35) | 8/10 | 0,27 (2,35) | 8/10 |
| 100 kJ | CP-ABE-BSW | 8 | 1,13 | 59,61 / 85,59 | 0,12 (0,81) | 8/10 | 2,18 (13,84) | 6/10 | 3,03 (15,21) | 6/10 |
| 100 kJ | NoEnc | 5 | 1,00 | 0,18 / 0,41 | 0,00 (0,00) | 10/10 | 0,00 (0,00) | 10/10 | 0,00 (0,00) | 10/10 |
| 100 kJ | NoEnc | 6 | 1,00 | 0,62 / 1,00 | 0,00 (0,00) | 10/10 | 0,00 (0,00) | 10/10 | 0,00 (0,00) | 10/10 |
| 100 kJ | NoEnc | 7 | 1,00 | 3,51 / 5,13 | 0,49 (4,87) | 9/10 | 0,49 (4,87) | 9/10 | 0,49 (4,87) | 9/10 |
| 100 kJ | NoEnc | 8 | 1,00 | 22,00 / 63,74 | 2,02 (20,25) | 9/10 | 2,02 (20,25) | 9/10 | 2,02 (20,25) | 9/10 |
| 40 kJ | CP-ABE-BSW | 5 | 2,27 | 0,24 / 0,42 | 11,74 (53,00) | 5/10 | 1,98 (12,68) | 7/10 | 1,62 (12,68) | 8/10 |
| 40 kJ | CP-ABE-BSW | 6 | 2,50 | 0,79 / 1,26 | 4,48 (23,56) | 5/10 | 3,79 (23,49) | 6/10 | 2,81 (23,49) | 8/10 |
| 40 kJ | CP-ABE-BSW | 7 | 3,13 | 2,85 / 5,87 | 5,78 (15,99) | 3/10 | 3,78 (17,91) | 3/10 | 2,45 (7,58) | 5/10 |
| 40 kJ | CP-ABE-BSW | 8 | 3,73 | 7,59 / 18,17 | 6,28 (13,70) | 2/10 | 4,13 (12,10) | 2/10 | 3,14 (11,46) | 3/10 |
| 40 kJ | NoEnc | 5 | 1,17 | 0,24 / 0,41 | 0,03 (0,31) | 9/10 | 1,77 (17,36) | 8/10 | 2,38 (23,83) | 9/10 |
| 40 kJ | NoEnc | 6 | 1,47 | 0,75 / 1,37 | 7,38 (48,41) | 7/10 | 4,19 (26,90) | 6/10 | 4,50 (22,16) | 6/10 |
| 40 kJ | NoEnc | 7 | 1,67 | 3,20 / 8,08 | 8,75 (27,74) | 5/10 | 11,34 (24,19) | 2/10 | 6,69 (23,45) | 4/10 |
| 40 kJ | NoEnc | 8 | 1,97 | 6,02 / 11,34 | 10,36 (21,78) | 0/10 | 6,31 (11,36) | 0/10 | 3,46 (8,04) | 1/10 |

![Gap và thời gian MIP theo M](../results/exp2_mip/gap_time.png)

**Nhận xét.**

- **$K = 1$ (pin 100 kJ).** GA đạt tối ưu ở 74/80 lượt với phép chia tham lam, 72/80 với phép chia cân bằng và 72/80 với phép chia tối ưu $\overline{X}$; gap trung bình không quá 3,1%. Với một UAV, bài toán chỉ còn là chọn thứ tự, và GA tìm thứ tự gần tối ưu.
- **$K \ge 2$ (pin 40 kJ).** Phép chia tối ưu $\overline{X}$ có gap trung bình nhỏ nhất ở 6/8 ô (cả 4 ô CP-ABE-BSW), gap trung bình 1,6–6,7% so với tới 11,7% của phép chia tham lam, và đạt tối ưu ở 44/80 topology (tham lam 36/80, cân bằng 34/80). Hai ô còn lại là NoEnc với $M = 5$ (tham lam tốt nhất) và $M = 6$ (cân bằng tốt nhất).
- **Gap của phép chia tham lam và cân bằng đến từ tiêu chí cắt.** Ở $M = 5$ (120 hoán vị), lời giải của GA với hai phép chia này trùng với lời giải tốt nhất trên mọi hoán vị ở 38/40 lượt, trong khi gap vẫn lên tới 53%: các đoạn được cắt theo năng lượng chứ không theo $\overline{X}$.
- **Gap còn lại của phép chia tối ưu $\overline{X}$ đến từ quy tắc $K = K^*$.** Ở $M = 5$, pin 40 kJ, cả 3 topology còn gap (3,5%, 12,7%, 23,8%) có cùng dạng: lời giải MIP dùng đúng $K$ lộ trình như lời giải GA, nhưng nối các lộ trình đó thành một hoán vị thì hoán vị này có $K^* < K$. Phép chia giữ $K = K^*$ của hoán vị nên không biểu diễn được các lời giải dùng nhiều UAV hơn $K^*$ của chính hoán vị của chúng, kể cả khi tổng số UAV không đổi. Hiện tượng này chỉ xảy ra khi lời giải dừng ở $K > K_{\min}$; ở $K = K_{\min}$ mọi lời giải đều biểu diễn được (3.1a).

    Ví dụ (NoEnc, $M = 5$, topology $t = 8$, pin 40 kJ):

    | Lượt chạy                  | Lời giải                                     | $\overline{X}$ (s) |
    | -------------------------- | -------------------------------------------- | ------------------ |
    | GA + chia tham lam         | 1 UAV                                        | 65,9               |
    | GA + chia tối ưu $\overline{X}$ | 2 UAV, hoán vị có $K^* = 2$             | 64,6               |
    | MIP, tối đa 1 UAV          | 1 UAV                                        | 65,9 (tối ưu)      |
    | MIP, tối đa 2 UAV          | $0 \to 2 \to 4 \to 1 \to 0$ (20,8 kJ) và $0 \to 5 \to 3 \to 0$ (15,7 kJ) | 52,1 (tối ưu) |

    Muốn biểu diễn lời giải MIP với tối đa 2 UAV, hoán vị phải là $(2, 4, 1, 5, 3)$, cắt sau nút 1. Nhưng cả hoán vị này chỉ tốn 31,1 kJ, một UAV bay hết được, nên $K^* = 1$ và phép chia chỉ xét cách cắt thành 1 đoạn ($\overline{X} = 75{,}3$ s); cách cắt thành 2 đoạn ($\overline{X} = 52{,}1$ s) không được đánh giá. GA bỏ hoán vị này và dừng ở một hoán vị khác có $K^* = 2$ ($\overline{X} = 64{,}6$ s). Kết quả: lời giải cuối dùng 2 UAV dù 1 UAV là đủ, và vẫn kém lời giải 2 UAV tốt nhất 23,8%.
- **Thời gian giải MIP** tăng 3–10 lần cho mỗi nút thêm vào ở pin 100 kJ ($K = 1$, lộ trình dài) và 2–4 lần ở pin 40 kJ. Ở $M = 10$–$15$ với pin 100 kJ và giới hạn 60 s, MIP không chứng minh được tối ưu (cận dưới thấp hơn nghiệm 30–75%), nên lưới dừng ở $M = 8$.

## Tài liệu tham khảo

[1] N. Tekin, "Age of Information minimization for secure data collection in multi UAV-assisted IoT applications," _Internet of Things_, vol. 33, p. 101672, 2025. doi: [10.1016/j.iot.2025.101672](https://doi.org/10.1016/j.iot.2025.101672). Bản PDF: [docs/paper](../docs/paper/Age%20of%20Information%20minimization%20for%20secure%20data%20collection%20in%20multi%20UAV-assisted%20IoT%20applications.pdf)

[2] P. Toth and D. Vigo (eds.), _The Vehicle Routing Problem_, SIAM Monographs on Discrete Mathematics and Applications, 2002. doi: [10.1137/1.9780898718515](https://doi.org/10.1137/1.9780898718515).

[3] Q. Huangfu and J. A. J. Hall, "Parallelizing the dual revised simplex method," _Mathematical Programming Computation_, vol. 10, no. 1, pp. 119–142, 2018. doi: [10.1007/s12532-017-0130-5](https://doi.org/10.1007/s12532-017-0130-5).

[4] C. E. Miller, A. W. Tucker, and R. A. Zemlin, "Integer programming formulation of traveling salesman problems," _Journal of the ACM_, vol. 7, no. 4, pp. 326–329, 1960. doi: [10.1145/321043.321046](https://doi.org/10.1145/321043.321046).

[5] C. Prins, "A simple and effective evolutionary algorithm for the vehicle routing problem," _Computers & Operations Research_, vol. 31, no. 12, pp. 1985–2002, 2004. doi: [10.1016/S0305-0548(03)00158-8](https://doi.org/10.1016/S0305-0548(03)00158-8).

[6] S. U. Ngueveu, C. Prins, and R. Wolfler Calvo, "An effective memetic algorithm for the cumulative capacitated vehicle routing problem," _Computers & Operations Research_, vol. 37, no. 11, pp. 1877–1885, 2010. doi: [10.1016/j.cor.2009.06.014](https://doi.org/10.1016/j.cor.2009.06.014).

[7] T. Stützle and H. H. Hoos, "MAX–MIN Ant System," _Future Generation Computer Systems_, vol. 16, no. 8, pp. 889–914, 2000. doi: [10.1016/S0167-739X(00)00043-1](https://doi.org/10.1016/S0167-739X(00)00043-1).

[8] T. Vidal, T. G. Crainic, M. Gendreau, N. Lahrichi, and W. Rei, "A hybrid genetic algorithm for multidepot and periodic vehicle routing problems," _Operations Research_, vol. 60, no. 3, pp. 611–624, 2012. doi: [10.1287/opre.1120.1048](https://doi.org/10.1287/opre.1120.1048).

[9] T. Vidal, "Hybrid genetic search for the CVRP: Open-source implementation and SWAP* neighborhood," _Computers & Operations Research_, vol. 140, p. 105643, 2022. doi: [10.1016/j.cor.2021.105643](https://doi.org/10.1016/j.cor.2021.105643).
