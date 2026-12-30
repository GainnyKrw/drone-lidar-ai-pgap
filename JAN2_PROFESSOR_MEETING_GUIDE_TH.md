# คู่มือเจาะลึกทุกไฟล์แบบภาษาคน & แผนวางขอบเขตงาน (เตรียมคุยอาจารย์โจ๊ก วันที่ 2 ม.ค.)

> [!IMPORTANT]
> เอกสารนี้เขียนขึ้นจากการแกะ **แชท LINE ของอาจารย์โจ๊ก (MUICT)** ทั้ง 3 รูป ประกบเข้ากับ **ไฟล์จริงทั้ง 174,513 ไฟล์** ของ **พี่นาย (`ChayaNine`)** ในเครื่องนี้ (บันทึกสำเนาไว้ที่ [JAN2_PROFESSOR_MEETING_GUIDE_TH.md](file:///home/antigravity/drone_project/JAN2_PROFESSOR_MEETING_GUIDE_TH.md) ด้วย) อ่านจบเข้าใจทะลุปรุโปร่ง พร้อมคุยกับอาจารย์วันที่ 2 แบบไม่หลงประเด็นแน่นอน

---

## ส่วนที่ 0: ถอดรหัสแชทอาจารย์โจ๊ก ประโยคต่อประโยค (อาจารย์พูดถึงอะไรในไฟล์เรา?)

| ประโยคที่อาจารย์โจ๊กพิมพ์ในแชท | ความหมายภาษาคน & ตรงกับไฟล์ไหนในซิปของเรา |
|---|---|
| *"ตัว github เป็น ดาต้า ที่เจนมาแล้วครับ ไม่ใช่ตัวเจนดาต้า... สามารถเจนเพิ่มได้จาก Ubuntu ใน laptop อีกเครื่อง ที่พี่นายเขาสร้าง Gazebo ไว้ให้แล้ว"* | **ตรงเป๊ะ 100%!** ซิป `Anonymous-main` ที่นายถืออยู่มาจาก GitHub `ChayaNine/Anonymous` ข้างในคือ **ผลลัพธ์ข้อมูล Point Cloud ที่พี่นายยิงจำลองเสร็จแล้ว** ส่วนโค้ด ROS2 + Gazebo ตัวเต็มที่ใช้สั่งยิงข้อมูลสดๆ (`/home/chayanine/px4_ros2_ws/...` ตามที่บันทึกไว้ใน [evidence_inventory_5150.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/drone-detection-tw-verified-release-v1/data/evidence_inventory_5150.csv)) อยู่ใน **โน้ตบุ๊ก Ubuntu ของอาจารย์โจ๊ก** |
| *รูปแคปหน้าจอ GitHub `08_wf20/POINTFORM.md` และภาพจุด 3 มิติของโดรน `wf20` ที่ระยะ 5 เมตร* | อาจารย์เปิดไฟล์ [POINTFORM_INDEX.md](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71/POINTFORM_INDEX.md) -> กดเข้าโดรนเบอร์ 8 รุ่น **WeFone WF20** ([08_wf20/POINTFORM.md](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71/08_wf20/POINTFORM.md)) บนเว็บ GitHub เพื่อโชว์ว่าข้อมูลของพี่นายเปิดหมุนดูกลุ่มจุด 3D ในแต่ละระยะ (5m, 10m..200m) และมุมหัน (Yaw 0°..180°) ได้ยังไง |
| *"งานที่ทำเพิ่มเติม คือ 1. classification models จาก point cloud data"* | **โมดูลที่ 1 (งาน AI จำแนกชนิดโดรน)**: พี่นายเจนข้อมูลกลุ่มจุด 3 มิติไว้เยอะมาก แต่ยังไม่มีโมเดล AI จำแนกที่ใช้งานได้จริง (เคยลองทำแบบง่ายๆ แค่ 7 รุ่นตอนแรกสุดแล้วพังเกินระยะ 10 เมตร) |
| *"2. ปรับปรุง ตัวโดรน ด้วย Unity ที่เอาเข้ามา บินใน Gazebo เพราะเหมือนพี่นายทำแบบคร่าว (boxy shapes ด้วย Unity) based on real physical size"* | **โมดูลที่ 2 (งานอัปเกรดหุ่น 3D โดรน & การบินใน Gazebo)**: พี่นายไม่มีไฟล์ 3D CAD แท้ของโดรนทหารส่วนใหญ่ เลยใช้รูปทรงเรขาคณิตหยาบๆ (**กล่องสี่เหลี่ยม `BOX` + ทรงรี/ทรงกระบอก `ELLIPSOID`/`CYLINDER` = "boxy shapes"**) มาต่อกันเหมือนตัวต่อเลโก้ให้มี **ขนาดกว้าง×ยาว×สูงเท่าของจริง** แล้วเอาไปยิง LiDAR (ดูหลักฐานจริงได้ในหัวข้อ 1.1 ด้านล่าง!) อาจารย์เลยอยากให้ปั้นรูปทรงโดรนให้สมจริงขึ้นแล้วเอาไปบินใน Gazebo |
| *"3 โมดูล โมดูลละคน... มี app UI ในการรันและเก็บข้อมูลตามค่าพารามิเตอร์ที่กำหนดได้"* | **โปรเจคนี้แบ่งสำหรับทีม 3 คน (3 โมดูลชัดเจน)** โดย **โมดูลที่ 3** คือการทำ **App UI** ไว้ตั้งค่าพารามิเตอร์ (เลือกรุ่นโดรน, ระยะห่าง, มุมหัน, ความเร็วบิน, สภาพอากาศ ฯลฯ) เพื่อสั่งรัน Gazebo เก็บข้อมูลอัตโนมัติ (และเชื่อมต่อผลจำแนก AI) ไม่ต้องพิมพ์คำสั่ง Terminal ยาวๆ เองแบบตอนพี่นายทำ |

---

## ส่วนที่ 1.1: ผ่าเนื้อหาทุกโฟลเดอร์และทุกไฟล์แบบ "ภาษาคน + ตัวอย่างจริง"

เมื่อแตกซิปออกมาที่ `/home/antigravity/drone_project/senior/Anonymous-main/` จะเจอ **5 โฟลเดอร์หลัก** เราไล่เปิดดูข้างในทีละห้องแบบเข้าใจง่ายสุดๆ ดังนี้:

```mermaid
flowchart TD
    ROOT["Anonymous-main (6.5 GB / 174,513 ไฟล์)"] --> F1["1. Data/Drone/ (คลังข้อมูล Point Cloud + หุ่น 3D + รายงานทั้งหมด)"]
    ROOT --> F2["2. Gazebo based/ (โค้ด Python คำนวณฟิสิกส์ลำแสง LiDAR + สูตร 48 ข้อ)"]
    ROOT --> F3["3. UnitySimulate/ (โปรเจค Unity ทดลองยิง LiDAR ใส่โดรนขยับ & รวมหลายเฟรม)"]
    ROOT --> F4["4. drone-detection-tw-verified-release-v1/ (ชุดข้อมูลอ้างอิง Gazebo 5,150 แถว + กฎ 22 ข้อ)"]
    ROOT --> F5["5. Unity based/ (โฟลเดอร์เปล่าจองพื้นที่)"]
```

---

### ห้องที่ 1: `Data/Drone/` — คลังข้อมูลทั้งหมดของพี่นาย (ใหญ่สุด 6.1 GB)

ข้างในแบ่งเป็น **4 ห้องย่อย** (`XYZ`, `Model`, `PointForm`, `Info`):

#### 1A. `Data/Drone/XYZ/Drone_Dataset_71/` (ขุมทรัพย์หลัก 5.57 GB — ข้อมูลโดรน 71 รุ่น)
- **ภาษาคนมันคืออะไร?**
  มันคือ **ชุดข้อมูลจำลองการยิงเลเซอร์ LiDAR (รุ่น Livox Avia) ใส่โดรน 71 ชนิด** โดยสมมติว่าเซ็นเซอร์ตั้งอยู่ที่จุด `(0, 0, 0)` แล้วยิงลำแสงเลเซอร์ออกไปข้างหน้า (แกน `X` คือระยะห่างไปข้างหน้า, แกน `Y` คือซ้าย-ขวา, แกน `Z` คือสูง-ต่ำ)
  พี่นายจำลองโดรนครบ **71 รุ่น** (เบอร์ `01_anafi_usa` ถึง `71_w12`) รุ่นละ **1,400 สถานการณ์** (20 ระยะทาง `10..200 เมตร` × 5 มุมหัน `0°, 45°, 90°, 135°, 180°` × 7 สภาพอากาศ `ฟ้าใสกลางวัน, กลางคืน, ครึ้ม, ฝนเบา, ฝนหนัก, หมอก, หิมะ` × ยิงซ้ำ `2 รอบ`) รวมทั้งหมด **99,400 เฟรม**!
- **เปิดดูข้างในโฟลเดอร์โดรน 1 ลำ (ยกตัวอย่างลำที่อาจารย์โจ๊กแคปส่งในแชท: `08_wf20` โดรน WeFone WF20)**:
  1. **ใบสเปกประจำตัวโดรน** — [drone_specification.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71/08_wf20/drone_specification.csv)
     - บอกขนาดจริงของโดรน WF20: ยาว `0.45 ม.`, กว้าง `0.40 ม.`, สูง `0.16 ม.`, เป็นโดรน 4 ใบพัด (`MULTIROTOR_QUAD` / `ROTORCRAFT`)
  2. **พิมพ์เขียวตัวต่อเลโก้ ("Boxy Shapes" ที่อาจารย์โจ๊กพูดถึง!)** — [geometry_primitives.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71/08_wf20/geometry_primitives.csv)
     - ลองดูข้อมูลจริงในไฟล์นี้ จะร้องอ๋อทันทีว่าทำไมอาจารย์เรียกว่า **Boxy Shapes**:
       - ชิ้นที่ 0 (`body`): `BOX` (กล่องสี่เหลี่ยมทำเป็นลำตัว)
       - ชิ้นที่ 3, 6, 9, 12 (`arm`): `BOX` (แท่งสี่เหลี่ยม 4 แท่งยื่นออกเป็นแขน 4 ข้าง)
       - ชิ้นที่ 4, 7, 10, 13 (`motor`): `ELLIPSOID` (ก้อนวงรี 4 ก้อนแทนมอเตอร์)
       - ชิ้นที่ 5, 8, 11, 14 (`rotor`): `ELLIPSOID` (จานวงรีแบนๆ 4 อันแทนใบพัด โดยตั้งโอกาสเลเซอร์ชนโดน `hit_probability = 0.30` หรือ 30% เพราะใบพัดหมุนอยู่ไม่ได้ทึบตัน!)
       - ชิ้นที่ 15–18 (`gear`): `BOX` (แท่งสี่เหลี่ยม 4 ชิ้นแทนขาตั้งโดรน)
  3. **ไฟล์จุดเลเซอร์ที่สะท้อนกลับมาในแต่ละเฟรม (`frames/*.csv` — 1,400 ไฟล์ต่อรุ่น)**
     - ตัวอย่างไฟล์จริง [anafi_usa_d010m_yaw000_clear_day_r1.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71/01_anafi_usa/frames/anafi_usa_d010m_yaw000_clear_day_r1.csv) (ยิงใส่โดรน Anafi USA ที่ระยะ 10 เมตร มุมหัน 0° วันฟ้าใส รอบที่ 1 ได้จุดกลับมา 43 จุด):
       - **1 แถว = เลเซอร์ 1 จุดที่สะท้อนกลับมา** เช่น `x_m=10.025, y_m=-0.183, z_m=0.114, intensity=3` แปลว่า *"เลเซอร์ไปชนวัตถุห่างออกไปข้างหน้า 10.025 เมตร เยื้องขวา 18.3 ซม. สูงขึ้น 11.4 ซม. ความเข้มแสงสะท้อนระดับ 3"*
       - มีคอลัมน์เฉลย `label` บอกว่าจุดนี้ชนตัวโดรนจริง (`target`) หรือชนเม็ดฝน/ฝุ่นในอากาศ (`clutter`) และคอลัมน์ `part` เฉลยว่าชนโดนส่วนไหนของโดรน (`arm`, `motor`, `rotor`, `gear`)
  4. **ตารางสรุปฟีเจอร์ของทั้ง 1,400 เฟรม** — เช่น [01_anafi_usa/frame_index_features.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71/01_anafi_usa/frame_index_features.csv)
     - พี่นายคำนวณค่าสถิติของกลุ่มจุดในแต่ละเฟรมรอไว้ให้ 31 ค่า (เช่น จำนวนจุด, ความกว้าง-ยาว-สูงของกลุ่มจุด, สัดส่วนความเรียวยาว/ความแบน PCA, ค่าเฉลี่ยความเข้มแสง)
     - **จุดสำคัญที่เราตรวจพบ**: พี่นายเผลอเอาพิกัดจุดขยะ (`clutter` เช่น เม็ดฝน/หมอก) มารวมคำนวณขนาดกล่องและรูปทรงในตารางนี้ด้วยโดยไม่ได้ตัดขยะออกก่อน! (นี่คือช่องทางหลักที่เราจะทำ AI ให้ฉลาดและแม่นกว่าของเดิมแบบก้าวกระโดด)
  5. **ไฟล์รูปทรงเต็ม 20,000 จุด** — เช่น [reference_shape_yaw000.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71/08_wf20/reference_shape_yaw000.csv) คือหุ่นต้นแบบ 3 มิติของโดรนแต่ละรุ่นก่อนยิงเลเซอร์
  6. **หน้าสารบัญดูภาพ 3 มิติบน GitHub** — [POINTFORM_INDEX.md](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/Drone_Dataset_71/POINTFORM_INDEX.md) และ `pointform_stl/*.stl` (ที่อาจารย์โจ๊กเปิดให้ดูในรูปแชทที่ 2)

#### 1B. `Data/Drone/XYZ/00..ff/` (ชุดข้อมูลรุ่นก่อนหน้า: 52,000 ไฟล์ `.xyz`)
- **ภาษาคนมันคืออะไร?**
  ก่อนที่พี่นายจะทำชุด 71 รุ่นในเดือนธันวาคม พี่นายเคยทำชุด **52 รุ่น × 1,000 ไฟล์ = 52,000 ตัวอย่าง** ไว้เมื่อเดือนสิงหาคม สารบัญอยู่ที่ [sample_manifest_a92526a55d.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/a9/sample_manifest_a92526a55d.csv) และคำอธิบายที่มาอยู่ที่ [provenance_ebdd0d7f73.txt](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/eb/provenance_ebdd0d7f73.txt)
- **ตัวอย่างของจริงในไฟล์**: เปิดไฟล์ [sample_005592_2c9187a304.xyz](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/XYZ/2c/sample_005592_2c9187a304.xyz) ข้างในมีแค่ตัวเลขล้วนๆ 1 บรรทัด `159.313843 0.984682 -0.183128` (แปลว่าที่ระยะ ~160 เมตร ยิงเลเซอร์โดนโดรนแค่จุดเดียว!) ไม่มี `intensity` ไม่มีบอกชิ้นส่วน — **ดังนั้นชุด `Drone_Dataset_71` (ข้อ 1A) สมบูรณ์และละเอียดกว่าชุดนี้มาก**

#### 1C. `Data/Drone/Model/` (ไฟล์ฉากจำลองและหุ่นโดรนในโปรแกรม Gazebo `.sdf` 434 ไฟล์)
- **ภาษาคนมันคืออะไร?**
  ไฟล์ `.sdf` คือไฟล์ XML บอกโปรแกรมจำลองการบิน **Gazebo** ว่าในฉากมีพื้นดิน แสงอาทิตย์ เซ็นเซอร์ LiDAR และหุ่นโดรนวางอยู่ตรงไหน รูปร่างเป็นยังไง
- **ตัวอย่างเปรียบเทียบของจริง 2 แบบในไฟล์ (สำคัญมากสำหรับเพื่อนที่จะทำโมดูล 2!)**:
  1. **หุ่นแบบคร่าว (Boxy Shapes)** — ดูไฟล์โดรนปีกตรึง SHARK [model_f462132b76.sdf](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/Model/f4/model_f462132b76.sdf): พี่นายเขียนโค้ด `<box><size>0.55 3.40 0.04</size></box>` แทนปีกแผ่นสี่เหลี่ยมทื่อๆ, `<cylinder>` ทรงกระบอกแทนลำตัว, `<sphere>` ลูกกลมๆ แทนหัวโดรน! (แม้แต่ในฉาก [proof_coyote_livox_avia_45e3b9c995.sdf](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/Model/45/proof_coyote_livox_avia_45e3b9c995.sdf) พี่นายยังสร้างหุ่นนกปลอม `bird_35` จากลูกบอล 1 ลูก + กล่องสี่เหลี่ยม 2 ข้างแทนปีกนกไว้ทดสอบด้วย!)
  2. **หุ่นแบบ 3D Mesh สมจริง** — ดูไฟล์โดรน Anafi USA [model_ca864cd0f8.sdf](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/Model/ca/model_ca864cd0f8.sdf): อันนี้พี่นายดึงไฟล์โมเดล 3D จริง `<uri>model://real_anafi_usa/meshes/model.stl</uri>` เข้ามาวางใน Gazebo (ซึ่งพี่นายมีไฟล์ Mesh จริงแบบนี้แค่ไม่กี่รุ่น อาจารย์โจ๊กเลยสั่งให้ทำ **โมดูล 2** เพื่ออัปเกรดหุ่นโดรนตัวอื่นๆ ให้สมจริงและบินได้ใน Gazebo!)

#### 1D. `Data/Drone/PointForm/` และ `Data/Drone/Info/` (คลังรายงาน + ประวัติการทดลอง + Manifest)
- **ทำไมชื่อไฟล์ใน `Info/`, `PointForm/`, `Model/` ถึงมีรหัสแปลกๆ ต่อท้าย เช่น `_5d1c0ee41b.md`?**
  เพราะตอนพี่นายรวบรวมไฟล์จากเครื่อง Ubuntu ขึ้น GitHub พี่นายเขียนสคริปต์กวาดไฟล์ทั้งหมดมาเก็บโดยเติมรหัสแฮช 10 ตัวท้ายชื่อไฟล์กันชื่อซ้ำ แล้วทำ **สมุดทะเบียนไฟล์ 71 เล่ม** ไว้ที่ `Data/Drone/Info/manifest_0001.csv` ถึง `manifest_0071.csv` (เราเขียนสคริปต์ถอดรหัสสมุดทะเบียนทั้งหมดเก็บไว้ให้เรียบร้อยแล้วที่ [file_index_clean.csv](file:///home/antigravity/drone_project/file_index_clean.csv) ค้นหาไฟล์เดิมได้ทุกไฟล์ในเสี้ยววินาที)
- **ไฟล์รายงานชิ้นสำคัญที่สุดในห้องนี้ที่ต้องรู้จัก**:
  - **ผลการทดลองทำ AI จำแนกตัวแรกและตัวเดียวของพี่นาย** (7 รุ่น): รายงานอยู่ที่ [phase2_clean_dbscan_classifier_report_5d1c0ee41b.md](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/Info/5d/phase2_clean_dbscan_classifier_report_5d1c0ee41b.md) และข้อมูลเทรนอยู่ที่ [phase2_7drone_dbscan_classifier_training_627d61c9f4.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/Info/62/phase2_7drone_dbscan_classifier_training_627d61c9f4.csv) -> **สรุปภาษาคน**: พี่นายลองจัดกลุ่มจุดด้วย DBSCAN แล้วดูความกว้าง-ยาว-สูง ทดสอบกับโดรน 7 รุ่น ปรากฏว่า **โดรนเล็กทายถูกแค่ระยะไม่เกิน 5–10 เมตร พอออกห่าง 20 เมตรขึ้นไปจุดเหลือน้อยก็ทายผิดหรือหาไม่เจอเลย**
  - **รายงานสรุปเรื่องการรวมหลายเฟรม (Multi-Frame)**: [project_completion_summary_55d1e10ff9.md](file:///home/antigravity/drone_project/senior/Anonymous-main/Data/Drone/PointForm/55/project_completion_summary_55d1e10ff9.md) พี่นายสรุปไว้ว่าถ้าอยากจำแนกโดรนเล็กที่ระยะไกลขึ้น ต้องเอาข้อมูลหลายเฟรมมารวมกันและทำระบบ Tracking ติดตามเป้าหมาย

---

### ห้องที่ 2: `Gazebo based/` — สมองฟิสิกส์ของเซ็นเซอร์ LiDAR Livox Avia

พี่นายสร้างชุดโค้ด Python คำนวณฟิสิกส์ไว้ดีมาก แบ่งเป็น 3 ส่วนย่อย:
1. **`Gazebo based/Formula/`** — คัมภีร์สูตรฟิสิกส์ 48 สูตร ([drone_lidar_formulas.md](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Formula/drone_lidar_formulas.md)) และบทสรุปผลการคำนวณ ([Calculations](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Formula/Calculations))
   - **แปลเป็นภาษาคน**: เซ็นเซอร์ Livox Avia ไม่ได้กวาดเลเซอร์เป็นเส้นตรงซ้ำที่เดิมเหมือน LiDAR รถยนต์ทั่วไป แต่มันหมุนปริซึม 2 ชิ้นสวนทางกัน วาดลำแสงเป็น **ลวดลายกลีบดอกกุหลาบ (Risley Rosette)** ยิง 240,000 จุดต่อวินาที! ข้อดีคือถ้ายืนจ้องวัตถุนิ่งๆ นานขึ้น จุดจะยิ่งแน่นขึ้นเรื่อยๆ แต่ข้อเสียคือ **ถ้าสแกนแค่เสี้ยววินาที (0.1 วินาที = 1 เฟรม) ใส่โดรนลำเล็กที่อยู่ไกลเกิน 20 เมตร ลำแสงแทบจะลอดช่องว่างผ่านตัวโดรนไปหมด เหลือจุดสะท้อนกลับมาแค่หลักหน่วย!**
2. **`Gazebo based/Yaw/`** — โค้ด Python จำลองเซ็นเซอร์และฟิสิกส์จริง ([sensor.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Yaw/sensor.py), [airframe.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Yaw/airframe.py), [radiometry.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Yaw/radiometry.py), [simulate.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Yaw/simulate.py)) พร้อมไฟล์ทดสอบความถูกต้อง 47 ข้อ ([test_physics.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Yaw/test_physics.py))
3. **`Gazebo based/Codes/`** — สคริปต์ Python สกัดฟีเจอร์รูปทรง 17 ไฟล์ เช่น [pca_shape_features.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Codes/pca_shape_features.py) และ [point_density.py](file:///home/antigravity/drone_project/senior/Anonymous-main/Gazebo%20based/Codes/point_density.py)
   - **ตัวอย่างภาษาคนของฟีเจอร์ PCA ที่เราจะใช้ในงาน AI**:
     - `linearity` (ความเป็นเส้นตรง): ค่าใกล้ 1 แปลว่ากลุ่มจุดเรียวยาวเหมือนลำตัวจรวด/โดรนท่อยิง
     - `planarity` (ความแบน): ค่าสูงแปลว่ากลุ่มจุดแผ่แบนเหมือนปีกเครื่องบิน (`FIXED_WING`)
     - `scattering` (ความฟุ้ง 3 มิติ): ค่าสูงแปลว่ากลุ่มจุดกระจายตัวมีมิติบน-ล่าง-ซ้าย-ขวา เช่น โดรนหลายใบพัดที่มีขาตั้งยื่นลงมา (`ROTORCRAFT`)
- *(หมายเหตุกันงง: ในโฟลเดอร์นี้มีไฟล์ไม่มีนามสกุลขนาด 1 ไบต์อยู่ 6 ไฟล์ คือ `Data`, `Model`, `PF/initial`, `Yaw/Deg`, `Yaw/Und/Details`, `Codes/Functions` เป็นแค่ไฟล์เปล่าที่พี่นายสร้างไว้กันโฟลเดอร์หายบน GitHub ไม่มีเนื้อหาข้างใน)*

---

### ห้องที่ 3: `UnitySimulate/LivoxDronePointCounter/` — ห้องทดลองยิง LiDAR ใน Unity (งานล่าสุด ก.ย. 2026)

- **ภาษาคนมันคืออะไร?**
  เป็นโปรเจคโปรแกรม **Unity 3D** ที่พี่นายใช้แพ็กเกจ `unity-sensors` จำลองการยิง LiDAR ใส่โดรนรุ่น `Indago 3` และ `WeFone WF20/31/40` เพื่อทดสอบ **การเอาหลายๆ เฟรมมามัดรวมกัน (Multi-Scan Integration)** ตอนโดรนจอดนิ่งเทียบกับตอนโดรนบินขยับช้าๆ (`0.25` และ `0.50 เมตร/วินาที`)
- **ไฟล์สำคัญข้างใน**:
  - `Assets/DroneModels/` — เก็บหุ่น 3D `Indago3` และ `WF20/31/40` ที่สร้างใน Unity
  - `Assets/Scripts/` — โค้ดภาษา C# 6 ไฟล์:
    - [DroneFlight.cs](file:///home/antigravity/drone_project/senior/Anonymous-main/UnitySimulate/LivoxDronePointCounter/Assets/Scripts/DroneFlight.cs) & [LinearTargetMotion.cs](file:///home/antigravity/drone_project/senior/Anonymous-main/UnitySimulate/LivoxDronePointCounter/Assets/Scripts/LinearTargetMotion.cs): สั่งให้โดรนบินวนเป็นวงกลม / บินเลื่อนเป็นเส้นตรงด้วยความเร็วคงที่
    - [DroneLidarCollector.cs](file:///home/antigravity/drone_project/senior/Anonymous-main/UnitySimulate/LivoxDronePointCounter/Assets/Scripts/DroneLidarCollector.cs) & [LivoxPointCollector.cs](file:///home/antigravity/drone_project/senior/Anonymous-main/UnitySimulate/LivoxDronePointCounter/Assets/Scripts/LivoxPointCollector.cs): บันทึกจุด LiDAR ลงไฟล์ CSV
    - [MultiScanIntegrator.cs](file:///home/antigravity/drone_project/senior/Anonymous-main/UnitySimulate/LivoxDronePointCounter/Assets/Scripts/MultiScanIntegrator.cs): เอาจุดย้อนหลัง `1, 2, 5, 10, 20, 50` สแกนมารวมกัน (ผลลัพธ์เก็บอยู่ใน `IntegrationResults/` และ `LidarResults/`) **ซึ่งพบว่าพอโดรนขยับแล้วเอามารวมกันตรงๆ จุดจะลากยาวเป็นหางเหมือนถ่ายรูปสปีดชัตเตอร์ช้า (Motion Blur/Smear)**

---

### ห้องที่ 4 & 5: `drone-detection-tw-verified-release-v1/` และ `Unity based/`

- **`drone-detection-tw-verified-release-v1/`**: แฟ้มสรุปผลการทดลอง Gazebo ที่ผ่านการตรวจสอบความถูกต้องแล้ว **5,150 รายการ** ([evidence_inventory_5150.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/drone-detection-tw-verified-release-v1/data/evidence_inventory_5150.csv)) พร้อมข้อความภาษาไทยที่พี่นายเขียนส่งอาจารย์ ([PROFESSOR_MESSAGE_TH.md](file:///home/antigravity/drone_project/senior/Anonymous-main/drone-detection-tw-verified-release-v1/docs/PROFESSOR_MESSAGE_TH.md)) และ **กฎเหล็กการเก็บข้อมูล 22 ข้อ** ([collection_rules.csv](file:///home/antigravity/drone_project/senior/Anonymous-main/drone-detection-tw-verified-release-v1/data/collection_rules.csv) — เช่น ทุกครั้งที่ย้ายตำแหน่งโดรนใน Gazebo ต้องรอทิ้ง 3 เฟรมแรกก่อนเก็บจริง เพื่อไม่ให้จุดจากตำแหน่งเก่าค้างมาปน!)
- **`Unity based/`**: โฟลเดอร์เปล่า (มีแค่ไฟล์มาร์กเกอร์ 1 ไบต์ชื่อ `data` กับ `model`) งาน Unity ตัวจริงทั้งหมดอยู่ที่ `UnitySimulate/` ห้องที่ 3

> [!TIP]
> **เกร็ดสำคัญไว้อวดความเป๊ะต่อหน้าอาจารย์โจ๊กวันที่ 2 ม.ค.:**
> ถ้าอาจารย์ถามว่า *"เปิดดูไฟล์ `.stl` 3D หรือไฟล์ `.xlsx` ในซิปได้ไหม?"* นายตอบได้เลยว่า:
> *"ตอนโหลดจาก GitHub เป็นไฟล์ `.zip` ไฟล์นามสกุล `.stl`, `.pcd`, `.png`, `.xlsx` จะติดเป็น Git LFS Pointer ขนาด 130 ไบต์ครับ แต่พวกผมแกะอ่านข้อมูลดิบจากไฟล์ `.csv` ทั้ง 101,352 ไฟล์ (ชุด `Drone_Dataset_71` 99,400 เฟรม) และ `.xyz` ครบทั้งหมดแล้ว ถ้าอาจารย์แชร์สิทธิ์เข้า Repo `ChayaNine/Anonymous` ให้ทีมผมสั่ง `git clone` + `git lfs pull` ก็จะได้ไฟล์ 3D `.stl` และรูปกราฟกลับมาครบ 100% ครับ"* — ตอบแบบนี้รับรองอาจารย์รู้เลยว่าทำการบ้านมาลึกจริง!

---

## ส่วนที่ 1.2: วางขอบเขตงาน (Project Scope) แบบไม่มั่ว ทำได้จริง ตรงใจอาจารย์โจ๊ก

จากแชทอาจารย์โจ๊ก งานนี้แบ่งเป็น **3 โมดูล สำหรับ 3 คน (โมดูลละ 1 คน)** เพื่อให้ทั้งทีมทำงานสอดประสานกันเป็นระบบเดียวโดยไม่ตีกันและทำเสร็จทันเวลาจริง เราวางสถาปัตยกรรมเชื่อมทั้ง 3 โมดูลไว้ดังนี้:

```mermaid
flowchart LR
    M2["โมดูล 2 (คนที่ 2): ปั้น/ปรับปรุงหุ่นโดรน 3D สมจริง & ระบบบินใน Gazebo"] -->|"ส่งโมเดลโดรน (.stl/.sdf) เข้าฉากจำลอง"| M3["โมดูล 3 (คนที่ 3): App UI ตั้งพารามิเตอร์ สั่งรัน Gazebo & เก็บข้อมูลอัตโนมัติ"]
    M3 -->|"ส่งไฟล์ Point Cloud มาตรฐาน (.csv: x,y,z,intensity)"| M1["โมดูล 1 (ของนาย!): AI Classification Models จำแนกชนิดโดรนจาก Point Cloud"]
    OLD["Dataset พี่นาย 71 รุ่น (99,400 เฟรมที่มีอยู่แล้ว)"] -->|"ใช้เทรน & พัฒนา AI ได้ทันทีตั้งแต่วันนี้ ไม่ต้องรอเพื่อน!"| M1
    M1 -->|"ส่งผลทำนาย (ชนิดโดรน + % ความมั่นใจ + ภาพตัด Noise) กลับไปโชว์"| M3
```

---

### ภาพรวมขอบเขตของทั้ง 3 โมดูล (เอาไปคุยแบ่งงานในทีม 3 คน + เสนออาจารย์วันที่ 2)

| โมดูล | เป้าหมายตามสั่งอาจารย์ | ขอบเขตที่ "ทำได้จริง ไม่มั่ว ไม่บานปลาย" |
|---|---|---|
| **โมดูล 1: AI Classification Models จาก Point Cloud** *(งานหลักที่เราจะลุยด้วยกัน)* | สร้างและพัฒนา AI จำแนกประเภท/รุ่นของโดรนให้แม่นยำขึ้นจากข้อมูลกลุ่มจุด 3D LiDAR | - **ไม่ต้องรอเพื่อนทำโมดูล 2–3 เสร็จก่อน!** เริ่มสร้างและเทรนบน `Drone_Dataset_71` (99,400 เฟรม) ของพี่นายได้ทันที<br>- แก้บั๊ก Clutter Noise ของพี่นายด้วย **Distance-Adaptive Clustering**<br>- พัฒนาและเปรียบเทียบ AI **2 ตระกูล**: (1) **Physics-Informed ML (`LightGBM`/`XGBoost`)** และ (2) **3D Deep Learning (`PointNet` / `PointMLP-Lite`)**<br>- ทำระบบทายผล **3 ระดับชั้น (Hierarchical)** + **รวมหลายเฟรมชดเชยการเคลื่อนที่ (Motion-Deskewed Multi-Frame)** เพื่อยืดระยะจำแนกโดรนเล็กให้ไกลเกิน 10 เมตร<br>- ทดสอบเทียบความแม่นยำระหว่างข้อมูล **Boxy Shapes เดิมของพี่นาย** กับ **Realistic 3D Mesh ใหม่จากเพื่อนโมดูล 2** |
| **โมดูล 2: ปรับปรุงหุ่นโดรน 3D (Unity/Blender -> บินใน Gazebo)** | แก้ปัญหาหุ่น Boxy Shapes ของพี่นายให้มีรูปทรงสมจริงตามขนาดจริง และเคลื่อนที่/บินใน Gazebo ได้ | - **ข้อห้ามสำคัญ (ระวังบานปลาย!)**: ห้ามรับปากว่าจะปั้นโมเดลละเอียดใหม่ครบทั้ง 71 รุ่น! (71 รุ่นปั้นมือไม่เสร็จแน่นอน)<br>- **ขอบเขตที่ทำได้จริง**: เสนออาจารย์คัด **Cohort เป้าหมาย 10–15 รุ่นตัวแทนหลัก** (เช่น 7 รุ่น Crucial เดิม + WeFone WF20/31/40 + ตัวแทนโดรนปีกตรึง/VTOL อีก 3–5 รุ่น) ทำ 3D Mesh ที่มีรายละเอียดสมจริง (ใบพัด ลำตัว ปีก หาง ขาตั้ง) สเกลขนาดจริงเป๊ะ นำเข้า `.sdf` พร้อมสคริปต์สั่งบินตามเส้นทาง (Trajectory/Velocity) ใน Gazebo |
| **โมดูล 3: App UI สั่งรันจำลอง & เก็บข้อมูลตามพารามิเตอร์** | มีหน้าจอโปรแกรมให้กำหนดค่าพารามิเตอร์เพื่อรันจำลองและเก็บข้อมูลได้สะดวก | - สร้าง Desktop/Web App UI ที่เชื่อมกับ Gazebo/ROS2 บนเครื่อง Ubuntu<br>- ตั้งค่าพารามิเตอร์ได้ครบ: **เลือกรุ่นโดรน, ระยะทาง (m), มุมหัน Yaw (°), ความเร็ว/รูปแบบการบิน, จำนวนเฟรมที่เก็บ, สภาพอากาศจำลอง**<br>- บังคับใช้กฎคุณภาพของพี่นายอัตโนมัติ (รอทิ้ง 3 เฟรมแรกหลังย้ายตำแหน่งโดรน `Settle Frames`, บันทึก CSV มาตรฐาน + SHA256 Metadata) และมีปุ่มกด **"Run AI Classification"** เรียกโมเดลของโมดูล 1 มาโชว์ผลทำนายและภาพ 3D บนหน้าจอเดียว! |

---

### เจาะลึกแผนลงมือทำ "โมดูล 1 (AI Classification)" ของเรา — 4 ขั้นตอนที่ทำได้จริงและวัดผลชัดเจน

เราไม่ควรเคลมมั่วๆ ว่า *"AI จะทายถูก 71 รุ่น 100% ที่ระยะ 200 เมตรในเฟรมเดียว"* (เพราะที่ 200 เมตร โดรนเล็กไม่มีจุดเลเซอร์สะท้อนกลับมาเลยตามกฎฟิสิกส์!) แต่เราจะวางขอบเขตงาน AI แบบมีหลักวิศวกรรมรองรับ 4 ขั้นดังนี้:

1. **ขั้นที่ 1: ระบบกรองสัญญาณรบกวนอัตโนมัติ (Adaptive Spatial Denoising Pipeline)**
   - **ปัญหาเดิม**: ตารางฟีเจอร์ของพี่นายโดนเม็ดฝน/หมอก/หิมะปะปน จนความแม่นยำตกเหลือ **10.9%** ในสภาพอากาศแย่ และพี่นายใช้ค่า `DBSCAN eps=1.2m` ตายตัวทุกระยะ
   - **สิ่งที่เราจะทำ**: สร้างตัวกรองจุดขยะที่ปรับรัศมีตามระยะทางลำแสงบานของ Livox Avia ($\epsilon(R)$) คัดเฉพาะกลุ่มจุดตัวโดรนออกมาโดยอัตโนมัติ (วัดผลความแม่นของการคัดแยกจุด `Target` vs `Clutter` เทียบกับเฉลยในชุดข้อมูลได้เป็นตัวเลข F1-Score ชัดเจน!)
2. **ขั้นที่ 2: พัฒนาโมเดลจำแนกแบบลำดับชั้น (Hierarchical 3-Level AI: Physics-ML vs 3D PointNet)**
   - สร้างและเปรียบเทียบโมเดล 2 แนวทาง:
     - **Model A (Fast Tabular Physics AI)**: สกัดฟีเจอร์รูปทรง 3D ที่คลีนแล้ว + ฟีเจอร์ฟิสิกส์ชดเชยระยะทาง ($N \cdot R^2$, ความหนาแน่นเชิงมุม, อัตราส่วน PCA, ค่าการสะท้อนแสง `intensity`) เทรนด้วย **LightGBM / CatBoost**
     - **Model B (End-to-End 3D Point Cloud Deep Learning)**: โมเดล **Range-Conditioned PointNet / PointMLP-Lite** รับพิกัดจุด 3 มิติ `(dx, dy, dz, intensity)` + ระยะทาง `R` เข้าโครงข่ายประสาทเทียมโดยตรง พร้อมทำ Data Augmentation หมุนมุมและจำลอง Noise ตามสมการฟิสิกส์ของ Livox Avia
   - ให้ AI ตอบผล **3 ระดับ** พร้อมค่าความมั่นใจ (Confidence):
     1. **ระดับกลุ่มใหญ่ (2 คลาส)**: โดรนใบพัด (`ROTORCRAFT`) vs โดรนปีกตรึง (`FIXED_WING`)
     2. **ระดับตระกูลโครงสร้าง (18 คลาส)**: เช่น Quadcopter, Hexacopter, Flying-Wing, VTOL Quadplane ฯลฯ
     3. **ระดับรุ่นเฉพาะเจาะจง (10 รุ่นหลัก Anchor / 29 รุ่นสเปกจริง / 71 รุ่นเต็ม)**: ถ้าระยะไกลจนจุดเหลือน้อยเกินเกณฑ์ความมั่นใจ ระบบจะรายงานระดับตระกูลโครงสร้าง + **Top-3 รุ่นที่เป็นไปได้มากที่สุด** แทนการเดามั่ว
3. **ขั้นที่ 3: ระบบรวมหลายเฟรมพร้อมชดเชยการเคลื่อนที่ (Motion-Deskewed Multi-Frame Classification)**
   - แก้โจทย์ที่พี่นายทำค้างไว้ใน Unity: เมื่อโดรนบินเคลื่อนที่ การรวม `3, 5, 10` เฟรมแบบชดเชยความเร็ว (Centroid Tracking / Kalman Deskewing) ช่วยให้รูปทรงโดรนไม่ยืดเบลอ และพิสูจน์เป็นกราฟให้เห็นชัดว่า **ช่วยยืดระยะจำแนกโดรนขนาดเล็กจากเดิมที่พี่นายทำได้แค่ 10 เมตร ให้ไกลขึ้นเป็น 30–60+ เมตรได้จริง!**
4. **ขั้นที่ 4: ทดสอบข้ามโดเมน (Sim-to-Mesh Validation ร่วมกับเพื่อนโมดูล 2 & เชื่อม API เข้า App UI โมดูล 3)**
   - พอเพื่อนโมดูล 2 อัปเกรดหุ่นโดรนจาก Boxy Shapes เป็น 3D Mesh สมจริงและบินเก็บข้อมูลผ่าน App UI ของเพื่อนโมดูล 3 แล้ว เราเอาโมเดล AI ของเราไปทดสอบและ Fine-tune เทียบให้เห็นว่าหุ่นโดรนที่สมจริงขึ้นช่วยให้ AI แยกรายละเอียดรุ่นโดรนได้ดีขึ้นแค่ไหน!

---

### ข้อตกลงกลาง (Data Contract) ที่ต้องนัดแนะกับเพื่อนอีก 2 คนตั้งแต่วันแรก

เพื่อให้โค้ดของทั้ง 3 คนต่อกันติด 100% แบบไม่ต้องรื้อแก้ตอนใกล้ส่ง ให้ตกลงกับเพื่อนโมดูล 2 และ 3 ว่า **ไฟล์ Point Cloud ที่ App UI (โมดูล 3) เก็บออกมาจาก Gazebo จะต้องมีคอลัมน์มาตรฐานเหมือนชุด `Drone_Dataset_71` ของพี่นาย**:
- ไฟล์ `.csv` (หรือ `.pcd` ที่แปลงเป็นตารางเดียวกัน) อย่างน้อยต้องมี: `frame_id, timestamp_s, x_m, y_m, z_m, intensity` (หน่วยเป็นเมตร เซ็นเซอร์อยู่ที่ `0,0,0` แกน `X` ชี้ไปข้างหน้า แกน `Z` ชี้ขึ้นฟ้า)
- ส่วนโมเดล AI ของเรา (โมดูล 1) จะห่อเป็น Python Package / REST API ฟังก์ชันเดียว เช่น `predict_drone(points_xyz_intensity, window_frames=...)` ส่งค่า JSON กลับไปให้หน้าจอ App UI ของเพื่อนโชว์ผลได้ทันที!

---

## โพย 6 คำถามเด็ด เตรียมไปถามอาจารย์โจ๊กในวันที่ 2 ม.ค.

จด 6 ข้อนี้ไปคุยกับอาจารย์วันที่ 2 จะได้คำตอบครบและล็อกขอบเขตงานได้ชัดตั้งแต่วันแรก:

1. **ขอสิทธิ์ GitHub Repo เต็ม (`ChayaNine/Anonymous`)**: ขอให้อาจารย์ช่วยแอด GitHub Account ของพวกเรา 3 คนเข้า Repo เพื่อรัน `git lfs pull` ดึงไฟล์ 3D `.stl`, `.pcd` และไฟล์ `.xlsx` ที่ติด LFS ออกมาครบ
2. **ขอดูโครงสร้างโค้ดเจนข้อมูลในเครื่อง Ubuntu ของอาจารย์**: ขอดูโฟลเดอร์ `/home/chayanine/px4_ros2_ws/` ในเครื่อง Ubuntu ของอาจารย์ เพื่อดูสคริปต์สั่งรัน Gazebo + ROS2 Livox Avia ที่พี่นายเขียนไว้ (เพื่อนโมดูล 2 และ 3 จะได้เอาไปต่อยอดทำระบบบินและ App UI ได้เลย ไม่ต้องเขียนศูนย์ใหม่)
3. **ล็อกจำนวนรุ่นโดรนที่จะอัปเกรดหุ่น 3D ในโมดูล 2**: เสนออาจารย์ว่า จาก 71 รุ่นในดาต้าเซ็ต พวกเราขอโฟกัสอัปเกรดหุ่นจาก Boxy Shapes เป็น **Realistic 3D Mesh ที่บินได้ใน Gazebo จำนวน 10–15 รุ่นหลักก่อน** (เช่น 7 รุ่น Crucial + WeFone 3 รุ่น + ปีกตรึง/VTOL ตัวแทน) แบบนี้อาจารย์โอเคไหม?
4. **ขอบเขตคลาสของโมดูล 1 (AI Classification)**: เสนออาจารย์ว่า โมเดล AI ของเราจะเทรนและวัดผลแบบ **Hierarchical 3 ระดับ** (กลุ่มใหญ่ 2 คลาส -> ตระกูลโครงสร้าง 18 คลาส -> รุ่นย่อยทั้งชุด 71 รุ่นของพี่นาย และชุดหุ่นสมจริงใหม่ 10–15 รุ่น) พร้อมเปรียบเทียบ Single-Frame vs Multi-Frame แบบชดเชยความเร็ว ตรงตามที่อาจารย์ต้องการไหม?
5. **สเปกการบินใน Gazebo ที่อาจารย์อยากเห็น**: ตอนเอาโดรนบินใน Gazebo อาจารย์อยากเห็นรูปแบบการบินประมาณไหนเป็นหลัก (เช่น บินตรงเข้าหา/ออกห่างเซ็นเซอร์, บินตัดขวางซ้ายไปขวา, หรือบินวนเปลี่ยนมุม Yaw ต่อเนื่อง)?
6. **แผนทดสอบกับเซ็นเซอร์ Livox Avia ของจริง (ถ้ามี)**: เทอมนี้ขอบเขตจบที่ Simulation (Gazebo/Unity + App UI + AI Classifier) 100% หรืออาจารย์มีแผนจะให้เอาโค้ดไปลองต่อกับตัวเซ็นเซอร์ Livox Avia จริงในแล็บตอนท้ายเทอมด้วยไหม จะได้ออกแบบ Input ของ AI เผื่อไว้ตั้งแต่วันแรก?
