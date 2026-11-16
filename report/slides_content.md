# Nội dung slide: Tối ưu AoI cho thu thập dữ liệu IoT bằng nhiều UAV

Thuyết trình tối đa 20 phút, gồm **13 slide nội dung** (không tính bìa và slide cảm ơn).

| Phần | Slide | Thời lượng |
| --- | --- | --- |
| Mô hình bài toán | 1–8 | ~9:45 |
| Giải pháp và kết quả ban đầu | 9–10 | ~2:45 |
| Hướng tiếp theo | 11–13 | ~3:45 |

Mỗi slide ghi bốn mục: **Trên slide** (chữ hiện lên màn hình), **Hình**, **Nói** (ý chính khi trình bày) và thời lượng.

---

## 1. Bài toán (1:00)

**Trên slide**
- Các máy bay không người lái (UAV) xuất phát từ trạm, lần lượt lơ lửng trên từng thiết bị IoT để nhận dữ liệu, rồi quay về trạm.
- Dữ liệu được mã hóa trước khi gửi bằng **ABE** (mã hóa dựa trên thuộc tính) để chống nghe lén. Trong lúc thiết bị mã hóa, UAV phải lơ lửng chờ.
- **Tuổi thông tin (AoI)** của một thiết bị: thời gian từ lúc dữ liệu được lấy ở thiết bị đến lúc UAV cuối cùng về trạm. AoI càng nhỏ thì dữ liệu càng tươi.
- **Mục tiêu:** tìm lộ trình cho các UAV để **AoI trung bình $\overline{X}$ nhỏ nhất**, dùng **ít UAV nhất có thể** và thỏa giới hạn pin.

**Hình:** trạm ở góc, các chấm IoT, 2–3 lộ trình khép kín có màu khác nhau.

**Nói:** Ứng dụng nhạy thời gian cần dữ liệu tươi. Mã hóa làm UAV lơ lửng lâu hơn, nên tốn pin hơn và về trạm muộn hơn.

*Chân slide:* Mô hình hệ thống và tham số tham khảo [1].

---

## 2. Cấu trúc hai tầng (0:45)

**Trên slide**

| Tầng                    | Nội dung                                                                                                 |
| ----------------------- | -------------------------------------------------------------------------------------------------------- |
| **Tối ưu một vòng**     | Cho tập nút còn sống và kích thước gói của vòng, tìm lộ trình (từ đó có $K$) để $\overline{X}$ nhỏ nhất  |
| **Mô phỏng nhiều vòng** | Lặp qua các vòng: mỗi vòng giải bài toán một vòng, trừ năng lượng của thiết bị IoT, loại các nút cạn pin |

```
for r = 1..N:                                   (N: số vòng mô phỏng)
    mỗi nút sinh gói tin mới
    S_a ← các nút còn đủ pin cho vòng này      (nút "còn sống")
    giải bài toán một vòng trên S_a → lộ trình, K_r, X̄_r
    trừ năng lượng đã dùng của các nút trong S_a
```

**Nói:**
- **Vòng:** một lần tất cả UAV cất cánh rồi về trạm. Giữa hai vòng, UAV được sạc đầy.
- Bài toán tối ưu nằm ở tầng một vòng. Tầng nhiều vòng dùng để đánh giá ảnh hưởng của mã hóa lên tuổi thọ pin của thiết bị IoT.

---

## 3. Mô hình mạng và kênh truyền (1:15)

