# คู่มือเจาะลึกโปรเจครุ่นพี่ฉบับสมบูรณ์: AI จำแนกประเภทโดรนด้วย LiDAR (Drone Detection TW)

> [!IMPORTANT]
> เอกสารนี้สรุปจากการแกะโค้ด รายงาน และรันสคริปต์ตรวจข้อมูลจริงครบทั้ง **174,513 ไฟล์ (6.5 GB)** จากซิปต้นฉบับของรุ่นพี่ และถูกคัดลอกเก็บไว้ในโปรเจคที่ [PROJECT_HANDOFF_GUIDE_TH.md](file:///home/antigravity/drone_project/PROJECT_HANDOFF_GUIDE_TH.md) ด้วย เพื่อให้นายและ AI ตัวที่เบาลงในรอบถัดไปเปิดอ่านไฟล์เดียวแล้วเข้าใจบริบททั้งหมดทันทีโดยไม่ต้องสแกนไฟล์ใหม่ (ประหยัด Token สูงสุด)

---

## 1. ภาพรวมโปรเจครุ่นพี่: เขาทำอะไรไว้ และค้างอยู่ตรงไหน?

โปรเจคนี้มีชื่อเต็มในระบบของรุ่นพี่ว่า **Drone Detection TW** (ทำส่ง **Professor Lin**) โจทย์คือ **การตรวจจับและจำแนกชนิดของโดรนทางทหาร (Counter-UAS) ด้วยเซ็นเซอร์ 3D Solid-State LiDAR รุ่น Livox Avia** ที่ระยะ **10–200 เมตร** (ข้อมูลทั้งหมดเป็น **Simulation** ยังไม่เคยต่อเครื่อง Livox Avia จริง)

### ไทม์ไลน์การพัฒนางานของรุ่นพี่ (4 ช่วงเวลา)

```mermaid
flowchart LR
    P1["มิ.ย. 2026: Phase 2 (7 Drones)"] --> P2["ก.ค. 2026: Verified Protocol (5,150 Records)"]
    P2 --> P3["ส.ค.–ธ.ค. 2026: ขยายสเกลสู่ 52 และ 71 Drones"]
    P3 --> P4["ก.ย. 2026: Unity Multi-Scan & Moving Target"]
```

1. **เฟสบุกเบิก (มิ.ย. 2026 — `phase2_outputs`)**:
   - จำลองโดรนหลัก **7 รุ่น** (`Anafi USA`, `Indago 3`, `Pegasus Mini`, `KARGU`, `DroneHunter`, `Coyote Block 3NK`, `MQ-9B SkyGuardian`) ใน ROS2/Gazebo
   - **ความพยายามทำ Classifier ครั้งเดียวของรุ่นพี่** ([phase2_clean_dbscan_classifier_report_5d1c0ee41b.md](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/Info/5d/phase2_clean_dbscan_classifier_report_5d1c0ee41b.md)): ใช้ DBSCAN + Shape Features พื้นฐาน ผลคือ **โดรนขนาดเล็ก 5 รุ่นจำแนกถูกแค่ระยะ 5–10 เมตร เกิน 10 เมตรพังทั้งหมด** (DroneHunter ได้ 30 ม., มีแค่โดรนยักษ์ MQ-9B ที่ได้ 150 ม. แต่ที่ระยะ 1 ม. กลับทายผิดเพราะโดรนล้นมุมกล้อง!)
2. **เฟสจัดระเบียบความแม่นยำ (ก.ค. 2026 — `drone-detection-tw-verified-release-v1`)**:
   - รุ่นพี่พบว่างานเฟสแรกมีปัญหาเรื่องสเกลโมเดล 3D และเฟรมค้าง จึงตั้ง **กฎเหล็ก 22 ข้อ** ([DATA_COLLECTION_PROTOCOL.md](file:///home/antigravity/drone_project/senior/Anonymous-main/drone-detection-tw-verified-release-v1/docs/DATA_COLLECTION_PROTOCOL.md)) เก็บข้อมูลใหม่แบบ Fresh-Frame ได้ **5,150 records** และ **ระงับการเคลมความแม่นยำ AI ชั่วคราว** (นิยามคำว่า `Classification-ready` แค่ว่าเก็บจุดได้ $\ge 5$ จุด ไม่ใช่ความแม่นยำโมเดล)
   - สร้างโมดูลจำลองฟิสิกส์ของ Livox Avia แบบละเอียดมาก 48 สูตร ในโฟลเดอร์ `Gazebo based/` ([drone_lidar_formulas.md](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Formula/drone_lidar_formulas.md))
3. **เฟสทดลองรวมหลายเฟรมตอนโดรนบิน (ก.ย. 2026 — `UnitySimulate/LivoxDronePointCounter`)**:
   - ย้ายมาจำลองใน **Unity** ([MultiScanIntegrator.cs](file:///home/antigravity/drone_project/senior/Anonymous-main/UnitySimulate/LivoxDronePointCounter/Assets/Scripts/MultiScanIntegrator.cs)) ทดลองเอาเฟรม LiDAR มารวมกัน 1, 2, 5, 10, 20, 50 สแกน กับโดรนที่กำลังขยับ (`0.25 m/s` และ `0.50 m/s`)
   - **จุดที่รุ่นพี่ทำค้างไว้**: รุ่นพี่เอาพิกัดโลกมารวมกันดื้อๆ โดยไม่ชดเชยความเร็วโดรน (No Motion Deskewing) พอรวม 50 เฟรมที่ความเร็ว `0.50 m/s` ค่าความคลาดเคลื่อนจุดศูนย์กลาง (`centroid_error_m`) พุ่งจาก **0.12 เมตร -> 1.21 เมตร** (กลุ่มจุดโดรนยืดเป็นเส้นยาวจนรูปทรงเพี้ยน)
4. **เฟสสร้าง Dataset ใหญ่สำหรับทำ AI ต่อ (ส.ค. และ ธ.ค. 2026 — `Data/Drone/XYZ/Drone_Dataset_71`)**:
   - รุ่นพี่สร้างชุดข้อมูลจำลองขนาดใหญ่ **71 รุ่นโดรน × 1,400 เฟรม = 99,400 เฟรม (5.57 GB)** เสร็จเมื่อวันที่ 8 ธ.ค. 2026 **แต่ยังไม่ได้สร้าง/เทรนโมเดล AI จำแนกบนชุดข้อมูลนี้เลย!** นี่คือจุดส่งไม้ต่อให้นายเต็มๆ

---

## 2. แผนที่โครงสร้างไฟล์ในเครื่อง & เรื่องสำคัญของ Git LFS

ไฟล์ซิป `senior.zip` (1.29 GB) ถูกแตกไว้เรียบร้อยที่ `/home/antigravity/drone_project/senior/Anonymous-main/` (ขนาดจริง **6.5 GB / 174,513 ไฟล์** ครบ 100% ตาม Manifest — ส่วนโฟลเดอร์แรกใน Drive มีแค่ 404 MB และไม่มี `Drone_Dataset_71` เราแยกเก็บเป็น `drive_partial_copy_DO_NOT_USE` เพื่อไม่ให้สับสน)

| พาธโฟลเดอร์ใน `senior/Anonymous-main/` | ขนาด / จำนวนไฟล์ | ข้างในคืออะไร และสำคัญแค่ไหน? |
|---|---|---|
| `Data/Drone/XYZ/Drone_Dataset_71/` | **5.57 GB** (100,110 ไฟล์ CSV) | **ขุมทรัพย์หลักสำหรับเทรน AI!** ข้อมูล LiDAR โดรน 71 รุ่น × 1,400 เฟรม = **99,400 เฟรม** ครบ 20 ระยะ, 5 มุม yaw, 7 สภาพอากาศ พร้อมพิกัดทุกจุด + intensity + ชิ้นส่วนโดรน + รูปทรงอ้างอิง 3D |
| `Data/Drone/XYZ/00..ff/` | ~65 MB (32,904 ไฟล์ `.xyz`) | ชุดข้อมูล **52,000 Separate XYZ Samples** (52 รุ่น × 1,000 ตัวอย่าง: มีไฟล์ที่มีจุดจริง 31,340 ไฟล์ + ศูนย์จุด 20,660 รายการตาม [sample_manifest_a92526a55d.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/a9/sample_manifest_a92526a55d.csv)) |
| `Gazebo based/` | 23 ไฟล์ `.py` + สูตร `.md` + `.csv` | โค้ดฟิสิกส์ `avialib` ([sensor.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Yaw/sensor.py), [airframe.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Yaw/airframe.py), [radiometry.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Yaw/radiometry.py), [simulate.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Yaw/simulate.py)) และสคริปต์สกัดฟีเจอร์ ([pca_shape_features.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Codes/pca_shape_features.py), [feature_vector_builder.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Codes/feature_vector_builder.py)) — **เทสต์รันผ่านปกติ** |
| `UnitySimulate/LivoxDronePointCounter/` | 56 ไฟล์ `.cs` + ผล `.csv` | โปรเจค Unity จำลองแพทเทิร์นสแกนดอกกุหลาบ (Risley Prism) ของ Livox Avia และการรวมหลายสแกนตอนโดรนเคลื่อนที่ |
| `drone-detection-tw-verified-release-v1/` | เอกสารกฎ + CSV 5,150 แถว | ตารางหลักฐาน 5,150 การทดลองใน Gazebo และกฎควบคุมคุณภาพข้อมูล 22 ข้อ |
| `Data/Drone/Info/` & `PointForm/` | ~4,600 `.md`, ~2,800 `.txt`, ~1,065 `.csv` | คลังรายงานความก้าวหน้าทุกสัปดาห์, ผล Classifier 7 รุ่นตัวแรก, JSON ต้นฉบับของไฟล์ Excel ([workbook_source_d6450252e9.json](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/d6/workbook_source_d6450252e9.json)) |

> [!WARNING]
> **ข้อเท็จจริงเรื่อง Git LFS ที่ต้องรู้:** ซิปนี้เกิดจากการกด `Download ZIP` จาก GitHub Repo ที่เปิดใช้ Git LFS ([.gitattributes](file:///home/antigravity/drone_project/senior/Anonymous-main/.gitattributes)) ทำให้ไฟล์ไบนารีพวก `.pcd`, `.stl`, `.ply`, `.png`, `.pdf`, `.docx`, `.xlsx` (รวม 27,521 ไฟล์) ข้างในเป็นแค่ข้อความชี้ตำแหน่ง `version https://git-lfs.github.com/spec/v1` ขนาด 130 ไบต์ **เปิดอ่านตรงๆ ไม่ได้**
> **แต่ไม่ต้องกังวล:** ข้อมูลจุด 3 มิติทั้งหมดและตารางสรุปสำคัญอยู่ในไฟล์ **`.csv` (101,352 ไฟล์), `.xyz` (32,904 ไฟล์), `.json`, `.md`, `.py`, `.cs`** ซึ่งเป็นไฟล์เนื้อจริงครบ 100% พร้อมเทรน AI ได้ทันที! (ถ้ารุ่นพี่มีสิทธิ์เข้า GitHub Repo เดิมแล้วรัน `git lfs pull` ก็จะได้ไฟล์รูป `.png`/`.stl`/`.pdf` กลับมาด้วย แต่ไม่จำเป็นสำหรับการพัฒนา AI)

---

## 3. เจาะลึกชุดข้อมูลหลัก `Drone_Dataset_71` (สิ่งที่เราจะใช้ปั้น AI)

อ่านรายละเอียดต้นฉบับของรุ่นพี่ได้ที่ [README.md](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71/README.md) โครงสร้างข้อมูลออกแบบไว้เป็นระบบมาก:

- **จำนวนคลาส 3 ระดับ (Hierarchical Labels)**:
  1. `class_group` (**2 กลุ่มใหญ่**): `FIXED_WING` (51 รุ่น) vs `ROTORCRAFT` (20 รุ่น)
  2. `airframe_category` (**18 ตระกูลโครงสร้าง**): เช่น `MULTIROTOR_QUAD` (13), `SMALL_FIXED_WING` (9), `JET_UCAV` (6), `MALE_FIXED_WING` (5), `JET_FIXED_WING` (5), `VTOL_QUADPLANE` (4), `TUBE_LAUNCHED_FIXED_WING` (4), `TWIN_BOOM_FIXED_WING` (4), `MULTIROTOR_HEXA` (3), `FLYING_WING_UCAV` (3), `UNMANNED_HELICOPTER` (3) ฯลฯ
  3. `drone_id` (**71 รุ่นโดรนเฉพาะเจาะจง**): ตั้งแต่โดรนจิ๋ว `Micro UAS` / `Anafi USA` (กว้าง ~33 ซม.) ไปจนถึงโดรนยักษ์ `RQ-4 Global Hawk` / `MQ-9B`
- **เงื่อนไขการจำลองต่อโดรน 1 รุ่น (1,400 เฟรม)**:
  - **ระยะทาง (`distance_m`)**: `10, 20, 30, ..., 200` เมตร (20 ระยะ)
  - **มุมหัน (`yaw_deg`)**: `0°, 45°, 90°, 135°, 180°` (5 มุม; `0°` คือหัวโดรนหันออกจากเซ็นเซอร์, `90°` คือหันด้านข้างซึ่งมักเห็นพื้นที่มากสุด)
  - **สภาพแวดล้อม (`environment`)**: `clear_day`, `clear_night`, `overcast`, `light_rain`, `heavy_rain`, `fog`, `snow` (7 สภาพอากาศ)
  - **รอบซ้ำ (`repeat`)**: `1, 2` (สุ่มตำแหน่งขยับเล็กน้อยและสุ่มสัญญาณรบกวน LiDAR ต่างกัน)
- **ข้อมูลระดับจุดในแต่ละเฟรม (`frames/*.csv`)**:
  - คอลัมน์ที่ใช้งานจริงได้ (Realistic Sensor Inputs): `x_m, y_m, z_m, intensity, range_m, azimuth_deg, elevation_deg`
  - คอลัมน์เฉลยจากการจำลอง (Ground-truth Simulation Metadata — **ใช้ตรวจผลหรือเทรนตัวกรอง Noise ได้ แต่ห้ามส่งเป็น Input ตอนวัดผลจำแนกโดรน!**): `label` (`target` = จุดบนตัวโดรน, `clutter` = เม็ดฝน/หมอก/หิมะ/noise), `strict_roi` (`0`/`1`), `part` (`body`, `arm`, `motor`, `rotor`, `wing`, `fuselage`, `gear` ฯลฯ)

### สถิติความหนาแน่นจุดตามระยะทาง (จาก 99,400 เฟรมทั้งหมด)

| ระยะทาง | สัดส่วนเฟรมที่มีจุดโดรน $\ge 5$ จุด | สัดส่วนเฟรมที่มีจุดโดรน $\ge 32$ จุด | ค่ามัธยฐานจำนวนจุดโดรน (`median n_target`) | ความยากในการจำแนกจากเฟรมเดียว |
|---:|---:|---:|---:|---|
| **10 m** | 100.0% | 97.8% | 440 จุด | ง่าย-ปานกลาง (เห็นทรงชิ้นส่วนชัด) |
| **30 m** | 98.0% | 73.6% | 107 จุด | ปานกลาง (โดรนเล็กเริ่มเหลือ 5–15 จุด) |
| **50 m** | 87.3% | 53.1% | 39 จุด | ท้าทาย (โดรนเล็กต้องพึ่ง Multi-frame หรือฟีเจอร์ฟิสิกส์) |
| **100 m** | 67.8% | 36.2% | 12 จุด | ยาก (แยกตระกูล/ขนาดได้ดี แต่แยกรุ่นย่อยที่ขนาดเท่ากันยาก) |
| **150 m** | 49.6% | 27.6% | 4 จุด | ขีดจำกัดฟิสิกส์ (24.3% ของเฟรมไม่เจอจุดโดรนเลย) |
| **200 m** | 32.1% | 15.8% | 1 จุด | 45.2% เป็นศูนย์จุด (เห็นเฉพาะโดรนปีกตรึงขนาดใหญ่) |

---

## 4. "5 กับดักอันตราย" ที่เราตรวจพบ (ต้องระวังตอนทำโปรเจคและตอนตอบคำถามอาจารย์!)

### กับดักที่ 1: บั๊กปนเปื้อนจุดขยะ (Clutter Corruption Bug) ใน `frame_index_features.csv`
เราตรวจพิสูจน์จากข้อมูลดิบแล้วพบว่า ตารางฟีเจอร์สำเร็จรูป `frame_index_features.csv` ที่รุ่นพี่คำนวณทิ้งไว้ **เอาพิกัดของจุด `clutter` (เม็ดฝน/หมอก/หิมะ/noise ที่กระเด็นอยู่คนละที่กับโดรน) มารวมคำนวณขนาดกล่อง (`extent_x/y/z`) และค่า PCA (`eig1/2/3`, `linearity`, `planarity`) ด้วยตรงๆ โดยไม่ผ่าน DBSCAN ตัด Noise ก่อน!**
- **ตัวอย่างหลักฐานจริง** ([anafi_usa_d010m_yaw000_clear_day_r1.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71/01_anafi_usa/frames/anafi_usa_d010m_yaw000_clear_day_r1.csv)): โดรน Anafi USA ตัวจริงในเฟรมนั้นมีขนาดแค่ `0.19 × 0.32 × 0.27 เมตร` แต่มีจุด Noise หลุดมาแค่ 2 จุด ทำให้ฟีเจอร์ในตารางรุ่นพี่เพี้ยนเป็นขนาด **`1.08 × 0.63 × 2.24 เมตร`** (ใหญ่ขึ้นเกือบ 10 เท่า!)
- **ผลกระทบที่เราเทสต์สดด้วย Random Forest**: ถ้าเอาฟีเจอร์ดิบของรุ่นพี่ไปเทรนในวันอากาศดี แล้วทดสอบตอนฝนตกหนัก/หมอก/หิมะ ความแม่นยำจำแนก 71 รุ่น **ร่วงกราวรูดจาก 57.9% เหลือเพียง 10.9%!**
- **วิธีแก้ที่จะเป็นผลงานชิ้นโบแดงของนาย**: เขียนโมดูล **Distance-Adaptive Spatial Clustering (DBSCAN / HDBSCAN + Statistical Outlier Removal)** กรองจุด `clutter` ออกจากพิกัดดิบ `(x_m, y_m, z_m, intensity)` ก่อนสกัดฟีเจอร์หรือส่งเข้า Deep Learning!

### กับดักที่ 2: ความน่าเชื่อถือของรูปทรงโดรน 71 รุ่นไม่เท่ากัน (`geometry_basis`)
ใน 71 รุ่น ไม่ได้มาจาก CAD แท้ทั้งหมด รุ่นพี่ระบุไว้ชัดเจนใน `drone_specification.csv`:
- **กลุ่มความน่าเชื่อถือสูง (Anchor 10 รุ่น)**: `ANCHOR_GAZEBO_MESH` (7 รุ่นหลัก) + `ANCHOR_UNITY_SURROGATE` (3 รุ่นตระกูล WeFone WF20/31/40)
- **กลุ่มสเปกจริงจากสาธารณะ (19 รุ่น)**: `PUBLIC_SPEC_APPROX`
- **กลุ่มประมาณการ/จำลองแทน (42 รุ่น)**: `ESTIMATED_LOW_CONFIDENCE` (29 รุ่น), `PLACEHOLDER_ASSUMED` (12 รุ่น), และ `ALIAS_GEOMETRY` (1 รุ่น คือ `63_mq9b_seaguardian` ที่ใช้โมเดลเดียวกับ `06_mq9b` ต่างกันแค่สเกล/พารามิเตอร์)
- **ข้อควรระวังตอนวัดผล**: เราควรรายงานผลแยกเป็น **3 Benchmark Tiers** (Tier-1: 10 Anchor Drones, Tier-2: 29 Verified-Spec Drones, Tier-3: Full 70/71 Fleet โดยระวังคู่ `MQ-9B SkyGuardian` vs `SeaGuardian`) อาจารย์จะชมมากว่าเราเข้าใจคุณภาพข้อมูลลึกจริง!

### กับดักที่ 3: Data Leakage จากการแบ่ง Train / Test ผิดวิธี
- ในแต่ละเงื่อนไข `(drone, distance, yaw, weather)` จะมี `repeat=1` และ `repeat=2`
- **ห้าม** สุ่ม `train_test_split` แบบคละรวมทุกแถวมั่วๆ โดยไม่ดูกลุ่ม และนอกจากวัดผลแบบ `Repeat-1 (Train) -> Repeat-2 (Test)` แล้ว ต้องมีการทดสอบความเก่งจริงแบบ **Unseen Weather** (เช่น เทรนอากาศปกติ/ฝนเบา ไปเทสต์หมอก/หิมะ), **Unseen Yaw / Continuous Yaw Rotation**, และ **Unseen Intermediate Distances** ด้วย

### กับดักที่ 4: กฎฟิสิกส์ของระยะทาง ($N \propto A_\perp / R^2$) และมุมเงย (Elevation)
- ตามสมการฟิสิกส์ใน [simulate.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Yaw/simulate.py) จำนวนจุดลดลงตามกำลังสองของระยะทาง ($1/R^2$) ถ้าส่งแค่ `n_points` ดิบๆ ให้ AI โดยไม่คำนวณ **Range-Normalized Point Return** ($\hat{N} = N \cdot (R / R_{\text{ref}})^2$) โมเดลจะสับสนระหว่าง *"โดรนลำใหญ่ที่อยู่ไกล 100 ม."* กับ *"โดรนลำเล็กที่อยู่ใกล้ 15 ม."*!
- ที่ระยะไกลเมื่อเหลือแค่ 3–5 จุด การบังคับให้โมเดลฟันธง 1 ใน 71 รุ่นมีโอกาสเดามั่วสูงมาก ต้องใช้ **Hierarchical Prediction + Confidence Threshold** (ถ้าจุดน้อยหรือความมั่นใจต่ำ ให้ตอบระดับ `Class Group` หรือ `Airframe Category` + Top-3 Candidates แทน)

### กับดักที่ 5: กฎเหล็กของอาจารย์ (Simulation Honesty Rules R01–R22)
- ห้ามเขียนในสไลด์หรือเล่มรายงานว่าผลนี้คือความแม่นยำจากเครื่อง Livox Avia จริง ต้องระบุเสมอว่าเป็น **Physics-Calibrated LiDAR Simulation** และต้องแยกตารางผลลัพธ์ของ **Single-Frame** ออกจาก **Multi-Frame Accumulation** อย่างชัดเจน (ตามกฎ R05 ของรุ่นพี่)

---

## 5. แนวทางพัฒนาต่อยอดให้ AI เก่งขึ้น (เลือกผสมเป็น Pipeline ครบเครื่องได้เลย)

เราจัดลำดับจาก **"เห็นผลไว รันบน CPU ได้เลย"** ไปจนถึง **"Deep Learning 3D + Multi-Frame ขั้นสูง"** ดังนี้:

```mermaid
flowchart TD
    RAW["Raw LiDAR Frame (x, y, z, intensity)"] --> STEP1["ขั้นที่ 1: Clutter Denoising (Distance-Adaptive DBSCAN / Classifier)"]
    STEP1 --> STEP2A["สาย A: Physics-Informed Tabular AI (LightGBM / CatBoost)"]
    STEP1 --> STEP2B["สาย B: 3D Point-Cloud Deep Learning (PointNet / PointMLP-Lite)"]
    STEP1 --> STEP2C["สาย C: Motion-Deskewed Multi-Frame Accumulation (3-10 Frames)"]
    STEP2A --> STEP3["ขั้นตัดสินใจ: Hierarchical 3-Level Classifier + Top-K Confidence"]
    STEP2B --> STEP3
    STEP2C --> STEP3
```

### แนวทางที่ 1 (ฐานบังคับ — เห็นผลก้าวกระโดดทันที): Clutter Filtering + Physics-Informed Feature AI
- **สิ่งที่ทำ**:
  1. สร้างตัวกรองจุดขยะ **Distance-Adaptive DBSCAN** (ปรับรัศมี $\epsilon(R)$ ตามระยะลำแสงบานของ Livox Avia ไม่ใช้ `eps=1.2` ตายตัวเหมือนของเก่าที่รุ่นพี่ทำค้างไว้ในกฎ R12!) เพื่อแยกกลุ่มจุดโดรนออกจากเม็ดฝน/หมอก/หิมะโดยไม่พึ่งคอลัมน์เฉลย `label`
  2. สกัดฟีเจอร์ชุดใหม่จากกลุ่มจุดที่คลีนแล้ว + ฟีเจอร์ฟิสิกส์ เช่น **Range-Normalized Return ($N \cdot R^2$)**, **Effective Projected Area Estimate**, **Eigenvalue Shape Ratios**, **Reflectivity/Intensity Distribution**, **Aspect-Ratio Profile**
  3. เทรนด้วย **LightGBM / XGBoost / Random Forest** เทียบ Before (ฟีเจอร์ดิบรุ่นพี่: แม่น 10.9% ในพายุฝน/หมอก) vs After (คลีน + ฟีเจอร์ฟิสิกส์)
- **ข้อดี**: รันเทรนและเทสต์ครบ 99,400 เฟรมบนเครื่อง CPU นี้เสร็จในไม่กี่นาที ประหยัดเวลาและได้ตาราง Before/After โชว์อาจารย์ทันที!

### แนวทางที่ 2 (หัวใจ AI 3D ยุคใหม่): Point-Cloud Deep Learning (`PointNet` / `PointMLP-Lite` + Range Conditioning)
- **สิ่งที่ทำ**:
  - สร้างโครงข่ายประสาทเทียมสำหรับกลุ่มจุด 3 มิติโดยตรง (เช่น **Range-Conditioned PointNet / Set Transformer**) รับพิกัดจุดที่ปรับจุดศูนย์กลางแล้ว $(\Delta x, \Delta y, \Delta z, \text{intensity})$ ร่วมกับเวกเตอร์บริบท $(\log R, \log N, \text{extent})$
  - เพิ่ม **3D Physics Data Augmentation**: สุ่มหมุนมุมแกนและเพิ่ม Anisotropic Sensor Noise ตามสูตรฟิสิกส์ F41 ของรุ่นพี่ ([radiometry.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Yaw/radiometry.py)) + Random Point Dropout ให้โมเดลทนต่อจุดแหว่ง
- **ข้อดี**: โมเดลเรียนรู้รูปทรง 3 มิติละเอียด (เช่น ปีกสามเหลี่ยม Delta, หาง V-tail, แขน 4 vs 6 แขน) ที่ฟีเจอร์กล่องสี่เหลี่ยมหรือ PCA ธรรมดามองไม่เห็น (เทรนโมเดลขนาดกะทัดรัดบน CPU สำหรับ 10–29 รุ่นได้ หรือส่งสคริปต์ `.ipynb` ไปรันเต็ม 71 รุ่นบน Google Colab GPU ฟรีใน 10–15 นาที)

### แนวทางที่ 3 (แก้โจทย์ค้างคาของรุ่นพี่ใน Unity/Gazebo): Multi-Frame Motion-Deskewed Classification
- **สิ่งที่ทำ**:
  - ต่อยอดจากจุดที่รุ่นพี่ทำค้างใน Unity ([MultiScanIntegrator.cs](file:///home/antigravity/drone_project/senior/Anonymous-main/UnitySimulate/LivoxDronePointCounter/Assets/Scripts/MultiScanIntegrator.cs)): สร้างอัลกอริทึม **Kalman Tracker + Centroid Motion Deskewing** นำเฟรมต่อเนื่อง $K \in \{1, 3, 5, 10\}$ เฟรมของโดรนที่กำลังเคลื่อนที่มารวมจุดโดยดึงกลับเข้าศูนย์กลางเดียวกัน (แก้ปัญหาจุดยืด 1.2 เมตรของรุ่นพี่!)
  - วัดผลเปรียบเทียบว่าเมื่อรวม 5–10 เฟรมแบบชดเชยความเร็วแล้ว **ระยะจำแนกโดรนขนาดเล็กพุ่งไกลขึ้นจาก 10 เมตร เป็นกี่เมตร (เช่น 40–70 เมตร)**!

### แนวทางที่ 4 (ยกระดับการใช้งานจริง & ทำหน้า Demo สอบโปรเจค): Hierarchical 3-Level AI + Interactive Demo
- **สิ่งที่ทำ**:
  - ออกแบบ AI ให้ทำนายแบบลำดับชั้น **Coarse-to-Fine**:
    - **Level 1**: `Rotorcraft` vs `Fixed-Wing` (แม่นยำ >93% แม้ระยะไกล)
    - **Level 2**: `18 Airframe Categories` (เช่น Quadcopter, Flying-Wing UCAV, VTOL Quadplane)
    - **Level 3**: `71 Specific Drone Models` พร้อมคะแนนความมั่นใจ **Top-3 + Uncertainty Rejection** (ถ้าจุดน้อยเกินเกณฑ์ จะแจ้งเตือนว่า *"ระบุตระกูลได้ว่าเป็น Multirotor Quad แต่จุดไม่พอฟันธงรุ่นย่อย"* แทนการทายผิดมั่วๆ)
  - สร้างหน้า **Interactive Web Dashboard** สำหรับอัปโหลดไฟล์ `.csv`/`.xyz` หมุนดูภาพ 3D Point Cloud (แสดงจุดที่ AI ตัด Noise ออกเป็นสีเทา จุดตัวโดรนเป็นสีสว่าง) พร้อมกราฟความแม่นยำเทียบของเดิมของรุ่นพี่ไว้เปิดโชว์อาจารย์สดๆ!

---

## 6. โครงสร้างการทำงานต่อแบบประหยัด Token & คำสั่งพื้นฐาน

เพื่อให้ทำงานต่อได้ลื่นที่สุดแม้สลับไปใช้โมเดล AI ตัวเล็ก/ประหยัด Token:
1. **โฟลเดอร์โค้ดใหม่ของเราควรแยกสะอาดไว้ที่**: `/home/antigravity/drone_project/ai_classifier/` (โดยอ่านข้อมูลจาก `/home/antigravity/drone_project/senior/Anonymous-main/` แบบ Read-only ไม่ไปแก้ไฟล์ต้นฉบับรุ่นพี่เลย)
2. **เวลาสั่ง AI ตัวเล็กในรอบถัดไป** แค่พิมพ์บอกสั้นๆ ว่า:
   - *"อ่านไฟล์ `/home/antigravity/drone_project/PROJECT_HANDOFF_GUIDE_TH.md` ก่อน แล้วเริ่มทำ [แนวทางที่เลือก] ในโฟลเดอร์ `/home/antigravity/drone_project/ai_classifier/` พร้อมอธิบายทีละขั้น"*
3. **คำสั่งเช็คสภาพแวดล้อมและรันโค้ดฟิสิกส์เดิมของรุ่นพี่**:
   ```bash
   # เช็คข้อมูล 71 โดรน (99,400 เฟรม)
   ls /home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71/

   # รันชุดทดสอบฟิสิกส์ 47 ข้อของรุ่นพี่ (ต้องตั้งชื่อแพ็กเกจเป็น avialib)
   python3 -m pip install -q pytest
   PYTHONPATH="/home/antigravity/drone_project/senior/Anonymous-main/Gazebo based" \
     python3 -c "import sys, importlib.util; s=importlib.util.spec_from_file_location('avialib','/home/antigravity/drone_project/senior/Anonymous-main/Gazebo based/Yaw/__init__.py',submodule_search_locations=['/home/antigravity/drone_project/senior/Anonymous-main/Gazebo based/Yaw']); m=importlib.util.module_from_spec(s); sys.modules['avialib']=m; s.loader.exec_module(m); import pytest; sys.exit(pytest.main(['/home/antigravity/drone_project/senior/Anonymous-main/Gazebo based/Yaw/test_physics.py','-v']))"
   ```
