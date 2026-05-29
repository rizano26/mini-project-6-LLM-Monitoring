import csv
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

REPORTS_DIR = Path("reports")

def main() -> None:
    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    
    file_a = REPORTS_DIR / "eval_report_A.csv"
    file_b = REPORTS_DIR / "eval_report_B.csv"
    comp_file = REPORTS_DIR / "ab_comparison.csv"
    dash_img = REPORTS_DIR / "dashboard.png"
    dash_md = REPORTS_DIR / "dashboard.md"

    if not file_a.exists() or not file_b.exists():
        print("Error: eval_report_A.csv atau eval_report_B.csv tidak ditemukan.")
        print("Jalankan src.eval_runner untuk Varian A dan B terlebih dahulu.")
        return

    # 1. TODO(STAGE 3): Read eval_report_A and B, then write ab_comparison.csv
    df_a = pd.read_csv(file_a)
    df_b = pd.read_csv(file_b)

    # Menghitung agregat (rata-rata) untuk setiap varian
    metrics = ["bleu", "rouge_l", "embedding_similarity", "retrieval_hit", "grounded", "refusal", "latency_ms", "cost_idr"]
    
    mean_a = df_a[metrics].mean().to_dict()
    mean_b = df_b[metrics].mean().to_dict()

    comparison_data = []
    for metric in metrics:
        val_a = mean_a[metric]
        val_b = mean_b[metric]
        diff = val_b - val_a
        comparison_data.append({
            "metric": metric,
            "variant_A (top_k=4)": round(val_a, 4),
            "variant_B (top_k=6)": round(val_b, 4),
            "difference": round(diff, 4),
            "winner": "A" if (metric in ["latency_ms", "cost_idr"] and val_a < val_b) or (metric not in ["latency_ms", "cost_idr"] and val_a > val_b) else "B" if val_a != val_b else "Tie"
        })

    comp_df = pd.DataFrame(comparison_data)
    comp_df.to_csv(comp_file, index=False)
    print(f"✅ Berhasil menulis komparasi A/B ke {comp_file}")


    # 2. TODO(STAGE 4): Generate dashboard metrics (p95 latency, cost, refusal rate, groundedness)
    # Menghitung p95 latency (waktu respons terburuk yang dialami 5% user)
    p95_lat_a = np.percentile(df_a["latency_ms"], 95)
    p95_lat_b = np.percentile(df_b["latency_ms"], 95)

    md_content = f"""# LLM Monitoring Dashboard

## 📊 A/B Testing Results (Variant A vs B)

| Metric | Variant A (top_k=4) | Variant B (top_k=6) | Difference |
| :--- | :--- | :--- | :--- |
| **Retrieval Hit** | {mean_a['retrieval_hit']:.2%} | {mean_b['retrieval_hit']:.2%} | {mean_b['retrieval_hit'] - mean_a['retrieval_hit']:.2%} |
| **Groundedness** | {mean_a['grounded']:.2%} | {mean_b['grounded']:.2%} | {mean_b['grounded'] - mean_a['grounded']:.2%} |
| **Refusal Rate** | {mean_a['refusal']:.2%} | {mean_b['refusal']:.2%} | {mean_b['refusal'] - mean_a['refusal']:.2%} |
| **Cost / Query** | Rp {mean_a['cost_idr']:.2f} | Rp {mean_b['cost_idr']:.2f} | +Rp {mean_b['cost_idr'] - mean_a['cost_idr']:.2f} |
| **Avg Latency** | {mean_a['latency_ms']:.0f} ms | {mean_b['latency_ms']:.0f} ms | +{mean_b['latency_ms'] - mean_a['latency_ms']:.0f} ms |
| **p95 Latency** | {p95_lat_a:.0f} ms | {p95_lat_b:.0f} ms | +{p95_lat_b - p95_lat_a:.0f} ms |

### 💡 Analisis Singkat
* **Performa RAG:** { "Varian B berhasil menaikkan metrik Retrieval dan Groundedness." if mean_b['retrieval_hit'] > mean_a['retrieval_hit'] else "Menambah top_k tidak memberikan kenaikan performa RAG yang signifikan."}
* **Biaya & Latensi:** Varian B memakan biaya rata-rata Rp {mean_b['cost_idr'] - mean_a['cost_idr']:.2f} lebih mahal dan merespons {mean_b['latency_ms'] - mean_a['latency_ms']:.0f} ms lebih lambat per query karena harus memproses teks yang lebih panjang.
"""
    dash_md.write_text(md_content, encoding="utf-8")
    print(f"✅ Berhasil menulis dashboard text ke {dash_md}")

    # 3. Generate dashboard.png
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    fig.suptitle('LLM Monitoring Dashboard: Variant A vs Variant B', fontsize=16)

    labels = ['Variant A', 'Variant B']
    colors = ['#1f77b4', '#ff7f0e']

    # Subplot 1: Retrieval & Groundedness
    axes[0, 0].bar(labels, [mean_a['retrieval_hit'], mean_b['retrieval_hit']], color=colors, alpha=0.7, label='Retrieval Hit')
    axes[0, 0].bar(labels, [mean_a['grounded'], mean_b['grounded']], color=colors, alpha=0.5, label='Groundedness', bottom=0)
    axes[0, 0].set_title('Quality Metrics (Higher is Better)')
    axes[0, 0].set_ylim(0, 1.0)

    # Subplot 2: Latency
    axes[0, 1].bar(labels, [mean_a['latency_ms'], mean_b['latency_ms']], color=colors, alpha=0.7)
    axes[0, 1].plot(labels, [p95_lat_a, p95_lat_b], color='red', marker='o', linestyle='dashed', linewidth=2, label='p95 Latency')
    axes[0, 1].set_title('Latency (Lower is Better)')
    axes[0, 1].set_ylabel('Milliseconds (ms)')
    axes[0, 1].legend()

    # Subplot 3: Cost
    axes[1, 0].bar(labels, [mean_a['cost_idr'], mean_b['cost_idr']], color=['green', 'lightgreen'])
    axes[1, 0].set_title('Cost per Query (Lower is Better)')
    axes[1, 0].set_ylabel('IDR (Rp)')

    # Subplot 4: Refusal Rate
    axes[1, 1].pie([mean_a['refusal'], 1-mean_a['refusal']], labels=['Refused', 'Allowed'], autopct='%1.1f%%', colors=['red', 'lightgrey'])
    axes[1, 1].set_title('Refusal Rate (Both Variant)')

    plt.tight_layout()
    plt.savefig(dash_img)
    plt.close()
    
    print(f"✅ Berhasil men-generate gambar visualisasi ke {dash_img}")

if __name__ == "__main__":
    main()