**Trên slide**
- $M$ thiết bị IoT đặt ngẫu nhiên trong vùng 1000 × 1000 m. Trạm (trung tâm dữ liệu, đồng thời là trạm sạc) là nút $0$, đặt tại $(0,0)$.
- Số UAV $K$ **không cho trước**: số UAV khả dụng không giới hạn, và $K$ là đầu ra của bài toán.
- Các UAV cùng cất cánh tại $t = 0$, bay ở độ cao $h = 50$ m với vận tốc $v = 20$ m/s. $d_{ij}$ là khoảng cách ngang giữa hai nút $i$ và $j$.
- Ở mỗi vòng, thiết bị $i$ sinh một gói tin có kích thước $L_{P,i}$ chọn ngẫu nhiên trong $\{16, 32, 64\}$ byte.
- UAV lơ lửng ngay trên nút nên giữa hai bên có liên kết nhìn thẳng (LOS). Tốc độ truyền dữ liệu tính theo công thức Shannon, phụ thuộc vào băng thông, công suất phát của thiết bị, độ lợi kênh, độ cao bay và nhiễu:
  $$R = B\log_2\!\Big(1 + \frac{\beta_0 P_{tx}}{h^2\sigma^2}\Big) \approx 18{,}6 \text{ Mbps}$$
  - băng thông $B = 1$ MHz;
  - công suất phát của thiết bị $P_{tx} = 0{,}1$ W;
  - độ lợi kênh tại 1 m $\beta_0 = -60$ dB;
  - công suất nhiễu $\sigma^2 = -130$ dBm.
- Thời gian truyền một gói bằng kích thước gói (đổi ra bit) chia cho tốc độ truyền: $T_i^{com} = 8L_{P,i}/R$

**Hình:** UAV lơ lửng trên nút ở độ cao $h$, đường LOS thẳng đứng.

**Nói:** $R$ là hằng số vì độ cao không đổi và UAV luôn ở ngay trên nút.

---

## 4. Mô hình mã hóa ABE (1:15)

**Trên slide**
- Thiết bị chỉ bắt đầu mã hóa khi UAV đã tới nơi. Trong mô hình, các lược đồ chỉ khác nhau ở τ, thời gian mã hóa một byte. Ba lược đồ ABE được xét:
  - **CP-ABE-BSW:** chính sách gắn vào bản mã;
  - **KP-ABE-GPSW:** chính sách gắn vào khóa;
  - **KP-ABE-YCT:** biến thể nhẹ của KP-ABE, dành cho thiết bị nhúng.
- Cấu hình **NoEnc** (không mã hóa, $\tau = 0$) dùng làm mốc so sánh.
- Thời gian mã hóa bằng kích thước gói nhân với thời gian mã hóa một byte $\tau$: $T_i^{enc} = L_{P,i}\,\tau$. Giá trị $\tau$ phụ thuộc vào lược đồ mã hóa và vi điều khiển:

| $\tau$ (s/byte) | CP-ABE-BSW | KP-ABE-GPSW | KP-ABE-YCT |
| --- | --- | --- | --- |
| ESP32 (240 MHz) | 0,625 | 0,275 | 0,25 |
| RE-Mote (32 MHz) | 1 | 0,535 | 0,45 |

- UAV phải lơ lửng suốt lúc thiết bị mã hóa rồi truyền gói, nên thời gian lơ lửng bằng tổng thời gian mã hóa và thời gian truyền: $T_i^{hov} = T_i^{enc} + T_i^{com}$

**Nói:**
- Gói 64 byte mã hóa bằng CP-ABE trên ESP32 mất 40 s, trong khi truyền gói đó chỉ mất khoảng 28 µs.
- Vì vậy thời gian lơ lửng gần như hoàn toàn là thời gian mã hóa, và việc chọn lược đồ mã hóa ảnh hưởng trực tiếp lên AoI.

---

## 5. Mô hình năng lượng UAV (1:30)

**Trên slide**
- Năng lượng UAV đã tiêu thụ khi lấy xong dữ liệu ở nút $i$ bằng phần đã tiêu thụ tới nút trước đó ($i-1$, nút đứng ngay trước $i$ **trên cùng lộ trình**), cộng năng lượng bay từ nút trước sang, năng lượng lơ lửng và năng lượng truyền thông tại nút $i$:
  $$E_i^{trc} = E_{i-1}^{trc} + E_{i-1,i}^{flg} + E_i^{hov} + E_i^{com}$$
