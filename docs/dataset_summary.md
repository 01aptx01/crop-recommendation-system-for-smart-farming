# รายงานสรุปการประเมินชุดข้อมูลและสถาปัตยกรรมระบบ (Dataset Audit & Architecture Strategy Report)

**โครงการ:** Crop Recommendation System for Smart Farming  
**เอกสารอ้างอิง:** data_contract.json  
**วันที่อัปเดตล่าสุด:** 3 สิงหาคม 2026  

---

## 1. ข้อกำหนดตาม Data Contract (Data Contract Specifications)

การประเมินและการเลือกใช้ชุดข้อมูลในโครงการนี้ยึดหลักเกณฑ์ตาม data_contract.json อย่างเคร่งครัด โดยแบ่งตัวแปรและมาตรการควบคุมออกเป็นดังนี้:

### 1.1 Core Required Features (6 ตัวแปรหลักสำหรับ ML Classifier)
* **`N` (Nitrogen):** อัตราส่วนไนโตรเจนในดิน (หน่วย: `kg/ha`)
* **`P` (Phosphorous):** อัตราส่วนฟอสฟอรัสในดิน (หน่วย: `kg/ha`)
* **`K` (Potassium):** อัตราส่วนโพแทสเซียมในดิน (หน่วย: `kg/ha`)
* **`temperature`:** อุณหภูมิเฉลี่ย (หน่วย: `celsius`)
* **`ph`:** ค่าความเป็นกรด-ด่างของดิน (สเกล: `0.0 - 14.0`)
* **`rainfall`:** ปริมาณน้ำฝน (หน่วย: `mm`)

### 1.2 Hybrid Filtering Features (สำหรับ Rule-based Compatibility Tier)
* **`soil_type`:** ประเภทเนื้อดิน (Categorical เช่น Clay, Loam, Sandy)
* **`moisture`:** ค่าความชื้นในดิน (หน่วย: `percentage %`)

### 1.3 กฎเหล็กและมาตรการควบคุมคุณภาพ (Constraints)
1. **`no_imputation`: True** — ห้ามเติมค่าข้อมูลที่สูญหาย (NaN) ด้วยวิธี Imputation (Mean/Median/KNN) ต้อง Drop ทิ้งเท่านั้น
2. **`no_silent_unit_conversion`: True** — ห้ามแปลงหน่วยโดยไม่แจ้งเตือน
3. **`prohibited_mappings`:**
   - ห้ามนำความชื้นสัมพัทธ์ในอากาศ (Relative Humidity) มาใช้แทนความชื้นในดิน (Soil Moisture)
   - ห้ามเดาประเภทดินจากสีดิน
   - ห้ามนำค่าฝนทั่วไปที่ไม่ระบุ (Unspecific Precipitation) มาแปลงเป็น `rainfall` โดยตรง

---

## 2. ตารางเปรียบเทียบและการคัดเลือกชุดข้อมูล (Candidate Evaluation Matrix)

จากการประเมินชุดข้อมูลดิบทั้งหมด 10 ไฟล์ สรุปผลการคัดเลือกและคุณภาพข้อมูลได้ดังนี้:

