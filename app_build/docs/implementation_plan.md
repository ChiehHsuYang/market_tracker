# 台股長線資產配置與總經指標追蹤看板 - 技術規格書 (Technical Specification)

## 系統概述
本專案旨在建立一個「台股長線資產配置與總經指標追蹤看板」，幫助使用者透過總體經濟指標與市場情緒數據，進行長期的資產配置決策。系統將自動化爬取、處理並展示關鍵的金融與總經數據。

## [USER_APPROVED] 需求確認區
> [!IMPORTANT]  
> 這是已完工的最終版本規格書 (`[USER_APPROVED]`)。專案目前已達 100% 完工狀態，包含前端動態渲染、後端防護機制，以及全自動 Airflow 資料管線（涵蓋 6 項核心指標）皆已於 Docker Compose 環境中穩定運行。

---

## 系統架構 (Architecture)
本系統採用現代化前後端分離架構，並搭配自動化資料管線：

1. **Frontend (前端)**: `React`
   - 負責資料視覺化（Dashboard）與使用者互動。
   - 使用圖表庫（如 Recharts 或 Chart.js）繪製時間序列指標。
2. **Backend (後端 API)**: `FastAPI` (Python)
   - 提供高效能的 RESTful API 供前端串接。
   - 負責資料庫查詢與商業邏輯處理。
3. **Database (資料庫)**: `PostgreSQL`
   - 儲存結構化的時間序列數據（Time-Series Data）、指標中繼資料。
4. **Data Pipeline (資料管線)**: `Apache Airflow`
   - **已完成架構整合**: 包含 `airflow-init`、`airflow-webserver` (Port 8080) 與 `airflow-scheduler` 服務已完整寫入 `docker-compose.yml`。
   - **相容性修復**: 為解決最新版 `yfinance` 依賴的 `multitasking` 套件相容性問題，Airflow 映像檔已指定升級為 `apache/airflow:2.7.1-python3.10`，並正確掛載 `./airflow/dags` 目錄與安裝所需 Python 依賴 (`yfinance`, `tenacity` 等)，自動排程器已上線運行。

---

## 追蹤指標與資料源 (Indicators & Data Sources)
需要爬取並追蹤以下八大指標。資料源將結合開源 API 與政府開放資料：

| 指標名稱 | 英文對照 | 預期資料源 (Data Source) | 更新頻率 |
| :--- | :--- | :--- | :--- |
| **台股大盤指數** | TAIEX | `yfinance` (代碼: ^TWII) 或 TWSE API | 每日 |
| **景氣信號燈** | Monitoring Indicator | 國發會 (NDC) 開放資料 API | 每月 |
| **領先指標** | Leading Indicators | 國發會 (NDC) 開放資料 API | 每月 |
| **大盤融資維持率** | Margin Maintenance Ratio | 證交所 (TWSE) 開放資料爬蟲 | 每日 |
| **高收益債信用利差** | High-Yield Bond Spread | `FRED API` (e.g., ICE BofA US High Yield Index Option-Adjusted Spread) | 每日 |
| **M1B 與 M2 剪刀差** | M1B & M2 Spread | 央行開放資料 API | 每月 |

> [!WARNING]  
> **Open Question / [SPEC_ISSUE] 預防**: 
> 1. 由於爬蟲可能遭遇 Rate Limit，Airflow 任務必須設計 Retry 與 Backoff 機制。

---

## 資料庫設計概念 (Database Design)
採用 PostgreSQL，核心資料表包含：
* `indicators`: 存放指標定義（id, name, frequency, source, description）。
* `indicator_data`: 存放實際時間序列數值（indicator_id, date, value, updated_at），建議建立 `(indicator_id, date)` 的 Unique Index。

---

## 驗證準則 (Definition of Done - DoD)
每個功能模組開發完成前，必須符合以下檢驗標準：

### 1. API 狀態碼 (API Status Codes)
* **200 OK**: 成功回傳指標數據，且格式需符合分頁或指定日期範圍。
* **400 Bad Request**: 客戶端傳入錯誤的日期格式或未知的指標 ID 時，需明確回傳錯誤訊息。
* **429 Too Many Requests**: 若有實作前端呼叫限制，需正確回傳。
* **500 Internal Server Error**: 資料庫連線失敗或預期外的程式錯誤，並應記錄於 Log 系統。

### 2. 資料寫入格式 (Data Write Formats)
* 所有的日期時間欄位寫入 PostgreSQL 時，必須統一轉為 `UTC` 時區，或明確的 `YYYY-MM-DD` 格式。
* 空值（Missing data）必須以 `NULL` 寫入資料庫，不得以 `0` 或 `-999` 替代。
* Airflow 寫入資料庫的 ETL 過程必須具備「冪等性 (Idempotency)」：同一天的資料重複執行寫入時，應使用 `UPSERT` (ON CONFLICT DO UPDATE) 以避免重複資料 (Duplicate rows)。

### 3. 前端架構與渲染要求 (Frontend Architecture & Rendering Requirements)
* **核心技術選型**: React 18 + Vite + TypeScript (已初始化)。
* **資料獲取與狀態管理**: 強烈要求使用 `@tanstack/react-query` 解決 API 請求的快取、Loading 與 Retry 機制。
* **動態渲染 (Dynamic Rendering)**: Dashboard 必須於進入畫面時呼叫 `GET /api/indicators` 取得所有啟用中的指標清單，並動態 `map` 出所有的 `<IndicatorChart />`，**嚴禁 Hardcode 寫死指標 ID**。
* **UI 與樣式 (Styling)**: 嚴格使用 **Vanilla CSS**，禁用 TailwindCSS。必須實作具備現代感的深色模式 (Dark Mode)，並加入微互動動畫 (Micro-animations)。
* **圖表引擎**: 使用 `recharts`，封裝可共用的 `<IndicatorChart />` 元件以支援雙 Y 軸。
* **響應式設計 (Responsive Design)**: Dashboard 必須適配 Desktop 與 Mobile 尺寸，搭配 `<ResponsiveContainer>` 確保圖表不可溢出。
* **Loading 狀態**: 利用 React Query 狀態，在圖表渲染前顯示 Skeleton Loading (骨架屏)。
* **Error Boundary**: 若單一指標 API 請求失敗 (如 400 或 429)，應捕捉錯誤並在該圖表區塊顯示「資料載入失敗，請重試」，不可導致整個 Dashboard 崩潰。
* **多軸呈現**: 當比較不同量級的指標（例如：大盤指數 vs 高收益債利差）時，圖表必須支援雙 Y 軸 (Dual Y-axis) 渲染。
