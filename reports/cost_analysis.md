# Cost Analysis Report - LLM Monitoring Dashboard

**Tanggal Dokumen:** 29 Mei 2026  
**Model Utama:** `gemini-3.1-flash-lite`  
**Kasus Penggunaan:** Customer Service After-Sales RAG (Retrieval-Augmented Generation)

---

## 1. Parameter Harga (Pricing Parameters)

Analisis biaya ini dihitung berdasarkan konfigurasi tarif API terbaru dan nilai tukar mata uang yang berlaku saat ini:

* **Kurs (IDR per USD):** Rp 17.877
* **Biaya Input (Prompt & Context):** $0.25 per 1.000.000 token
* **Biaya Output (Generated Answer):** $1.50 per 1.000.000 token

## 2. Formula Kalkulasi Biaya

Untuk menghitung biaya operasional dari setiap *query* pengguna, sistem RAG kami menggunakan formula berikut:

$$\text{Cost}_{\text{input}} = \left( \frac{\text{Input Tokens}}{1,000,000} \right) \times 0.25$$

$$\text{Cost}_{\text{output}} = \left( \frac{\text{Output Tokens}}{1,000,000} \right) \times 1.50$$

$$\text{Total Cost (IDR)} = (\text{Cost}_{\text{input}} + \text{Cost}_{\text{output}}) \times 17,877$$

## 3. Estimasi Biaya Rata-Rata per Query

Berdasarkan hasil pengujian eksperimen, sebuah sesi percakapan standar (menggunakan `top_k=4`) memakan token sebagai berikut:
* **Rata-rata Input Token:** ~1.200 token (terdiri dari *System Prompt*, *Query* Pengguna, dan 4 dokumen pendukung).
* **Rata-rata Output Token:** ~100 token (jawaban singkat, padat, dan langsung menjawab).

**Simulasi Biaya (Varian A):**
* **Input:** $0.00030
* **Output:** $0.00015
* **Total Biaya USD:** $0.00045
* **Total Biaya IDR:** **~Rp 8,04 / query**

## 4. Dampak Finansial dari Eksperimen A/B (Variant B)

Pada Eksperimen Varian B, parameter `top_k` dinaikkan menjadi 6 untuk meningkatkan metrik *Retrieval Hit* dan *Groundedness*. 

Menambah 2 *chunk* dokumen ekstra setara dengan menambahkan sekitar **400 token input** tambahan.
* **Tambahan Biaya USD:** (400 / 1.000.000) * 0.25 = $0.00010
* **Tambahan Biaya IDR:** ~Rp 1,79

Dengan demikian, estimasi biaya Varian B (dengan akurasi yang lebih tinggi) adalah sekitar **Rp 9,83 per query**. Kenaikan ini sangat tidak signifikan secara finansial dibandingkan dengan peningkatan kualitas jawaban yang diberikan oleh AI.

## 5. Proyeksi Skalabilitas Bulanan (Monthly Scale)

Jika sistem RAG After-Sales ini diimplementasikan ke *production* dan melayani volume tiket pelanggan skala menengah:

| Volume Permintaan / Bulan | Estimasi Biaya (Varian A) | Estimasi Biaya (Varian B) |
| :--- | :--- | :--- |
| **1.000 queries** | Rp 8.040 | Rp 9.830 |
| **10.000 queries** | Rp 80.400 | Rp 98.300 |
| **50.000 queries** | Rp 402.000 | Rp 491.500 |

## 6. Kesimpulan

Meskipun model ditingkatkan ke **Gemini 3.1 Flash Lite** dan kurs dolar berada di angka Rp 17.877, biaya per *query* tetap berada di bawah Rp 10. 

Berdasarkan efisiensi *cost* ini dan peningkatan akurasi (*Retrieval Hit* naik dari 68.57% menjadi 74.29%), **sangat direkomendasikan untuk meluncurkan Varian B (top_k=6) ke tahap produksi**.