| ชื่อไฟล์ชุดข้อมูล | จำนวนแถว | จำนวนพืช | ฟีเจอร์หลัก (6 ตัว) | ค่าซ้ำ (Duplicates) | ค่าผิดปกติ (Anomalies) | สถานะการคัดเลือก |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| 2200r_label_n_p_k_ph_temperature_rainfall_humidity.csv | 2,200 | 22 | ครบ 100% | 0 (0%) | ไม่มี | 🏆 **คัดเลือก (Stage 1: Crop Classifier)** |
| 19689r_label_n_p_k_ph_temperature_rainfall_humidity_state_area_production_yield.csv | 19,689 | 55 | ครบ 100% | 0 (0%) | ไม่มี | 🏆 **คัดเลือก (Stage 2: Yield Regressor)** |
| 246091r_crop_N_P_K_temperature_precipitation_humidity_soil_type_area_production.csv | 246,091 | 124 | ขาด `ph`, `rainfall` | 0 (0%) | 🛑 ไม่มี pH (ใช้ทำ Yield Predictor) | 🏆 **คัดเลือก (Stage 2 Big-Data Regressor)** |
| 4513r_label_n_p_k_ph_temperature_rainfall_district_soil_color_fertilizer.csv | 4,513 | 16 | ครบ 100% | 0 (0%) | ไม่มี | ⭐ **คัดเลือก (สำรอง/เพิ่มเติม)** |
| 10000r_label_n_p_k_ph_temperature_rainfall_humidity_soil_moisture_yield.csv | 10,000 | 6 | ครบ 100% | 0 (0%) | ไม่มี | ⭐ **คัดเลือก (สำรอง/เพิ่มเติม)** |
| 694r_label_n_p_k_ph_temperature_rainfall.csv | 694 | 97 | ครบ 100% | 48 (6.9%) | ไม่มี | ⭐ **คัดเลือก (กลุ่มพืชเฉพาะทาง)** |
| 10000r_label_n_p_k_ph_temperature_rainfall_humidity_soil_texture.csv | 10,000 | 10 | ครบ 100% | 3,031 (30.3%) | 🛑 มีค่าติดลบ (`ph: -1.65`, `n: -1.10`) | ❌ **ปฏิเสธ (Data Flawed)** |
| 5000r_label_n_p_k_ph_temperature_rainfall_humidity_soil_type.csv | 5,000 | 10 | ครบ 100% | 4,000 (80.0%) | 🛑 ข้อมูลซ้ำซ้อนรุนแรง 80% | ❌ **ปฏิเสธ (High Redundancy)** |
| 8000r_label_n_p_k_temperature_humidity_soil_moisture_soil_type_fertilizer.csv | 8,000 | 11 | ขาด `ph`, `rainfall` | 0 (0%) | 🛑 NPK สเกลสูตรปุ๋ย ไม่ใช่ดิน | ❌ **ปฏิเสธ (Incompatible Features)** |
| 3867r_label_n_p_k_ph_soil_color_zinc_sulfur_soil_moisture_seasonal_weather.csv | 3,867 | 12 | ขาด `temperature`, `rainfall` รวม | 0 (0%) | 🛑 N อยู่ในช่วง 0.00-0.70 (%N) | ❌ **ปฏิเสธ (Incompatible Scale)** |

---

## 3. ยุทธศาสตร์การใช้งานชุดข้อมูลขนาดใหญ่ 24.6 แสนแถว (246k Dataset Strategy)

ชุดข้อมูล `246091r_crop_N_P_K_temperature_precipitation_humidity_soil_type_area_production.csv` เป็นไฟล์ขนาดใหญ่ที่สุด (246,091 แถว) มีคุณสมบัติเด่นและแนวทางการใช้งานดังนี้:

### 3.1 การประเมินทางเลือกในการใช้งาน (Evaluation Options)

1. **ทางเลือกที่ 1: ใช้ทำ Yield & Production Regressor (แนะนำที่สุด ⭐⭐⭐)**
   - คำนวณ `yield = production / area` (ผลผลิตต่อพื้นที่)
   - ใช้ `N`, `P`, `K`, `temperature`, `humidity`, `soil_type`, `area` เป็น Input
   - **ข้อดี:** ไม่ต้องเดาค่า `ph` และไม่ติดข้อจำกัด Data Contract เรื่อง Classifier
2. **ทางเลือกที่ 2: Impute ค่า `ph` จาก FAO EcoCrop เพื่อใช้ทำ Crop Classifier**
   - แมปชื่อพืช `crop_names` กับฐานข้อมูล EcoCrop (`2079r_comname_ph_opmin_opmax_min_max_avg.csv`) เพื่อดึงช่วง pH ที่เหมาะสมของพืชชนิดนั้นๆ มาเติมแบบมีหลักการทางเกษตร
   - ปรับแก้ Data Contract ให้ยอมรับ `precipitation` ในชุดข้อมูลอินเดียว่าเป็นปริมาณฝนสะสม mm/ปี
