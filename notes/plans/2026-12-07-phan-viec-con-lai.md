# Phần việc còn lại (NSGA-II, Thí nghiệm 4–7, Solomon) — Kế hoạch triển khai

**Mục tiêu:** Hoàn thành mọi TODO còn lại của `notes/Summary.md`: NSGA-II cho mặt Pareto $(K, \overline{X})$ (3.2), Thí nghiệm 4–7 (4.4–4.7), mô phỏng nhiều vòng (`simulation.py`) và instance từ benchmark Solomon (TODO chung của mục 4).

**Kiến trúc:** Giữ nguyên luồng hiện có (hoán vị → phép chia → `evaluate_routes`). Thêm tham số `K` (số UAV tối đa) cho `aoi_split` để NSGA-II giải mã ở số UAV do cá thể chọn. Mô phỏng nhiều vòng tách hai tầng đúng như Summary mục 2: năng lượng IoT không phụ thuộc lộ trình nên vòng lặp năng lượng chạy rẻ cho mọi vòng, bộ giải một vòng chỉ chạy ở các vòng được báo cáo. Mỗi thí nghiệm là một script trong `experiments/`, theo đúng khuôn của `exp1_split.py`/`exp3_aco.py` (ghi nối `runs.csv`, chạy lại thì chỉ chạy phần còn thiếu, `--quick`, chia job bằng `--insts`/`--ms`/`--methods`).

**Công nghệ:** Python 3.12, numpy, scipy, DEAP (`tools.selNSGA2`, `algorithms.eaMuPlusLambda`), matplotlib, pytest, pyright strict.

**Đặc tả:** `notes/Summary.md` (mục 2.3.2, 3.2, 4, 4.4–4.7) và `CLAUDE.md` (mục "Bàn giao: phần việc còn lại").

## Ràng buộc chung

