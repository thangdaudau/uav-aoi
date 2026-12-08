# UAV-IoT data collection tối ưu AoI

Đồ án môn Tính toán tiến hóa (IT4906). Tối ưu tuổi thông tin (AoI) trung bình khi nhiều UAV thu thập dữ liệu có mã hóa từ các thiết bị IoT. Mô hình bài toán, tài liệu tham khảo và hướng đóng góp: [notes/Summary.md](notes/Summary.md).

## Cấu trúc

```
notes/          Ghi chú Obsidian (Summary.md: mô hình hóa, đóng góp, thí nghiệm)
src/uavaoi/     Mã nguồn
  params.py       Tham số mô phỏng (Table 2, 3)
  instance.py     Sinh instance: vị trí nút, kích thước gói
  model.py        Công thức năng lượng, thời gian, AoI
  split.py        Chia hoán vị thành lộ trình: tham lam / cân bằng / tối ưu X̄
  evaluate.py     Đánh giá lời giải một vòng
  simulation.py   Mô phỏng nhiều vòng: năng lượng IoT, lọc nút còn sống
  ga.py           Giải thuật di truyền (DEAP)
  aco.py          Thuật toán đàn kiến MAX-MIN (MMAS)
  local_search_op.py  Local search của ACO: 2-opt, Relocate, Swap
  nn.py           Lời giải nearest-neighbor khởi đầu cho ACO
  nsgaii.py       NSGA-II cho mặt Pareto (K, X̄)
  mip.py          MIP với K cố định (HiGHS qua scipy)
experiments/    Script chạy thí nghiệm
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
python experiments/exp3_aco.py --quick     # chạy thử vài giây
python experiments/exp3_aco.py             # Thí nghiệm 3 đầy đủ: GA rồi ACO cùng thời gian chạy (vài giờ; chia job bằng --insts)
python experiments/exp4_nsgaii.py --quick  # Thí nghiệm 4: mặt Pareto (K, X̄) bằng NSGA-II
python experiments/exp3_aco.py --device RE-Mote   # Thí nghiệm 5: như Thí nghiệm 3 với RE-Mote
python experiments/exp6_multiround.py --quick     # Thí nghiệm 6: mô phỏng nhiều vòng
python experiments/exp7_sensitivity.py --quick    # Thí nghiệm 7: độ nhạy
python experiments/exp3_aco.py --solomon c101 r101 rc101   # vị trí nút từ benchmark Solomon
python experiments/bench_split.py          # đo thời gian các phép chia
```

Trên Windows đặt `PYTHONUTF8=1` để in được tiếng Việt ra console.

Kết quả ghi vào `results/exp1_target/`, `results/exp2_target/`, `results/exp3_aco/`; repo có sẵn runs.csv, summary.csv và biểu đồ của các lần chạy đầy đủ (convergence.csv quá lớn nên không đưa lên).