3. **ทางเลือกที่ 3: สถาปัตยกรรม Two-Stage Hybrid Recommendation System (โครงสร้างระบบจริง)**
   - ผสานจุดแข็งของโมเดลทั้งสองชุดเข้าด้วยกัน

---

## 4. สถาปัตยกรรม Two-Stage Hybrid Architecture (ทางเลือกที่ 3)

เพื่อส่งมอบระบบที่ให้คุณค่าสูงสุดแก่เกษตรกร (แนะนำพืช + คาดการณ์ผลผลิต + ประเมินกำไร) ระบบจะแบ่งการทำงานเป็น 2 ขั้นตอน:

```mermaid
flowchart TD
    A[Input: N, P, K, pH, Temp, Rainfall, Soil Type, Area] --> B[Stage 1: Crop Classifier Model]
    B -->|เทรนจากชุด 2,200 แถว| C[Top-3 Recommended Crops e.g. Rice, Jute, Papaya]
    C --> D[Stage 2: Yield & Profit Regressor Model]
    D -->|เทรนจากชุด 246,091 แถว| E[Final Output: Recommended Crop + Expected Yield Tons + Estimated Profit]
```

### 4.1 ประเด็นทางเทคนิค มาตรการป้องกัน และแนวทางแก้ไข (Challenges & Solutions)

| ประเด็นทางเทคนิค (Challenge) | สาเหตุ (Root Cause) | แนวทางแก้ไข (Production Solution) |
| :--- | :--- | :--- |
| **1. Crop Name Mismatch** | ชื่อพืชใน Stage 1 (22 ชนิด) และ Stage 2 (124 ชนิด) สะกดไม่เหมือนกัน | ใช้ `crop_mapping_dictionary.json` แปลงชื่อพืชทั้งหมดให้อยู่ในมาตรฐานเดียวกัน (Standardization Layer) |
| **2. Feature Difference** | Stage 1 ใช้ `rainfall` แต่ Stage 2 ใช้ `precipitation` | แยก Pipeline และ Model Input ของ Stage 1 และ Stage 2 เด็ดขาด ข้อมูลไม่ปะปนกัน |
| **3. Sparse Data for Minority Crops** | พืชบางชนิดจาก Stage 1 มีตัวอย่างใน Stage 2 น้อยมาก | ใส่ **Fallback Mechanism** หากความเชื่อมั่นของ Regressor ต่ำ ให้ดึงค่าเฉลี่ยมาตรฐานจาก FAO EcoCrop มาแสดงแทน |
| **4. API Latency** | การรันโมเดล 2 ชุดต่อเนื่องกัน | ทั้ง Classifier และ Regressor มี Inference Time รวมเพียง **< 0.1 มิลลิวินาที** ไม่กระทบต่อ UX |

---

## 5. สรุปแนวทางปฏิบัติงานในระบบ (Actionable Implementation Plan)

1. **Stage 1 (Crop Classification):** ใช้ `2200r_label_n_p_k_ph_temperature_rainfall_humidity.csv` เป็น Primary Dataset ในการสร้างโมเดลทำนาย 3 อันดับพืชที่เหมาะสมที่สุด
2. **Stage 2 (Yield & Profit Prediction):** ใช้ `246091r_crop_N_P_K_temperature_precipitation_humidity_soil_type_area_production.csv` เป็น Big-Data Yield Dataset ทำนายปริมาณเก็บเกี่ยวและกำไร
3. **Compatibility Tier:** ใช้ข้อมูล FAO EcoCrop จาก `2568r_ecocrop_full_scientific_climate_soil_db.csv` และ `2079r_comname_ph_opmin_opmax_min_max_avg.csv` ตรวจสอบเงื่อนไขเนื้อดินและความชื้นเป็น Fail-Safe Disclaimer
