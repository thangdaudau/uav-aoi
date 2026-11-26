# UAV-IoT data collection tối ưu AoI

Đồ án môn Tính toán tiến hóa (IT4906). Tối ưu tuổi thông tin (AoI) trung bình khi nhiều UAV thu thập dữ liệu có mã hóa từ các thiết bị IoT. Mô hình bài toán, tài liệu tham khảo và hướng đóng góp: [notes/Summary.md](notes/Summary.md).

## Cấu trúc

```
notes/          Ghi chú Obsidian (Summary.md: mô hình hóa, đóng góp, thí nghiệm)
docs/           Tài liệu tham khảo: paper/, course/, hoclieu/ (PDF không đưa vào git)
report/         Báo cáo, slide nộp (không đưa vào git)
src/uavaoi/     Mã nguồn
  params.py       Tham số mô phỏng (Table 2, 3)
  instance.py     Sinh instance: vị trí nút, kích thước gói
  model.py        Công thức năng lượng, thời gian, AoI
  split.py        Chia hoán vị thành lộ trình: tham lam / cân bằng / tối ưu X̄
  evaluate.py     Đánh giá lời giải một vòng
  simulation.py   Mô phỏng nhiều vòng (chưa cài)
  ga.py           Giải thuật di truyền (DEAP)
  mip.py          MIP với K cố định (HiGHS qua scipy)
experiments/    Script chạy thí nghiệm
results/        Kết quả chạy (không đưa vào git)
tests/          Kiểm thử
```

## Cài đặt

Cần [uv](https://docs.astral.sh/uv/). Trên WSL nên đặt venv trong hệ thống file Linux (nhanh hơn nhiều so với `/mnt/...`):

```bash
uv venv ~/.venvs/uav --python 3.12
source ~/.venvs/uav/bin/activate
uv sync --active
```

Các lần sau chỉ cần `source ~/.venvs/uav/bin/activate`.

## Chạy kiểm thử

```bash
pytest
```

## Chạy thí nghiệm

```bash
python experiments/exp1_split.py --quick   # chạy thử vài giây
python experiments/exp1_split.py           # Thí nghiệm 1 đầy đủ (~1 giờ, 7 tiến trình)
python experiments/exp2_mip.py --quick     # chạy thử ~1,5 phút
python experiments/exp2_mip.py             # Thí nghiệm 2 đầy đủ (~30 phút, 2 tiến trình)
```

Kết quả ghi vào `results/exp1_target/`, `results/exp2_target/`.
