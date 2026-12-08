# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

Đồ án IT4906 (Tính toán tiến hóa): nhiều UAV thu thập dữ liệu có mã hóa ABE từ các nút IoT. Bài toán một vòng có mục tiêu phân cấp: tối thiểu số UAV $K$, rồi với $K$ đó tối thiểu AoI trung bình $\overline{X}$.

## Lệnh

Venv nằm ở `~/.venvs/uav` (ngoài `/mnt/d` cho nhanh). Gọi thẳng binary trong venv; không dùng `uv run` vì nó tạo `.venv/` lạc trong repo.

```bash
~/.venvs/uav/bin/pytest                                   # toàn bộ test
~/.venvs/uav/bin/pytest tests/test_split.py::test_aoi_split_matches_brute_force
~/.venvs/uav/bin/pyright                                  # strict, cấu hình ở pyproject.toml
~/.venvs/uav/bin/python experiments/exp1_split.py --quick # chạy thử thí nghiệm 1
~/.venvs/uav/bin/python experiments/exp2_mip.py --quick   # chạy thử thí nghiệm 2
~/.venvs/uav/bin/python experiments/bench_split.py        # đo thời gian các phép chia
```

- Trên Windows: venv `~/.venvs/uav/Scripts/`, gọi `pyright --pythonpath <venv>/Scripts/python.exe` (chạy trần dùng sai interpreter) và đặt `PYTHONUTF8=1` khi chạy script.
- Pyright chạy `strict` trên `src`, `tests`, `experiments`. Hook PostToolUse (`.claude/hooks/pyright_strict.py`) kiểm tra file `.py` sau mỗi Edit/Write; sửa file bằng shell thì tự chạy `pyright` trước khi báo xong.
- DEAP không có type hint: stub tự viết ở `typings/deap/`. Thiếu kiểu thì bổ sung stub, không rải `# type: ignore`.
- Script thí nghiệm ghi nối từng instance vào `results/<exp>/runs.csv` ngay khi xong; chạy lại cùng lệnh (cùng `--ngen`) thì chỉ chạy các instance còn thiếu. `--ms`, `--methods`, `--configs` (exp1) dùng để chia thí nghiệm thành nhiều job. Git chỉ giữ kết quả chính thức mà Summary dùng (`results/exp1_target/`, `exp2_target/`, `exp3_aco/`), trừ `convergence.csv` (quá lớn).

## Kiến trúc

Luồng giải bài toán một vòng:

```
instance.make_instance(M, tau, seed)      vị trí nút + kích thước gói + ma trận khoảng cách
  → ga.run_ga(inst, split, seed, objective)
      cá thể = hoán vị 0..n-1 (nút IoT = gen + 1, nút 0 là trạm)
      → split.SPLITS[split](inst, perm)   cắt hoán vị thành các lộ trình 0 → … → 0
      → evaluate.evaluate_routes          Result(aoi=X̄, K, t_end, energies)
mip.solve_mip(inst, K)                    lời giải chính xác với K cố định (HiGHS qua scipy.milp)
nsgaii.run_nsga2(inst, seed)              mặt Pareto (K, X̄): cá thể = hoán vị + gen k (số UAV tối đa)
simulation.simulate_energy(...)           nhiều vòng: năng lượng IoT (11'), lọc nút (17f); round_instance
```

- `model.py` chứa các công thức (năng lượng, tốc độ truyền, AoI); `params.py` là tham số mô phỏng, mọi giá trị đã đổi sang SI.
- `split.py`: ba phép chia sinh lộ trình (`SPLITS`) dùng chung một tiêu chí khả thi (năng lượng cả lộ trình ≤ pin UAV). `greedy` nhồi đầy pin từng UAV; `balanced` và `aoi` giữ $K^*$ (số UAV ít nhất của hoán vị) rồi quy hoạch động trên ma trận đoạn `E[i, j]`, `D`, `S` (năng lượng / thời gian của đoạn hoán vị $i+1..j$). `aoi` là đóng góp chính của đồ án. `min_excess` là phép chia thứ tư, cắt thành đúng K̄ đoạn cho phép vượt pin, để tính fitness `V_K̄`; `min_excess_split` trả về các đoạn đó, chỉ dùng cho local search của ACO.
- `ga.py`, ba `objective` (fitness DEAP so sánh theo thứ tự từ điển):
  - `target` (phương pháp đề xuất, gọi là "GA"): mức K̄ (số UAV tối đa đang xét) giảm dần, fitness `(V_K̄, K*, X̄)` với `V_K̄ = split.min_excess` là phần vượt pin khi ép vào K̄ UAV. Không cá thể nào đạt mức K̄ sau `g_stall` thế hệ thì quay về mức K đã đạt với quần thể đã lưu.
  - `lex` (đối chứng, gọi là "GA ngây thơ"): fitness `(K*, X̄)`.
  - `aoi` (đối chứng, gọi là "GA chỉ X̄"; exp1 ghép với phép chia tham lam, cấu hình `paper`): fitness chỉ có X̄.