- **Năng lượng bay** bằng thời gian bay $d/v$ nhân với công suất bay. Theo mô hình khí động học cánh quạt quay, công suất bay gồm ba thành phần: công suất cản profin cánh, công suất cảm ứng và công suất cản thân:
  $$E^{flg}_{i-1,i} = \frac{d_{i-1,i}}{v}\Big(P_0\big(1+\tfrac{3v^2}{U_{tip}^2}\big) + \tfrac{P_{ind}v_0}{v} + \tfrac12 d_0\rho s A v^3\Big)$$
  - $P_0$: công suất cản profin cánh;
  - $P_{ind}$: công suất cảm ứng khi lơ lửng;
  - các hằng số rotor ($U_{tip}, v_0, d_0, \rho, s, A, \dots$) lấy theo bảng tham số.
- **Năng lượng lơ lửng** bằng công suất lơ lửng (công suất cản profin cộng công suất cảm ứng) nhân với thời gian lơ lửng: $E_i^{hov} = (P_0 + P_{ind})\,T_i^{hov}$
- **Năng lượng truyền thông** bằng công suất mạch thu của UAV ($P_c = 5$ W) nhân với thời gian truyền: $E_i^{com} = P_c\,T_i^{com}$
- **Pin:** năng lượng của cả lộ trình, tức phần cộng dồn tới nút cuối cộng với năng lượng bay về trạm, không được vượt dung lượng pin $E_{bat}^{UAV} = 100$ kJ.

**Hình:** thanh năng lượng của một UAV chia thành ba phần: bay, lơ lửng, truyền.

**Nói:**
- Thay tham số vào: công suất bay khoảng **178 W**, công suất lơ lửng khoảng **168 W**, gần bằng nhau.
- Hệ quả: năng lượng một UAV tiêu thụ gần tỉ lệ với **thời gian** lộ trình của nó.
- *Phụ lục (nếu bị hỏi):* bảng đầy đủ các hằng số rotor.

---

## 6. Mô hình năng lượng thiết bị IoT (1:15)

**Trên slide**
- Năng lượng thiết bị đã tiêu thụ sau $N$ vòng đã qua bằng tổng qua các vòng của ba phần: năng lượng thu thập dữ liệu, năng lượng truyền và năng lượng mã hóa:
  $$E_i^{tot} = \sum_{r=1}^{N}\big(E^{acq} + E_{i,r}^{tx} + E_{i,r}^{enc}\big)$$
  - Thu thập dữ liệu: cố định $E^{acq} = 600$ µJ mỗi vòng.
  - Truyền: công suất phát nhân với thời gian truyền, $E_i^{tx} = P_{tx}\,T_i^{com}$.
  - Mã hóa: công suất vi xử lý khi mã hóa nhân với thời gian mã hóa, $E_i^{enc} = P_{proc}\,T_i^{enc}$.
- Một nút còn sống ở vòng đang xét nếu năng lượng còn lại trong pin vẫn đủ cho lần mã hóa và truyền gói của vòng đó: $E_{bat}^{IoT} - E_i^{tot} > E_i^{enc} + E_i^{tx}$, với $E_{bat}^{IoT} = 10$ kJ. Nút không thỏa điều kiện thì bị loại khỏi lịch bay.
- Năng lượng của thiết bị **không phụ thuộc lộ trình**, vì mỗi nút được thăm đúng một lần mỗi vòng và tốc độ $R$ là hằng số.
  - Do đó điều kiện pin của thiết bị IoT chỉ dùng để lọc tập nút còn sống $\mathcal{S}_a$ ở đầu vòng, không phải ràng buộc của bài toán tối ưu.

**Nói:**
- Mã hóa càng nặng thì thiết bị cạn pin càng sớm. Đây là cái giá của bảo mật.
- Giá trị $P_{proc}$ của ESP32 và RE-Mote sẽ được lấy theo datasheet khi chạy mô phỏng nhiều vòng.

---

## 7. Tuổi thông tin (AoI) (1:15)

