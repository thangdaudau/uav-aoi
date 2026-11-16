"""Tham số mô phỏng.

Table 2 (tham số UAV, kênh truyền, pin) và Table 3 (thời gian mã hóa mỗi byte
theo thiết bị và phương pháp ABE) của [1]. Xem notes/Summary.md, mục 2.4 và 2.7.
Mọi giá trị đã đổi sang đơn vị SI.
"""

AREA = 1000.0  # cạnh vùng mạng (m), trạm tại (0, 0)

H = 50.0  # độ cao bay (m)
V = 20.0  # vận tốc UAV (m/s)
B = 1e6  # băng thông (Hz)
P_TX = 0.1  # công suất phát của nút IoT (W)
P_C = 5.0  # công suất truyền thông của UAV (W)
SIGMA2 = 10 ** (-130 / 10) * 1e-3  # công suất nhiễu: -130 dBm -> W
BETA0 = 10 ** (-60 / 10)  # độ lợi kênh tại 1 m: -60 dB
PACKET_SIZES = (16, 32, 64)  # kích thước gói (byte)

U_TIP = 120.0  # tốc độ đầu cánh (m/s)
D0 = 0.6  # hệ số cản thân
V0 = 4.03  # vận tốc cảm ứng khi lơ lửng (m/s)
RHO = 1.225  # mật độ không khí (kg/m^3)
A = 0.503  # diện tích đĩa rotor (m^2)
R_ROTOR = 0.4  # bán kính rotor (m)
OMEGA = 300.0  # vận tốc góc cánh (rad/s)
S = 0.05  # độ đầy rotor
KAPPA = 0.1  # hệ số hiệu chỉnh công suất cảm ứng
DELTA = 0.012  # hệ số cản profin
W = 20.0  # trọng lượng UAV (N)

E_BAT_UAV = 100e3  # pin UAV (J)
E_BAT_IOT = 10e3  # pin nút IoT (J)
E_ACQ = 600e-6  # năng lượng thu thập dữ liệu (J)

METHODS = ("CP-ABE-BSW", "KB-ABE-GPSW", "KB-ABE-YCT", "NoEnc")

# Thời gian mã hóa mỗi byte (s/byte) [1, Table 3]; NoEnc: không mã hóa.
TAU = {
    "ESP32": {"CP-ABE-BSW": 0.625, "KB-ABE-GPSW": 0.275, "KB-ABE-YCT": 0.25, "NoEnc": 0.0},
    "RE-Mote": {"CP-ABE-BSW": 1.0, "KB-ABE-GPSW": 0.535, "KB-ABE-YCT": 0.45, "NoEnc": 0.0},
}
