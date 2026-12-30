# Drone LiDAR AI Classification — รุ่นของพี่นาย vs รุ่นของพี่พี-เกน-อชิ-เพิ้ด (v2)

> **MUICT Senior Project · Module 1 (AI Point Cloud Classification)**
> **หมายเหตุสำคัญ:** ตัวเลขทั้งหมดทดสอบบนข้อมูลจำลอง **`SIMULATION` (`Drone_Dataset_71`, 99,400 เฟรม)** — ยังไม่ใช่ผลการทดสอบบนฮาร์ดแวร์ Livox Avia จริง (`Hardware_Validation=NOT_COMPLETED`)

## เปรียบเทียบสถาปัตยกรรม 2 รุ่น
- **รุ่นของพี่นาย (Senior P'Nine Baseline):** ใช้ฟีเจอร์ดิบ 24 ตัวจาก `frame_index_features.csv` (ยังไม่ตัด noise ฝน/หมอก/หิมะ) + `RandomForestClassifier(n_estimators=80, max_depth=18)`
- **รุ่นของพี่พี-เกน-อชิ-เพิ้ด (`P'Pee-Gain-Achi-Pird AI v2`):**
  1. **Denoiser v2c** ([`ai_classifier/denoiser.py`](ai_classifier/denoiser.py)) — Scale-Free Adaptive DBSCAN (`ang_floor` + `core_spacing` จากจุดความเข้มสูง) + Iterative Chaining & Shadowed-Part Merge + Border Rescue + Gentle Intensity-Aware SOR (ไม่ใช้ `label`/`strict_roi`/`part` ตอนทำงานจริง)
  2. **46 Physics-Informed Features** ([`ai_classifier/features.py`](ai_classifier/features.py)) — คงขนาดเมตรจริง + `norm_return_r2` + `iqr_x/y/z` + aspect ratios + intensity profile + Multi-Frame Centroid Motion-Deskewing
  3. **LightGBM v2** ([`ai_classifier/train_and_benchmark.py`](ai_classifier/train_and_benchmark.py)) — `n_estimators=150/160/180, num_leaves=40, max_bin=191, colsample_bytree=0.45/0.55, reg_lambda=2.0` (3 ระดับ: `class_group` → `airframe_category` → `drone_id` + Top-3)

## สรุปผล Benchmark (Simulation · `Drone_Dataset_71`)

| การทดสอบ | รุ่นของพี่นาย (Baseline) | รุ่นพี่พี-เกน-อชิ-เพิ้ด (v2) | ส่วนต่าง |
|---|---:|---:|---:|
| **Denoiser ภาพรวม (99,400 เฟรม)** | ไม่กรอง | Precision `0.9978`, Recall `0.9771`, **F1 `0.9874`**, ตัดขยะ `97.07%` | — |
| **Denoiser `clear_night`** | ไม่กรอง | Precision `1.000`, Recall `0.9761`, **F1 `0.9879`**, Scale `0.996×` | — |
| **Denoiser อากาศเลวร้าย (42,600 เฟรม)** | BBox Err `91.98%` | **F1 `0.9862`**, BBox Err **`1.34%`**, ตัดขยะ `97.13%` | ลด Error `68.6×` |
| **A. `clear_night` (Full 71)** | `65.82%` | **`70.57%`** | **`+4.75 pp`** |
| **A. Standard `r1→r2` Full 71 (`drone_id`)** | `57.1%` (Top-3 `76.0%`) | **`67.0%`** (Top-3 **`82.0%`**) | **`+9.9 pp`** |
| **A. Unique 70 (`drone_id_70`)** | `58.8%` | **`68.8%`** (Top-3 **`82.1%`**) | **`+10.1 pp`** |
| **B. Unseen Weather Full 71 (`drone_id`)** | `10.9%` (Top-3 `24.8%`) | **`33.8%`** (Top-3 **`56.1%`**) | **`+22.9 pp`** (`3.10×`) |
| **B. Unseen Weather T1+2 (29 รุ่น)** | `21.3%` (หมวด `33.9%`) | **`47.9%`** (หมวด **`62.9%`**) | **`+26.5` / `+29.0 pp`** |
| **B-Ref (`clear_day r2`, Full 71)** | `57.9%` | **`69.0%`** | **`+11.1 pp`** |
| **C. Multi-Frame (10 Anchor)** | — | `K=1: 58.2%` → **`K=5: 66.4%`** | **`+8.2 pp`** |
| **12 เคส Demo สด** | `0/12` | **`8/12`** | ชนะชัดเจน |

> **รุ่นของพี่พี-เกน-อชิ-เพิ้ด v2 ชนะครบทั้ง 19 ตัวชี้วัดย่อย (Benchmark A & B) และครบทั้ง 7 สภาพอากาศ**

## โครงสร้างไฟล์ใน Repo นี้
```text
drone-lidar-ai-pgap/
├── ai_classifier/
│   ├── denoiser.py                 # Adaptive DBSCAN v2c + Chaining Merge + SOR
│   ├── features.py                 # 46 Physics Features + Multi-Frame Deskewing
│   ├── extract_dataset.py          # สกัดข้อมูลขนาน 4 คอร์ (99,400 เฟรม)
│   ├── train_and_benchmark.py      # เทรนและเทียบ พี่นาย vs พี่พี-เกน-อชิ-เพิ้ด
│   ├── predict_cli.py              # CLI / API ส่ง JSON ให้โมดูล 3
│   ├── data/
│   │   ├── cleaned_features_99400.csv.gz   # ฟีเจอร์คลีน 99,400 เฟรม (~28.0 MB)
│   │   └── denoiser_metrics.json
│   ├── models/
│   │   └── gap_ai_v1.joblib        # โมเดล Production 3 ระดับ (~27.2 MB)
│   └── results/
│       └── benchmark_results.json
├── AI_COMPARISON_PNINE_VS_PGAP.html # แดชบอร์ดเปรียบเทียบ Interactive (เปิดในเบราว์เซอร์ได้เลย)
├── MODULE1_SLIDES_TH.html           # สไลด์สรุปดาต้าและโครงสร้างโมดูล 1
├── JAN2_PROFESSOR_MEETING_GUIDE_TH.md # คู่มือและขอบเขตงานสำหรับพบอาจารย์โจ๊ก
├── PROJECT_HANDOFF_GUIDE_TH.md      # สรุปงานทั้งหมดของรุ่นพี่
├── requirements.txt
└── README.md
```

*หมายเหตุ: Repo นี้ไม่ได้รวมชุดข้อมูลดิบ `Drone_Dataset_71` (~6.5 GB) ให้โคลนแยกจาก repo ของรุ่นพี่ด้วย `git lfs pull` (ไม่ใช่ `git pull lfs`)*

## Quickstart (วิธีใช้งานบนเครื่องตัวเอง)

### 1. โคลนโปรเจกต์และติดตั้งไลบรารี
```bash
git clone https://github.com/GainnyKrw/drone-lidar-ai-pgap.git
cd drone-lidar-ai-pgap
pip install -r requirements.txt
```

### 2. เปิดดูแดชบอร์ดเปรียบเทียบ & สไลด์
ดับเบิลคลิกเปิดไฟล์ในเบราว์เซอร์ได้เลย (ไม่ต้องรัน server):
- `AI_COMPARISON_PNINE_VS_PGAP.html`
- `MODULE1_SLIDES_TH.html`

### 3. ทดลองทำนายจริงด้วย `predict_cli.py`
```bash
# เฟรมเดียว (Single-Frame)
python3 ai_classifier/predict_cli.py path/to/wf20_d010m_yaw045_heavy_rain_r2.csv

# หลายเฟรม (Multi-Frame Motion-Deskewed)
python3 ai_classifier/predict_cli.py path/to/frame_r1.csv path/to/frame_r2.csv
```

### 4. สกัดฟีเจอร์ / เทรนใหม่ (ต้องมีโฟลเดอร์ `Drone_Dataset_71` ของรุ่นพี่)
ตั้งตัวแปร `DRONE_DATASET_ROOT` ชี้ไปที่ `.../Data/Drone/XYZ/Drone_Dataset_71` บนเครื่องของคุณก่อนรัน:
```bash
# macOS / Linux
export DRONE_DATASET_ROOT="/path/to/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71"

# Windows PowerShell
$env:DRONE_DATASET_ROOT = "C:\path\to\Anonymous-main\Data\Drone\XYZ\Drone_Dataset_71"

# รันสกัดข้อมูลและเทรนใหม่
python3 ai_classifier/extract_dataset.py
python3 ai_classifier/train_and_benchmark.py
```

### 5. เปิดทำต่อด้วย Antigravity CLI (`agy`)
เข้าไปในโฟลเดอร์ที่โคลนลงมาแล้วพิมพ์:
```bash
cd drone-lidar-ai-pgap
agy
```
(คำสั่งช่วยประหยัดเวลา/โควตาใน `agy`: `/compact`, `/model`, `/usage`, `/resume`)