**Trên slide**
- AoI của nút $i$ tại thời điểm $t$ là thời gian đã trôi qua kể từ khi UAV lấy xong dữ liệu ở nút đó (thời điểm $T_i$), và bằng 0 nếu dữ liệu chưa được lấy: $X_i(t) = (t - T_i)^+$
- Thời điểm lấy xong dữ liệu ở nút $i$ bằng thời điểm lấy xong ở nút trước đó, cộng thời gian bay sang nút $i$ và thời gian lơ lửng tại nút $i$ (UAV xuất phát lúc $T_0 = 0$):
  $$T_i = T_{i-1} + \frac{d_{i-1,i}}{v} + T_i^{hov}$$
- AoI trung bình là trung bình AoI của mọi nút, tính tại $t_{end}$, thời điểm UAV cuối cùng về trạm:
  $$\overline{X} = \frac{1}{M}\sum_{i=1}^{M}\big(t_{end} - T_i\big)$$
  Trong mô phỏng nhiều vòng, $M$ được thay bằng số nút còn sống $|\mathcal{S}_a|$ và tổng lấy trên $\mathcal{S}_a$.

**Hình:** trục thời gian của 2 UAV với các đoạn bay xen đoạn lơ lửng; đánh dấu các $T_i$ và $t_{end}$; AoI của một nút là đoạn từ $T_i$ đến $t_{end}$.

**Nói:**
- $t_{end}$ là chung cho mọi nút, nên chỉ cần **một lộ trình dài** là $\overline{X}$ của cả mạng tăng.
- Vì vậy bài toán vừa là định tuyến, vừa là cân bằng tải giữa các UAV.

---

## 8. Bài toán tối ưu một vòng (1:30)

**Trên slide**
- Phát biểu dưới dạng quy hoạch nguyên hỗn hợp (MIP) cho bài toán định tuyến nhiều phương tiện (VRP) trên tập nút còn sống $\mathcal{S}_a$, nút $0$ là trạm, với **$K$ cố định**.
- Biến quyết định:
  - $x_{ij}^u \in \{0,1\}$: bằng 1 nếu UAV $u$ bay thẳng từ $i$ đến $j$;
  - $t_i^u$: thời điểm UAV $u$ lấy dữ liệu ở nút $i$ (bằng 0 nếu không ghé), và $t_i = \sum_u t_i^u$ (tương ứng $T_i$);
  - $t_{end}^u$, $t_{end}$: thời điểm UAV $u$ về trạm và thời điểm UAV cuối cùng về trạm.
- Mục tiêu là cực tiểu AoI trung bình: $\min \ \overline{X} = \frac{1}{|\mathcal{S}_a|}\sum_{i \in \mathcal{S}_a}(t_{end} - t_i)$
- Ràng buộc:
  - mỗi nút được đúng một UAV ghé thăm; mỗi UAV rời trạm tối đa một lần; vào nút nào thì phải rời nút đó;
  - thời gian cộng dồn: nếu UAV $u$ bay từ $i$ sang $j$ thì thời điểm lấy dữ liệu ở $j$ bằng thời điểm ở $i$ cộng thời gian bay và thời gian lơ lửng tại $j$, tức $t_j^u = t_i^u + d_{ij}/v + T_j^{hov}$ (tuyến tính hóa bằng Big-M);
  - về trạm: nếu nút cuối của UAV $u$ là $i$ ($x_{i0}^u = 1$) thì UAV về trạm sau khi bay từ $i$ về, $t_{end}^u \ge t_i^u + d_{i0}/v$ (cũng dùng Big-M); còn $t_{end}$ là lúc UAV về muộn nhất, $t_{end} \ge t_{end}^u$;
  - pin: tổng năng lượng bay trên các cung, cộng năng lượng lơ lửng và truyền thông tại các nút UAV $u$ ghé thăm, không vượt $E_{bat}^{UAV}$.

**Nói:**
- $K$ cố định trong mô hình, nên muốn tìm $K$ thì phải giải lần lượt với từng $K$. Giải pháp ở phần sau chọn $K$ tự động.
- Thời gian tăng ngặt dọc lộ trình, nên mô hình không thể có chu trình con (vòng khép kín không qua trạm); không cần thêm ràng buộc khử chu trình con.
- MIP cho VRP chỉ giải chính xác được ở kích thước nhỏ, nên với $M$ từ 40 đến 120 nhóm dùng giải thuật di truyền (GA). MIP sẽ được dùng để đo chất lượng GA ở $M$ nhỏ.