- `creator.create(...)` của DEAP chạy ở mức module trong `ga.py`, nên các lớp `creator.*` là toàn cục trong tiến trình.
- MIP phân cấp (exp2): giải `solve_mip` với K = 1, 2, … đến K đầu tiên khả thi. Test đối chiếu MIP, `aoi_split`, `balanced_split`, `min_excess` với vét cạn trên bài nhỏ.
- `aco.py` (`run_aco`, MMAS, trả về giống `run_ga`, thêm `time_limit` để chạy cùng thời gian với GA): kiến dựng hoán vị từ trạm (khởi đầu từ `nn.nearest_neighbor`), cắt thành lộ trình (phép chia nếu đạt mức K̄, `min_excess_split` nếu chưa), `local_search_op.local_search` (2-opt, Relocate, Swap; Relocate/Swap đánh giá O(1)), nối lại thành hoán vị rồi tính fitness `(V_K̄, K*, X̄)` như GA. Mức K̄ hạ dần như GA; kẹt thì khôi phục vết mùi, rb, bs đã lưu.
- `aoi_split(inst, perm, K)`: K = None là K* (GA, ACO); K > K* cắt thành *tối đa* K đoạn (cho phép đoạn rỗng trong quy hoạch động), dùng cho NSGA-II. Không ép đúng K vì thêm đoạn có thể làm X̄ tăng.
- `nsgaii.py` (`run_nsga2`, Summary 3.2): `creator.IndividualPareto` mang thuộc tính `k`; giải mã kẹp k vào [K*, K* + k_extra]; mục tiêu (K thực dùng, X̄); `tools.selNSGA2` + `algorithms.eaMuPlusLambda`. Không có vòng hạ K̄ nên có thể hụt K_min.
- `simulation.py`: năng lượng IoT không phụ thuộc lộ trình nên `simulate_energy` chạy mọi vòng không cần bộ giải; exp6 chỉ giải bài toán một vòng ở các vòng báo cáo. `params.P_PROC` lấy từ datasheet (Summary 2.3.2). Với pin IoT 10 kJ không nút nào chết trong 100 vòng.
- `instance.load_solomon`: vị trí nút từ `experiments/solomon-100/In/`, trạm dời về gốc, co giãn về 1000 m.

## Tài liệu và quy ước

- `notes/Summary.md` là đặc tả: mô hình, thuật toán, kết quả thí nghiệm. Docstring và comment trong code trích số phương trình của nó: (1)–(17f) giữ số thứ tự của mô hình gốc (Summary mục 2.6.1), (A.1)–(A.8) và (11') là phần bổ sung. Đổi đánh số trong Summary thì sửa theo cả comment trong code, và ngược lại.
- Tên gọi trong nhãn biểu đồ và tài liệu: "GA" cho `objective="target"`, "GA ngây thơ" cho `objective="lex"`, "GA chỉ X̄" cho `objective="aoi"`. Trích dẫn chỉ đặt `[n]` làm dấu sau ý được trích, không dùng `[n]` như danh từ ("như [1]", "của [1]").
- Thuật ngữ thí nghiệm (Summary mục 4): *instance* là một bài toán một vòng sinh từ seed `1000M + inst_id` (cột `inst_id` trong CSV); *kịch bản* là tổ hợp tham số (M, phương pháp mã hóa), thêm pin ở exp2, mỗi kịch bản gồm nhiều instance; *cấu hình* là biến thể bộ giải (`CONFIGS`: phép chia + objective).
- Code, comment, tài liệu viết bằng tiếng Việt.
- `report/` (báo cáo, slide) và `docs/` (PDF tham khảo) bị `.gitignore`, không commit.

## Chạy thí nghiệm

Mọi thí nghiệm 1–7 và Solomon đã chạy đủ thiết kế, kết quả ở `results/` và đã điền vào Summary 4 (kế hoạch ở `notes/plans/2026-12-07-phan-viec-con-lai.md`). Thí nghiệm 4–7 chạy trên Kaggle (5 job song song, khoảng 6,5 giờ); khi gộp kết quả từ nhiều job thì nối `runs.csv` (và `alive.csv`, `fronts.csv`, `convergence.csv` nếu có) rồi chạy lại script với `--summarize-only`.

- **Chạy thí nghiệm trên Kaggle cho nhanh:** kéo repo `git@github.com:thangdaudau/kaggle-mcp.git` về, cài theo README (`uv tool install --editable .`, `claude mcp add --scope user kaggle-jobs -- ~/.local/bin/kaggle-mcp`, token Kaggle ở `~/.kaggle/access_token`). Kaggle cho tối đa 5 job CPU cùng lúc: chia job bằng `--insts` / `--ms` / `--methods` sao cho thời gian các job gần bằng nhau.
- **Cách đóng gói job** (đã dùng cho exp3–7): thư mục tạm chứa `src/`, các script cần trong `experiments/`, `requirements.txt` chỉ có `deap` (numpy, scipy, matplotlib có sẵn trên Kaggle) và một script vào cho mỗi job. Script vào thêm `src`, `experiments` vào `sys.path`, đặt `sys.argv` (gồm `--out Path.cwd() / "<exp>"` để kết quả nằm trong `/kaggle/working`), rồi gọi `main()` của script thí nghiệm. Job đọc lại từ `KJOB_RESUME_DIR` nếu có, để chạy tiếp khi bị cắt ở giới hạn 12 giờ.
- **Trên Windows**, `kaggle-mcp` dùng `fcntl` (chỉ có trên Unix) để khóa file lưu job: cần thay bằng `msvcrt.locking` trong `store.py` mới chạy được.