- Code, comment, docstring, tài liệu viết bằng **tiếng Việt**; docstring trích số phương trình của Summary ((1)–(17f), (A.x), (11')).
- Pyright `strict` trên `src`, `tests`, `experiments` phải sạch. DEAP thiếu kiểu thì **bổ sung stub ở `typings/deap/`**, không rải `# type: ignore`.
- Tên gọi trong nhãn biểu đồ/tài liệu: "GA" (`objective="target"`), "GA ngây thơ" (`"lex"`), "GA chỉ X̄" (`"aoi"`), "ACO", "NSGA-II".
- Seed instance: `1000 * M + inst_id`; seed bộ giải: `100_000 * M + 1000 * P.METHODS.index(method) + inst_id` (như exp1/exp3).
- Từ Thí nghiệm 3 trở đi mọi bộ giải dùng phép chia tối ưu $\overline{X}$ (`split="aoi"`).
- Script thí nghiệm: ghi nối từng instance vào `results/<exp>/runs.csv` ngay khi xong; có `--quick`, `--out`, `--summarize-only`, `--workers`, `--insts`. Chỉ commit kết quả chính thức Summary dùng; thêm thư mục vào whitelist `.gitignore`, trừ `convergence.csv`.
- Không đổi kết quả của Thí nghiệm 1–3: mọi thay đổi ở `split.py`, `ga.py`, `instance.py` phải giữ nguyên hành vi mặc định (test hiện có vẫn qua).

## Trọng tâm review

1. **`aoi_split` với K > K\*** phải cắt thành *tối đa* K lộ trình chứ không phải *đúng* K: chia thêm một lộ trình làm $T_i$ của các nút phía sau sớm hơn, nên $\overline{X} = t_{\text{end}} - \overline{T}$ có thể *tăng*. Ép đúng K thì "thêm UAV không làm $\overline{X}$ xấu đi" (Summary 3.2) sai. Test `test_aoi_split_K_monotone` (Task 1) giữ điều này.
2. **Mặt Pareto chạm trần `k_extra`:** nếu điểm có K lớn nhất của mặt bằng đúng trần K\* + `k_extra` thì mặt có thể bị cắt cụt. exp4 ghi cột `capped` (Task 4), Summary phải nhắc nếu có instance bị cắt cụt.
3. **Mô phỏng nhiều vòng có thể không có nút nào chết:** với pin IoT 10 kJ, mỗi vòng nút tốn nhiều nhất $P_{\text{proc}} \cdot 64 \cdot \tau$ ≈ 9 J (ESP32, CP-ABE-BSW), nên 100 vòng tốn ≤ 0,9 kJ. Kết quả "0 nút cạn năng lượng" là kết quả đúng của mô hình, không phải lỗi. Test `test_no_death_with_default_battery` (Task 5) khẳng định điều này; Task 6 thêm `--e-bat-iot` cho kịch bản pin nhỏ.
4. **Tập nút còn sống rỗng hoặc chỉ còn 1 nút:** `round_instance` phải trả về instance hợp lệ khi còn 1 nút, và exp6 phải ghi `K = 0`, `aoi = nan` thay vì gọi bộ giải khi tập rỗng (test ở Task 5).
5. **Instance Solomon có tọa độ âm sau khi dời trạm về gốc:** khoảng cách vẫn đúng, nhưng phải kiểm tra mọi nút một UAV vẫn phục vụ được (bay đi về ≤ pin), nếu không `greedy_cuts` ném `ValueError`. Test `test_solomon_feasible` (Task 8).

## Quyết định cần người dùng xác nhận trước khi chạy thí nghiệm đầy đủ

- **$P_{\text{proc}}$** (Summary 2.3.2 ghi "mô hình gốc không cho giá trị"). Đề xuất lấy dòng điện CPU chạy hết công suất trong datasheet nhân 3,3 V:
  - ESP32: 240 MHz, hai lõi, modem-sleep, 68 mA (ESP32 Series Datasheet, bảng "Power Consumption by Power Modes"), tức 0,2244 W.
  - RE-Mote (TI CC2538): MCU 32 MHz active, 13 mA (CC2538 Datasheet, "Active-Mode MCU 32 MHz"), tức 0,0429 W.

  Agent thực thi phải mở hai datasheet để kiểm lại các số này trước khi ghi vào `params.py`.
- **Pin IoT cho kịch bản stress của exp6:** đề xuất 300 J (`--e-bat-iot 300`). Với ESP32 + CP-ABE-BSW, mỗi vòng trung bình tốn 0,2244 · 37,33 · 0,625 ≈ 5,2 J, nên nút bắt đầu chết quanh vòng 50–60.

---

## Cấu trúc file

| File | Trách nhiệm | Task |
| --- | --- | --- |
| `src/uavaoi/split.py` (sửa) | `aoi_split(inst, perm, K=None)`: tối đa K lộ trình | 1 |
| `typings/deap/tools.pyi`, `algorithms.pyi` (sửa) | stub `selNSGA2`, `eaMuPlusLambda`, `cxPartialyMatched`, `mutShuffleIndexes` | 2, 7 |
| `src/uavaoi/nsgaii.py` (đang trống) | `run_nsga2`, `pareto_filter`, `hypervolume_2d` | 2 |
| `tests/test_nsgaii.py` (mới) | test NSGA-II, hypervolume | 2 |
| `experiments/exp3_aco.py` (sửa) | thêm `--device` (Thí nghiệm 5) | 3 |
| `experiments/exp4_nsgaii.py` (mới) | Thí nghiệm 4 | 4 |
| `src/uavaoi/params.py`, `model.py` (sửa) | `P_PROC`, `iot_round_energy` (11') | 5 |
| `src/uavaoi/simulation.py` (đang trống) | vòng lặp năng lượng, instance của vòng | 5 |
| `tests/test_simulation.py` (mới) | test mô phỏng | 5 |
| `experiments/exp6_multiround.py` (mới) | Thí nghiệm 6 | 6 |
| `src/uavaoi/ga.py`, `instance.py` (sửa) | `crossover`, `mutation`, `packet_sizes` cho độ nhạy | 7 |
| `experiments/exp7_sensitivity.py` (mới) | Thí nghiệm 7 | 7 |
| `src/uavaoi/instance.py` (sửa), `tests/test_instance.py` (mới) | `load_solomon` | 8 |
| `notes/Summary.md`, `README.md`, `CLAUDE.md`, `.gitignore` | tài liệu, kết quả | 9 |

---

### Task 0: Môi trường trên Windows

Máy này chưa có `uv` và venv; CLAUDE.md mô tả venv WSL ở `~/.venvs/uav`. Trên Windows (Git Bash) làm như sau:

- [ ] **Bước 1: Cài uv và tạo venv ngoài repo**

```bash
pip install uv          # hoặc: winget install astral-sh.uv
uv venv ~/.venvs/uav --python 3.12
UV_PROJECT_ENVIRONMENT=~/.venvs/uav uv sync
```

- [ ] **Bước 2: Chạy kiểm tra gốc**

Chạy: `~/.venvs/uav/Scripts/pytest -q` và `~/.venvs/uav/Scripts/pyright`
Kết quả mong đợi: mọi test PASS, pyright `0 errors`. Từ đây trở đi, `PY` = `~/.venvs/uav/Scripts/python` (WSL: `~/.venvs/uav/bin/python`).

---

### Task 1: `aoi_split` với số UAV tối đa K

**Files:**
- Sửa: `src/uavaoi/split.py` (`aoi_split`, `_cuts_to_routes`)
- Test: `tests/test_split.py`

**Interfaces:**
- Produces: `aoi_split(inst: Instance, perm: IntArray, K: int | None = None) -> list[IntArray]`. `K=None` nghĩa là K\* (hành vi cũ). Nếu `K < K*` thì ném `ValueError`; nếu `K > n` thì coi là `n`. Kết quả gồm tối đa K lộ trình khác rỗng, khả thi pin, có $\overline{X}$ nhỏ nhất trong mọi cách cắt hoán vị thành ≤ K đoạn liên tiếp. `SPLITS["aoi"]` không đổi.

- [ ] **Bước 1: Viết test hỏng**

```python
def brute_force_aoi_at_most(inst, perm, K) -> float:
    """X̄ nhỏ nhất trên mọi cách cắt perm thành 1..K đoạn liên tiếp khả thi pin."""
    # duyệt k = 1..K, itertools.combinations(range(1, n), k - 1), bỏ cách cắt vượt pin

@pytest.mark.parametrize("seed", range(6))
def test_aoi_split_K_matches_brute_force(seed):
    inst, perm = small_battery_instance(8, seed)
    k_star = min_routes(inst, perm)
    for K in (k_star, k_star + 1, k_star + 2):
        routes = aoi_split(inst, perm, K)
        assert len(routes) <= K and all(len(r) > 0 for r in routes)
        assert np.array_equal(np.concatenate(routes), perm)
        assert all(route_energy(inst, r) <= inst.e_bat for r in routes)
        assert evaluate_routes(inst, routes).aoi == pytest.approx(brute_force_aoi_at_most(inst, perm, K))

@pytest.mark.parametrize("seed", range(6))
def test_aoi_split_K_monotone(seed):
    inst, perm = small_battery_instance(12, seed)
    k_star = min_routes(inst, perm)
    xs = [evaluate_routes(inst, aoi_split(inst, perm, K)).aoi for K in range(k_star, k_star + 4)]
    assert all(b <= a + 1e-9 for a, b in zip(xs, xs[1:]))

def test_aoi_split_K_default_and_errors():
    inst, perm = small_battery_instance(10, 0)
    k_star = min_routes(inst, perm)
    assert [r.tolist() for r in aoi_split(inst, perm)] == [r.tolist() for r in aoi_split(inst, perm, k_star)]
    with pytest.raises(ValueError):
        aoi_split(inst, perm, k_star - 1)
```

- [ ] **Bước 2: Chạy test, xác nhận hỏng**

Chạy: `~/.venvs/uav/Scripts/pytest tests/test_split.py -k "aoi_split_K" -v`
Kết quả mong đợi: FAIL (`TypeError: aoi_split() takes 2 positional arguments`).

- [ ] **Bước 3: Cài `aoi_split(..., K=None)`**

Cách làm: cho phép đoạn rỗng trên đường chéo, rồi chạy cùng quy hoạch động "đúng K đoạn". Cụ thể: `E[i, i]` khả thi, `S[i, i] = 0`, `D[i, i] = -inf` (không ảnh hưởng ngưỡng θ). Khi đó "đúng K đoạn có thể rỗng" tương đương "tối đa K đoạn". `_cuts_to_routes` bỏ các đoạn rỗng. Khi `K == K*`, đoạn rỗng không giúp gì vì ít hơn K\* đoạn là không khả thi, nên kết quả hiện tại giữ nguyên. Lọc `cand` theo `>= tau_min` sẽ bỏ giá trị `-inf`. Cập nhật docstring (Summary 3.2).

- [ ] **Bước 4: Chạy toàn bộ test của split và MIP**

Chạy: `~/.venvs/uav/Scripts/pytest tests/test_split.py tests/test_mip.py -v` và `~/.venvs/uav/Scripts/pyright`
Kết quả mong đợi: PASS hết, kể cả `test_aoi_split_matches_brute_force` cũ; pyright 0 lỗi.

- [ ] **Bước 5: Kiểm tra hiệu năng không đổi**

Chạy: `PY experiments/bench_split.py`
Kết quả mong đợi: thời gian `aoi` ở $M = 40$–$120$ trong khoảng 0,45–3,2 ms, lệch không quá ~20%.

- [ ] **Bước 6: Commit**

```bash
git add src/uavaoi/split.py tests/test_split.py
git commit -m "aoi_split: tham số K (số UAV tối đa) cho NSGA-II"
```

---

### Task 2: NSGA-II

**Files:**
- Sửa: `src/uavaoi/nsgaii.py`, `typings/deap/tools.pyi`, `typings/deap/algorithms.pyi`
- Test: `tests/test_nsgaii.py`

**Interfaces:**
- Consumes: `aoi_split(inst, perm, K)` (Task 1), `min_routes`, `evaluate_routes`.
- Produces:
  - `ParetoPoint = tuple[int, float, list[int]]`: (K thực dùng, X̄, cá thể gen 0..n-1).
  - `run_nsga2(inst: Instance, seed: int, mu: int = 60, lambda_: int = 60, ngen: int = 1000, cxpb: float = 0.8, mutpb: float = 0.2, k_extra: int = 6) -> tuple[list[ParetoPoint], float]`: mặt Pareto (K tăng dần, X̄ giảm ngặt) và thời gian chạy.
  - `pareto_filter(points: Sequence[tuple[int, float]]) -> list[tuple[int, float]]`: điểm không bị trội, sắp theo K tăng.
  - `hypervolume_2d(front: Sequence[tuple[int, float]], ref: tuple[float, float]) -> float`, bài toán cực tiểu cả hai trục.

Thiết kế (Summary 3.2, chốt ở đây):
- `creator.create("FitnessPareto", base.Fitness, weights=(-1.0, -1.0))`, `creator.create("IndividualPareto", list, fitness=creator.FitnessPareto, k=0)`; danh sách là hoán vị 0..n-1 như `ga.py`, thuộc tính `k` là gen số UAV tối đa.
- Khởi tạo: `k = K*(perm) + random.randint(0, k_extra)`.
- Đánh giá (Lamarck): kẹp `k` vào `[K*, min(n, K* + k_extra)]`, ghi lại vào `ind.k`; `res = evaluate_routes(inst, aoi_split(inst, perm, ind.k))`; fitness `(float(res.K), res.aoi)` dùng **K thực dùng**, vì cắt tối đa k đoạn có thể dùng ít hơn k.
- Lai ghép: `tools.cxOrdered` trên phần hoán vị, rồi đổi `k` của hai cha mẹ với xác suất 0,5. Đột biến: `tools.mutInversion`, rồi với xác suất 0,5 cộng `random.choice((-1, 1))` vào `k`.
- `tools.selNSGA2` làm `select`; `algorithms.eaMuPlusLambda(pop, tb, mu, lambda_, cxpb, mutpb, ngen)`. Lưu ý `varOr` đòi `cxpb + mutpb <= 1`.
- Lưu trữ: mỗi lần đánh giá cập nhật `archive[K] = (X̄, cá thể)` nếu X̄ tốt hơn; mặt trả về là `pareto_filter` trên archive. Không cần `tools.ParetoFront`.
- `random.seed(seed)` như `run_ga`.

- [ ] **Bước 1: Bổ sung stub DEAP**

`tools.pyi`: `def selNSGA2[T](individuals: Sequence[T], k: int, nd: str = "standard") -> list[T]: ...`
`algorithms.pyi`: `def eaMuPlusLambda(population: list[Any], toolbox: Toolbox, mu: int, lambda_: int, cxpb: float, mutpb: float, ngen: int, stats: Statistics | None = None, halloffame: HallOfFame | None = None, verbose: bool = ...) -> tuple[list[Any], Logbook]: ...`

- [ ] **Bước 2: Viết test hỏng**

```python
def test_hypervolume_2d_hand():
    assert hypervolume_2d([(1, 10.0), (2, 6.0)], (4.0, 12.0)) == pytest.approx(14.0)
    assert hypervolume_2d([], (4.0, 12.0)) == 0.0

def test_pareto_filter():
    assert pareto_filter([(2, 6.0), (1, 10.0), (3, 6.0), (2, 7.0), (4, 5.0)]) == [(1, 10.0), (2, 6.0), (4, 5.0)]

def test_nsga2_front_matches_mip():
    # bài 6 nút, pin 40 kJ (như test_mip): với mỗi K trên mặt, X̄ của NSGA-II = X̄ tối ưu MIP với tối đa K UAV
    rng = np.random.default_rng(1)
    inst = build_instance(rng.uniform(0, P.AREA, (6, 2)), rng.choice(P.PACKET_SIZES, 6), 0.25, e_bat=40e3)
    front, _ = run_nsga2(inst, seed=0, ngen=150)
    Ks = [k for k, _, _ in front]
    assert Ks == sorted(Ks) and len(set(Ks)) == len(Ks)
    assert all(b[1] < a[1] for a, b in zip(front, front[1:]))
    for K, aoi, ind in front:
        assert aoi == pytest.approx(solve_mip(inst, K, mip_rel_gap=1e-9).result.aoi, rel=1e-6)
        assert sorted(ind) == list(range(6))
    assert Ks[0] == next(k for k in range(1, 7) if solve_mip(inst, k).result is not None)  # K_min

def test_nsga2_respects_k_extra():
    inst = make_instance(20, 0.25, seed=3, e_bat=40e3)
    front, _ = run_nsga2(inst, seed=1, ngen=30, k_extra=2)
    for K, _, ind in front:
        assert K <= min_routes(inst, np.asarray(ind, dtype=np.int64) + 1) + 2
```

- [ ] **Bước 3: Chạy test, xác nhận hỏng**

Chạy: `~/.venvs/uav/Scripts/pytest tests/test_nsgaii.py -v`
Kết quả mong đợi: FAIL (`ImportError`).

- [ ] **Bước 4: Cài `nsgaii.py` theo thiết kế trên** (docstring module trích Summary 3.2)

- [ ] **Bước 5: Chạy test và pyright**

Chạy: `~/.venvs/uav/Scripts/pytest tests/test_nsgaii.py -v` và `~/.venvs/uav/Scripts/pyright`
Kết quả mong đợi: PASS; 0 lỗi.

- [ ] **Bước 6: Commit**

```bash
git add src/uavaoi/nsgaii.py tests/test_nsgaii.py typings/deap
git commit -m "NSGA-II (DEAP) cho mặt Pareto (K, X̄)"
```

---

### Task 3: Thí nghiệm 5 — RE-Mote (thêm `--device` cho exp3)

**Files:**
- Sửa: `experiments/exp3_aco.py`

**Interfaces:**
- Produces: tham số dòng lệnh `--device {ESP32,RE-Mote}`, mặc định `ESP32`. Thư mục ra mặc định là `results/exp3_aco` với ESP32 và `results/exp5_remote` với RE-Mote (`*_quick` khi `--quick`). Task tuple thành `(M, method, inst_id, ngen, device)`. Cột `device` **không** thêm vào CSV, để `runs.csv` của exp3 vẫn đọc được.

- [ ] **Bước 1: Thêm `--device`, truyền xuống `run_instance` thay cho hằng `DEVICE` import từ exp1** (docstring: thêm lệnh chạy Thí nghiệm 5, Summary 4.5)

- [ ] **Bước 2: Kiểm tra ESP32 không đổi**

Chạy: `PY experiments/exp3_aco.py --summarize-only`
Kết quả mong đợi: `results/exp3_aco/summary.csv` giống hệt bản đã commit (`git diff --stat results/exp3_aco` trống, trừ PNG nếu matplotlib khác phiên bản).

- [ ] **Bước 3: Chạy thử RE-Mote**

Chạy: `PY experiments/exp3_aco.py --device RE-Mote --quick`
Kết quả mong đợi: tạo `results/exp5_remote_quick/{runs.csv,summary.csv,aoi_K_vs_M.png}`, 2 instance × 4 phương pháp, mỗi instance một dòng GA và một dòng ACO.

- [ ] **Bước 4: pyright, commit**

```bash
git add experiments/exp3_aco.py
git commit -m "exp3: --device cho Thí nghiệm 5 (RE-Mote)"
```

---

### Task 4: Thí nghiệm 4 — mặt Pareto NSGA-II

**Files:**
- Tạo: `experiments/exp4_nsgaii.py`

**Interfaces:**
- Consumes: `run_nsga2`, `hypervolume_2d` (Task 2); `results/exp1_target/runs.csv` (cấu hình `aoi` = GA) và `results/exp3_aco/runs.csv` (solver `aco`), để đặt điểm GA/ACO lên cùng hình mà không phải chạy lại.
- Produces: `results/exp4_nsgaii/`:
  - `fronts.csv`: một dòng cho mỗi điểm mặt; cột `M, method, inst_id, K, aoi, time, capped`.
  - `summary.csv`: mỗi kịch bản một dòng; cột `n`, `K_min_nsga` trung bình, `K_ga`, `K_aco`, số điểm mặt trung bình, `dX_per_uav` (mức giảm X̄ trung bình, tính bằng s và %, khi thêm UAV đầu tiên tính từ K nhỏ nhất của mặt), `hv_nsga`, `hv_ga`, `hv_aco`, `n_capped`.
  - `pareto_<method>.png`: lưới hình theo M, mỗi ô vẽ mặt của mọi instance (đường mờ), điểm GA (◆) và điểm ACO (■).

Thiết lập (chốt): ESP32, 4 phương pháp, $M \in \{40, 80, 120\}$, 5 instance (`inst_id` 0–4) mỗi kịch bản, tổng 60 instance; `ngen=1000`, `k_extra=6`; seed như exp1. Điểm tham chiếu hypervolume tính riêng từng instance: `ref = (max K trên mọi điểm + 1, 1,1 × max X̄ trên mọi điểm)`, gồm cả điểm GA và ACO của instance đó. `capped` = điểm K lớn nhất của mặt bằng `K*` của cá thể đó + `k_extra`.

- [ ] **Bước 1: Viết script theo khuôn `exp3_aco.py`** (`run_instance`, `summarize`, `plot`, `main` với `--instances 5`, `--insts`, `--ms 40 80 120`, `--methods`, `--ngen`, `--quick` = M 40, 2 instance, ngen 30). Chạy lại thì bỏ qua instance đã có trong `fronts.csv`.

- [ ] **Bước 2: Chạy thử**

Chạy: `PY experiments/exp4_nsgaii.py --quick`
Kết quả mong đợi: `results/exp4_nsgaii_quick/` có đủ 3 loại file. Với mỗi instance, K đầu của mặt ≤ K của GA trong `exp1_target` (in cảnh báo nếu không đúng; với ngen 30 có thể chưa đúng). `hv_nsga >= hv_ga` vì mặt chứa nhiều điểm.

- [ ] **Bước 3: pyright, commit**

```bash
git add experiments/exp4_nsgaii.py
git commit -m "Thí nghiệm 4: mặt Pareto (K, X̄) bằng NSGA-II"
```

---

### Task 5: Mô phỏng nhiều vòng

**Files:**
- Sửa: `src/uavaoi/params.py`, `src/uavaoi/model.py`, `src/uavaoi/simulation.py`
- Test: `tests/test_simulation.py`

**Interfaces:**
- Produces:
  - `params.P_PROC: dict[str, float] = {"ESP32": 0.2244, "RE-Mote": 0.0429}` (W, comment ghi nguồn datasheet; xem "Quyết định cần xác nhận").
  - `model.iot_round_energy(L: npt.ArrayLike, tau: float, p_proc: float) -> FloatArray`: năng lượng một vòng của mỗi nút theo (11'), bằng $E^{\text{acq}} + P_{\text{tx}} \cdot 8L/R + P_{\text{proc}} \cdot L\tau$.
  - `simulation.RoundState` (dataclass): `round: int` (1..n_rounds), `L: IntArray (M,)`, `alive: IntArray` (chỉ số nút gốc 1..M còn sống ở vòng này, tăng dần), `energy_left: FloatArray (M,)` (sau khi trừ vòng này).
  - `simulation.simulate_energy(M: int, tau: float, p_proc: float, n_rounds: int, seed: int, e_bat_iot: float = P.E_BAT_IOT) -> list[RoundState]`. Kích thước gói của vòng r sinh bằng `np.random.default_rng([seed, r])`. Nút còn sống ở vòng r khi chưa chết ở vòng trước **và** `energy_left > E_enc + E_tx` của gói vòng r (17f). Nút đã chết thì chết vĩnh viễn và không bị trừ năng lượng nữa. Nút còn sống bị trừ `iot_round_energy`.
  - `simulation.round_instance(coords: FloatArray, state: RoundState, tau: float, e_bat: float = P.E_BAT_UAV) -> Instance | None`: instance của các nút còn sống (nút i của instance ứng với `state.alive[i-1]`); trả về `None` khi không còn nút nào.

- [ ] **Bước 1: Viết test hỏng**

```python
def test_iot_round_energy_hand():
    e = iot_round_energy([16, 64], 0.5, 0.2)
    assert e[0] == pytest.approx(P.E_ACQ + P.P_TX * 8 * 16 / model.data_rate() + 0.2 * 16 * 0.5)

def test_no_death_with_default_battery():
    states = simulate_energy(100, P.TAU["ESP32"]["CP-ABE-BSW"], P.P_PROC["ESP32"], 100, seed=0)
    assert len(states) == 100 and all(len(s.alive) == 100 for s in states)

def test_energy_accounting_and_death_is_permanent():
    states = simulate_energy(30, 0.625, 0.2244, 100, seed=1, e_bat_iot=300.0)
    used = sum(...)  # cộng iot_round_energy của các vòng nút i còn sống
    # energy_left[i] == 300 - used_i với mọi i; tập alive không tăng giữa các vòng;
    # có ít nhất một nút chết trước vòng 100
    ...

def test_round_instance_maps_alive_nodes():
    # coords M=5, state.alive = [2, 5] → inst.n == 2, inst.coords == coords[[1, 4]], inst.L == state.L[[1, 4]]
    # state.alive rỗng → None

def test_same_seed_same_packets():
    a = simulate_energy(10, 0.25, 0.2, 5, seed=7); b = simulate_energy(10, 0.25, 0.2, 5, seed=7)
    assert all(np.array_equal(x.L, y.L) for x, y in zip(a, b))
```

- [ ] **Bước 2: Chạy test, xác nhận hỏng**

Chạy: `~/.venvs/uav/Scripts/pytest tests/test_simulation.py -v`
Kết quả mong đợi: FAIL (`ImportError`).

- [ ] **Bước 3: Cài `P_PROC`, `iot_round_energy`, `simulate_energy`, `round_instance`**

`round_instance` dùng `instance.build_instance(coords[alive - 1], state.L[alive - 1], tau, e_bat)`.

- [ ] **Bước 4: Chạy test, pyright**

Kết quả mong đợi: PASS; 0 lỗi.

- [ ] **Bước 5: Commit**

```bash
git add src/uavaoi/params.py src/uavaoi/model.py src/uavaoi/simulation.py tests/test_simulation.py
git commit -m "Mô phỏng nhiều vòng: năng lượng IoT (11'), lọc nút (17f), instance của vòng"
```

---

### Task 6: Thí nghiệm 6 — mô phỏng nhiều vòng

**Files:**
- Tạo: `experiments/exp6_multiround.py`

**Interfaces:**
- Consumes: `simulate_energy`, `round_instance` (Task 5), `run_ga`, `run_aco`.
- Produces: `results/exp6_multiround/`:
  - `alive.csv`: mỗi vòng một dòng (rẻ, tính cho mọi vòng); cột `device, method, inst_id, e_bat_iot, round, alive, e_left_min`.
  - `runs.csv`: mỗi vòng giải một dòng cho mỗi bộ giải; cột `device, method, inst_id, e_bat_iot, round, solver, n_alive, K, aoi, t_end, time`. Khi `round_instance` trả về `None` thì ghi `K=0, aoi=nan`.
  - `summary.csv` và `aoi_K_alive_vs_round.png`: hàng hình là X̄, K, số nút sống; cột hình là thiết bị; mỗi phương pháp mã hóa một màu.

Thiết lập (chốt): $M = 100$, 100 vòng, ESP32 và RE-Mote, 4 phương pháp, 3 instance. Tọa độ sinh bằng seed `1000M + inst_id` (`make_instance(...).coords`); seed gói tin là `1000M + inst_id`. Vòng giải mặc định `--solve-rounds 1 20 40 60 80 100` (bao gồm 40, 60, 80, 100 của [1]). Mỗi vòng giải chạy GA (`ngen` mặc định 1000) rồi ACO cùng thời gian, như exp3. `--e-bat-iot` mặc định 10e3. Chạy lại thì bỏ qua các `(device, method, inst_id, e_bat_iot, round)` đã có trong `runs.csv`, nên chạy tiếp được khi bị cắt ở giới hạn 12 giờ của Kaggle. Đơn vị công việc của pool là một `(device, method, inst_id, e_bat_iot, round)`.

- [ ] **Bước 1: Viết script theo khuôn exp3** (`--devices`, `--methods`, `--instances 3`, `--insts`, `--rounds 100`, `--solve-rounds`, `--e-bat-iot`, `--ngen`, `--quick` = M 30, 10 vòng, giải vòng 1 và 10, ngen 20, 1 instance)

- [ ] **Bước 2: Chạy thử hai mức pin**

Chạy: `PY experiments/exp6_multiround.py --quick` và `PY experiments/exp6_multiround.py --quick --e-bat-iot 50`
Kết quả mong đợi: lần 1 có `alive` = 30 ở mọi vòng. Lần 2 (pin 50 J) có `alive` giảm dần với CP-ABE-BSW/ESP32, còn NoEnc giữ nguyên 30. Chạy lại cùng lệnh in "còn 0/... chưa chạy".

- [ ] **Bước 3: pyright, commit**

```bash
git add experiments/exp6_multiround.py
git commit -m "Thí nghiệm 6: mô phỏng nhiều vòng"
```

---

### Task 7: Thí nghiệm 7 — độ nhạy

**Files:**
- Sửa: `src/uavaoi/ga.py` (`run_ga`), `src/uavaoi/instance.py` (`make_instance`), `typings/deap/tools.pyi`
- Tạo: `experiments/exp7_sensitivity.py`
- Test: `tests/test_split.py` (thêm test GA và instance)

**Interfaces:**
- Produces:
  - `run_ga(..., crossover: str = "ox", mutation: str = "inversion")`: `"ox"` → `tools.cxOrdered`, `"pmx"` → `tools.cxPartialyMatched`; `"inversion"` → `tools.mutInversion`, `"shuffle"` → `tools.mutShuffleIndexes(indpb=0.05)`. Giá trị khác thì `ValueError`. Mặc định không đổi hành vi (cùng seed thì cùng kết quả như trước).
  - `make_instance(M, tau, seed, e_bat=P.E_BAT_UAV, packet_sizes: Sequence[int] = P.PACKET_SIZES)`: tọa độ sinh trước gói tin nên cùng seed thì cùng tọa độ với mọi `packet_sizes`.
  - Stub: `cxPartialyMatched[S: MutableSequence[int]](ind1: S, ind2: S) -> tuple[S, S]`, `mutShuffleIndexes[S: MutableSequence[Any]](individual: S, indpb: float) -> tuple[S]`.

Thiết lập (chốt): ESP32, KB-ABE-YCT, $M = 80$, 10 instance, GA (`target`, chia tối ưu X̄). Mỗi lần chỉ đổi một yếu tố so với cấu hình gốc (pop 60, ngen 1000, $p_c$ 0,8, $p_m$ 0,2, OX, đảo đoạn, pin 100 kJ, gói ngẫu nhiên):
- `pop` ∈ {30, 120}
- `ngen2000` (đường hội tụ của nó cho cả 250/500/1000/2000 thế hệ)
- `cxpb` ∈ {0,6, 0,9, 1,0}
- `mutpb` ∈ {0,05, 0,1, 0,4}
- `pmx`, `shuffle`
- `e_bat` ∈ {60, 80, 120, 150} kJ
- `packet` ∈ {16, 32, 64} (mọi nút cùng kích thước)

Tổng 1 + 2 + 1 + 3 + 3 + 2 + 4 + 3 = 19 cấu hình × 10 instance. Thư mục ra `results/exp7_sensitivity/`: `runs.csv` (cột `config, factor, value, inst_id, K, aoi, time`), `convergence.csv`, `summary.csv` (K, X̄ trung bình ± độ lệch chuẩn, ΔX̄ % so với gốc, Wilcoxon theo cặp với gốc trên các instance cùng K), `convergence.png` (đường X̄ tốt nhất theo thế hệ, mỗi yếu tố GA một ô), `model_params.png` (K và X̄ theo pin và kích thước gói).

- [ ] **Bước 1: Viết test hỏng**

```python
def test_run_ga_operators():
    inst = make_instance(15, 0.25, seed=0)
    base = run_ga(inst, "aoi", seed=1, ngen=20)
    assert run_ga(inst, "aoi", seed=1, ngen=20, crossover="ox", mutation="inversion")[1].aoi == base[1].aoi
    for cx, mut in (("pmx", "inversion"), ("ox", "shuffle")):
        ind, res, _, _ = run_ga(inst, "aoi", seed=1, ngen=20, crossover=cx, mutation=mut)
        assert sorted(ind) == list(range(15))
    with pytest.raises(ValueError):
        run_ga(inst, "aoi", seed=1, ngen=1, crossover="x")

def test_make_instance_packet_sizes_keeps_coords():
    a = make_instance(20, 0.25, seed=5); b = make_instance(20, 0.25, seed=5, packet_sizes=(64,))
    assert np.array_equal(a.coords, b.coords) and np.all(b.L == 64)
```

- [ ] **Bước 2: Chạy test, xác nhận hỏng** — `pytest tests/test_split.py -k "operators or packet_sizes" -v` → FAIL (`TypeError`)

- [ ] **Bước 3: Cài `crossover`/`mutation`, `packet_sizes`, stub; chạy lại toàn bộ test** → PASS. Kết quả exp1 không đổi vì mặc định giữ nguyên.

- [ ] **Bước 4: Viết `exp7_sensitivity.py`** (`CONFIGS: dict[str, dict[str, Any]]` gồm tên cấu hình và đối số khác gốc; `--configs` để chia job; `--quick` = M 30, 2 instance, ngen 30)

- [ ] **Bước 5: Chạy thử** — `PY experiments/exp7_sensitivity.py --quick` → đủ file; summary có 19 dòng.

- [ ] **Bước 6: pyright, commit**

```bash
git add src/uavaoi/ga.py src/uavaoi/instance.py typings/deap tests/test_split.py experiments/exp7_sensitivity.py
git commit -m "Thí nghiệm 7: độ nhạy tham số GA và mô hình"
```

---

### Task 8: Instance từ benchmark Solomon

**Files:**
- Sửa: `src/uavaoi/instance.py`, `experiments/exp3_aco.py`
- Test: `tests/test_instance.py`

**Interfaces:**
- Produces:
  - `load_solomon(path: Path, M: int, tau: float, seed: int, e_bat: float = P.E_BAT_UAV) -> Instance`. Đọc bảng CUSTOMER: dòng 0 là trạm, lấy M khách đầu theo `CUST NO.`. Dời trạm về gốc (`xy - depot`) rồi nhân hệ số `1000 / max(xmax - xmin, ymax - ymin)` tính trên cả 101 điểm. Kích thước gói sinh bằng `default_rng(seed)`. Bỏ qua demand và time window.
  - exp3: `--solomon NAME [NAME ...]` (ví dụ `c101 r101 rc101`). Khi có cờ này, mỗi tên là một instance với $M = 100$; cột `inst_id` thay bằng cột `solomon`; thư mục ra mặc định `results/exp3_solomon`.

- [ ] **Bước 1: Viết test hỏng**

```python
SOLOMON = Path(__file__).parents[1] / "experiments/solomon-100/In"

def test_solomon_scaling():
    inst = load_solomon(SOLOMON / "c101.txt", 100, 0.25, seed=0)
    assert inst.n == 100
    # khách 1 của c101 ở (45, 68), trạm ở (40, 50): sau khi dời và co giãn vẫn cùng hướng (5, 18)
    assert inst.coords[0][1] / inst.coords[0][0] == pytest.approx(18 / 5)
    assert np.ptp(np.vstack([[0.0, 0.0], inst.coords]), axis=0).max() <= 1000.0 + 1e-9

@pytest.mark.parametrize("name", ["c101", "r101", "rc101", "c201", "r201", "rc201"])
def test_solomon_feasible(name):
    inst = load_solomon(SOLOMON / f"{name}.txt", 100, P.TAU["RE-Mote"]["CP-ABE-BSW"], seed=0)
    assert min_routes(inst, np.arange(1, 101)) >= 1   # không ném ValueError: mọi nút phục vụ được
```

- [ ] **Bước 2: Chạy test, xác nhận hỏng** → FAIL (`ImportError`)
- [ ] **Bước 3: Cài `load_solomon`, thêm `--solomon` vào exp3; chạy test, pyright** → PASS
- [ ] **Bước 4: Chạy thử** — `PY experiments/exp3_aco.py --solomon c101 r101 --ngen 20` → `results/exp3_solomon_quick/` hoặc thư mục `--out`, mỗi tên hai dòng (GA, ACO)
- [ ] **Bước 5: Commit**

```bash
git add src/uavaoi/instance.py tests/test_instance.py experiments/exp3_aco.py
git commit -m "Instance từ benchmark Solomon (co giãn về 1000 × 1000 m)"
```

---

### Task 9: Chạy thí nghiệm đầy đủ và cập nhật tài liệu

Chạy trên Kaggle theo CLAUDE.md, mục "Bàn giao": tối đa 5 job CPU; đóng gói `src/`, các script cần, `requirements.txt` chỉ có `deap`; script vào đặt `--out Path.cwd() / "<exp>"` và đọc lại từ `KJOB_RESUME_DIR`. Chia job:

| Thí nghiệm | Lệnh | Chia job |
| --- | --- | --- |
| 4 | `exp4_nsgaii.py` | `--ms 40`, `--ms 80`, `--ms 120 --methods ...` (2 job) |
| 5 | `exp3_aco.py --device RE-Mote` | `--insts` 0–2, 3–5, 6–8, 9–11, 12–14 |
| 6 | `exp6_multiround.py` rồi `--e-bat-iot 300` | `--devices` × `--methods` |
| 7 | `exp7_sensitivity.py` | `--configs` theo nhóm yếu tố |
| Solomon | `exp3_aco.py --solomon c101 c201 r101 r201 rc101 rc201` | 1 job |

- [ ] **Bước 1: Xác nhận hai quyết định ở đầu kế hoạch với người dùng** ($P_{\text{proc}}$, pin stress), rồi mới chạy exp6.
- [ ] **Bước 2: Chạy các job; gom kết quả về `results/<exp>/`; chạy `--summarize-only` cho từng thí nghiệm.**
- [ ] **Bước 3: Cập nhật `notes/Summary.md`**
  - 2.3.2: giá trị $P_{\text{proc}}$ kèm nguồn.
  - 3.2: thay TODO bằng thiết kế đã cài; sửa tên file `nsga2.py` → `nsgaii.py`; ghi "tối đa K đoạn" và lý do (Trọng tâm review mục 1).
  - 4: bỏ TODO Solomon, thêm đoạn kết quả Solomon.
  - 4.4–4.7: Mục đích / Thiết lập / Kết quả (bảng) / Nhận xét, đúng giọng văn của 4.1–4.3 (số liệu có dấu phẩy thập phân, Wilcoxon, Bonferroni khi kiểm nhiều kịch bản).
- [ ] **Bước 4: Cập nhật `README.md`** (bỏ "(chưa cài)" ở `simulation.py`, `nsgaii.py`; thêm lệnh chạy thí nghiệm 4–7) và `CLAUDE.md` (Kiến trúc: `nsgaii.py`, `simulation.py`; xóa phần "Bàn giao" đã xong).
- [ ] **Bước 5: Whitelist kết quả chính thức trong `.gitignore`** (`!results/exp4_nsgaii/`, `!results/exp5_remote/`, `!results/exp6_multiround/`, `!results/exp7_sensitivity/`, `!results/exp3_solomon/`)
- [ ] **Bước 6: Kiểm tra cuối** — `pytest -q`, `pyright`: PASS / 0 lỗi; ảnh trong Summary hiển thị đúng đường dẫn.
- [ ] **Bước 7: Commit**

```bash
git add notes/Summary.md README.md CLAUDE.md .gitignore results/
git commit -m "Thí nghiệm 4–7 và Solomon: kết quả và tài liệu"
```