---

## 9. Giải pháp: GA + phép chia (1:30)

**Trên slide**
- Cá thể là **một hoán vị** các nút. **Phép chia** cắt hoán vị thành các **đoạn liên tiếp**; mỗi đoạn là lộ trình của một UAV, nên số đoạn chính là $K$.
- Đánh giá cá thể: hoán vị → phép chia → lộ trình → $T_i$, $t_{end}$ → fitness $\overline{X}$.
- GA cài bằng thư viện DEAP (Python):
  - quần thể 60, chạy 1000 thế hệ;
  - lai ghép thứ tự OX (Order Crossover), $p_c = 0{,}8$;
  - đột biến đảo đoạn, $p_m = 0{,}2$;
  - chọn lọc tournament kích thước 3.
- **Phép chia tham lam:** UAV hiện tại nhận thêm nút kế tiếp chừng nào pin còn đủ; hết pin thì mở UAV mới. Cách này cho $K^*$, số đoạn ít nhất mà hoán vị đó chia được.
- **Phép chia cân bằng:** giữ nguyên $K^*$, nhưng dời các chỗ cắt sao cho năng lượng giữa các UAV đều nhau (cực đại năng lượng nhỏ nhất của một UAV, giải bằng quy hoạch động trong $O(K^* n^2)$ với $n$ là số nút).

**Hình:** một hoán vị 10 nút. Hàng trên là các chỗ cắt của phép chia tham lam, hàng dưới là các chỗ cắt của phép chia cân bằng.

**Nói:**
- OX giữ nguyên một đoạn liên tiếp của cha, tức là giữ được một lộ trình tốt. Đảo đoạn giúp gỡ các chỗ đường bay cắt nhau.
- Phép chia tham lam nhồi đầy các UAV đầu, nên các lộ trình lệch nhau và $t_{end}$ bị kéo dài.
- Năng lượng gần tỉ lệ với thời gian, nên chia đều năng lượng cũng gần như chia đều thời gian bay giữa các UAV.

---

## 10. Kết quả ban đầu: so sánh hai phép chia (1:15)

**Trên slide**
- **Thiết lập:**
  - ESP32, 4 cấu hình mã hóa, $M \in \{40, 60, 80, 100, 120\}$, 20 topologies, 15 instances mỗi topology, tổng cộng 300 cặp;
  - mỗi cặp dùng cùng dữ liệu và cùng seed, chỉ khác phép chia.
- **Kết quả:** phép chia cân bằng cho $\overline{X}$ nhỏ hơn ở 288/300 cặp, giảm 4–14,5%. Kiểm định Wilcoxon theo cặp cho $p < 0{,}05$ ở cả 20 cấu hình.

**Hình:** `report/figures/aoi_vs_M.png` (tạo bằng `python report/fig_aoi.py`; thanh lỗi là ±1 độ lệch chuẩn trên 15 topology).

**Nói:**
- Hai GA có thể hội tụ về những hoán vị có $K$ khác nhau. Xét riêng 145 cặp có cùng $K$, phép chia cân bằng vẫn thắng 140 cặp.
- Kết quả này cho thấy $K$ và $\overline{X}$ có đánh đổi với nhau. Đó là lý do cho hướng đa mục tiêu ở phần sau.

---

## 11. Hướng tiếp theo (1): baseline MIP (1:15)

**Trên slide**
- **Mục đích:** biết GA còn cách lời giải tối ưu bao xa.
- Giải mô hình VRP ở slide 8 bằng solver MIP mã nguồn mở (PuLP + HiGHS/CBC hoặc OR-Tools).
  - $K$ cố định trong mô hình, nên giải lần lượt với $K^*$ của GA và các giá trị lân cận.
  - Có giới hạn thời gian cho mỗi lần giải; ghi lại nghiệm tối ưu, hoặc nghiệm tốt nhất kèm cận dưới (gap).
