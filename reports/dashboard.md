# LLM Monitoring Dashboard

## 📊 A/B Testing Results (Variant A vs B)

| Metric | Variant A (top_k=4) | Variant B (top_k=6) | Difference |
| :--- | :--- | :--- | :--- |
| **Retrieval Hit** | 68.57% | 71.43% | 2.86% |
| **Groundedness** | 68.57% | 71.43% | 2.86% |
| **Refusal Rate** | 28.57% | 28.57% | 0.00% |
| **Cost / Query** | Rp 4.20 | Rp 5.28 | +Rp 1.08 |
| **Avg Latency** | 5036 ms | 4056 ms | +-980 ms |
| **p95 Latency** | 14084 ms | 13270 ms | +-814 ms |

### 💡 Analisis Singkat
* **Performa RAG:** Varian B berhasil menaikkan metrik Retrieval dan Groundedness.
* **Biaya & Latensi:** Varian B memakan biaya rata-rata Rp 1.08 lebih mahal dan merespons -980 ms lebih lambat per query karena harus memproses teks yang lebih panjang.
