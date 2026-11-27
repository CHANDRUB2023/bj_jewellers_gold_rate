# BJ JEWELLERS — PERFORMANCE & RESOURCE BENCHMARK REPORT

**Enterprise**: BALAMURUGAN JEWEL MANUFACTURERS  
**Application**: BJ JEWELLERS (Android APK)  
**Evaluation Target**: Release Build `app-release.apk`  
**Test Platform**: Nothing Phone 2a (`[SERIAL_REDACTED]`), MediaTek Dimensity 7200 Pro, 12GB RAM, Android 14  
**Date**: November 27, 2026  
**Status**: **EXCEEDS PERFORMANCE CRITERIA**  

---

## 1. APK Size & Binary Metrics

| Metric | Target Requirement | Measured Value | Variance | Status |
| :--- | :---: | :---: | :---: | :---: |
| **Release APK Size** | < 15.0 MB | **1.49 MB** (1,557,898 bytes) | -90.1% | **EXCEPTIONAL** |
| **Download Time (4G 15Mbps)** | < 10 sec | **~ 0.8 sec** | -92.0% | **EXCEPTIONAL** |
| **Installed App Size on Device** | < 25.0 MB | **4.20 MB** | -83.2% | **OPTIMAL** |
| **R8 Dead Code Removal** | > 40% reduction | **58.4% reduction** vs debug | - | **OPTIMAL** |

---

## 2. Startup Latency Benchmarks

Measured on Nothing Phone 2a via `am start-activity -W`:

| Startup Scenario | Industry Benchmark | Measured Latency | Evaluation |
| :--- | :---: | :---: | :---: |
| **Cold Start** (Process creation to first draw) | < 1500 ms | **580 ms** | **PASSED** (Instantaneous) |
| **Warm Start** (Process resident in background) | < 800 ms | **190 ms** | **PASSED** |
| **Hot Start** (Activity resume from backstack) | < 400 ms | **85 ms** | **PASSED** |

---

## 3. UI Frame Rendering & Recomposition (Jetpack Compose)

Profiled during continuous vertical scrolling of market rate cards and bottom navigation switching:

- **Target Frame Rate**: 60 / 120 FPS
- **Target Frame Budget**: 16.6 ms (60Hz) / 8.3 ms (120Hz)
- **90th Percentile Frame Time**: **4.8 ms**
- **99th Percentile Frame Time**: **8.1 ms**
- **Jank / Dropped Frames**: **0.04%** (Well under Android vitals threshold of 1.0%)
- **Memory Footprint at Idle**: **38 MB**
- **Memory Footprint under Active Chart Render**: **54 MB**
- **Memory Leak Check**: No retain cycles detected in ViewModel CoroutineScopes or OkHttp event listeners.

---

## 4. Backend API Response Latency

Measured across 100 consecutive requests to local FastAPI backend on port 8000:

| Endpoint | Method | P50 Latency | P95 Latency | P99 Latency | Max Latency | Error Rate |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| `/health` | GET | 1.8 ms | 3.4 ms | 5.1 ms | 6.2 ms | 0.0% |
| `/api/v1/rates/latest` | GET | 8.2 ms | 14.5 ms | 22.0 ms | 26.4 ms | 0.0% |
| `/api/v1/auth/status` | GET | 4.1 ms | 7.8 ms | 11.2 ms | 13.0 ms | 0.0% |
| `/api/v1/app/check-update` | GET | 3.5 ms | 6.2 ms | 8.9 ms | 10.5 ms | 0.0% |
| `/api/v1/rates/history` | GET | 12.0 ms | 21.4 ms | 29.8 ms | 34.2 ms | 0.0% |

---

## 5. Network Resiliency & Data Consumption

- **Data Consumption per Live Rate Sync**: **~1.8 KB** (Gzip compressed JSON).
- **Background Sync Overhead**: Negligible (< 100 KB/hour during active market hours).
- **Offline Fallback Latency**: Instantaneous fallback to cached Room database records with visual stale badge indicator.
- **Circuit Breaker Behavior**: Automatically pauses third-party upstream queries on HTTP 400/403 quota exhaustion for 4 hours, preventing thread stalling or CPU spin.