- **Thí nghiệm:**
  - $M \in \{6, 8, 10, 12, 15\}$, khoảng 10 topology cho mỗi $M$;
  - ESP32, CP-ABE-BSW và NoEnc.
- **Đo:**
  - khoảng cách $\overline{X}$ giữa GA (hai phép chia) và MIP ở cùng $K$;
  - thời gian giải của MIP tăng theo $M$.

**Nói:** MIP cho VRP tăng thời gian rất nhanh theo $M$. Thí nghiệm này vừa kiểm chứng chất lượng GA, vừa cho thấy vì sao cần GA khi $M$ lớn.

---

## 12. Hướng tiếp theo (2): NSGA-II cho $(\overline{X}, K)$ (1:15)

**Trên slide**
- **Vấn đề:** hiện $K$ chỉ được chọn gián tiếp (số UAV ít nhất cho mỗi hoán vị). Dùng thêm một UAV có thể giảm $\overline{X}$, nhưng mô hình hiện tại không xét được đánh đổi này.
- **Tối ưu hai mục tiêu:** cực tiểu đồng thời $\overline{X}$ và $K$ bằng NSGA-II (GA đa mục tiêu, có trong DEAP).
  - **Cá thể:** hoán vị cùng một gen $K$; nếu $K < K^*$ thì sửa thành $K^*$.
  - **Giải mã:** phép chia cân bằng thành đúng $K$ đoạn.
  - **Toán tử:** OX và đảo đoạn cho phần hoán vị, đột biến $\pm 1$ cho $K$; chọn lọc NSGA-II (xếp hạng không trội và khoảng cách đám đông).
- **Đầu ra:**
  - mặt Pareto $(\overline{X}, K)$, đặt cạnh lời giải của GA đơn mục tiêu;
  - hypervolume (phần không gian mục tiêu bị mặt Pareto trội, càng lớn càng tốt);
  - trả lời câu hỏi: thêm một UAV thì $\overline{X}$ giảm được bao nhiêu.

**Hình:** phác họa mặt Pareto dạng bậc thang, trục hoành là $K$, trục tung là $\overline{X}$.

**Nói:** Lời giải của GA đơn mục tiêu chỉ là một điểm trên mặt Pareto. Mặt Pareto cho người vận hành tự chọn số UAV phù hợp với ngân sách.

---

## 13. Hướng tiếp theo (3): kế hoạch thí nghiệm (1:15)

**Trên slide**

| Thí nghiệm          | Nội dung                                                                                                          |
| ------------------- | ----------------------------------------------------------------------------------------------------------------- |
| Dữ liệu chuẩn       | Thêm topology từ bộ Solomon (bài toán định tuyến có khung thời gian, VRPTW), co giãn tọa độ về vùng 1000 × 1000 m, bên cạnh topology ngẫu nhiên           |
| Thiết bị RE-Mote    | Lặp lại so sánh với vi điều khiển chậm hơn ($\tau$ lớn hơn)                                                       |
| Mô phỏng nhiều vòng | $M = 100$, 100 vòng; theo dõi $\overline{X}$, $K$ và số nút cạn pin theo vòng; cần chọn $P_{proc}$ theo datasheet |
| Độ nhạy             | Tham số GA (quần thể, số thế hệ, $p_c$, $p_m$, toán tử), pin UAV, kích thước gói                                  |

- **Quy trình chung:** seed cố định, lặp nhiều topology, kiểm định Wilcoxon; báo cáo cả thời gian chạy và khả năng mở rộng theo $M$.

**Nói:** Mô phỏng nhiều vòng trả lời câu hỏi bảo mật tốn bao nhiêu tuổi thọ mạng, tức là tầng thứ hai của bài toán.

---

**Tổng thời lượng:** khoảng 16:15, còn khoảng 3:45 dự phòng trong giới hạn 20 phút.
Nếu thiếu giờ: nói lướt slide 2 và slide 6.

**Tài liệu tham khảo** (đặt trên slide cảm ơn):
[1] N. Tekin, "Age of Information minimization for secure data collection in multi UAV-assisted IoT applications," *Internet of Things*, vol. 33, 101672, 2025.
