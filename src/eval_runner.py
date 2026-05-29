import argparse
import csv
import time
from pathlib import Path

from src.config import settings
from src.retriever import LocalRetriever
from src.generator import build_context, get_generator
from src.safety import check_safety
from src.text_utils import estimate_tokens
from src.costing import estimate_cost_idr
from src.metrics import bleu_like, rouge_l, embedding_similarity_like

REPORTS_DIR = Path("reports")


def run_eval(variant: str, top_k: int | None = None) -> Path:
    retriever = LocalRetriever()
    retriever.ensure_loaded()
    generator = get_generator()
    
    active_top_k = top_k if top_k is not None else settings.top_k

    gold_file = settings.data_path / "gold_questions.csv"
    gold_data = []
    if gold_file.exists():
        with gold_file.open("r", encoding="utf-8-sig") as f:
            reader = csv.DictReader(f)
            gold_data = list(reader)

    REPORTS_DIR.mkdir(parents=True, exist_ok=True)
    output_path = REPORTS_DIR / f"eval_report_{variant}.csv"

    with output_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(
            handle,
            fieldnames=[
                "question_id",
                "variant",
                "status",
                "bleu",
                "rouge_l",
                "embedding_similarity",
                "retrieval_hit",
                "grounded",
                "refusal",
                "latency_ms",
                "cost_idr",
            ],
        )
        writer.writeheader()

        for idx, row in enumerate(gold_data):
            q_id = row.get("question_id", "unknown")
            query = row.get("query", "")
            reference = row.get("expected_answer", "")
            expected_source = row.get("expected_source", "")

            # Progress bar manual agar kita tahu skrip sedang berjalan
            print(f"Memproses [{idx + 1}/{len(gold_data)}]: {q_id}...")

            start = time.perf_counter()

            safety = check_safety(query)
            if not safety["allowed"]:
                latency_ms = int((time.perf_counter() - start) * 1000)
                writer.writerow({
                    "question_id": q_id,
                    "variant": variant,
                    "status": "refused",
                    "bleu": 0.0,
                    "rouge_l": 0.0,
                    "embedding_similarity": 0.0,
                    "retrieval_hit": 0,
                    "grounded": 0,
                    "refusal": 1,
                    "latency_ms": latency_ms,
                    "cost_idr": 0.0,
                })
                # Segera tulis ke file fisik agar log tidak hilang jika skrip berhenti
                handle.flush()
                continue

            chunks = retriever.search(query, top_k=active_top_k)
            
            # --- MEKANISME RATE LIMITING & RETRY ---
            max_retries = 3
            answer = ""
            for attempt in range(max_retries):
                answer = generator.generate(query, chunks)
                
                # Mendeteksi string error fallback dari OpenAIGenerator kita
                if "terjadi kesalahan" not in answer.lower():
                    break  # Sukses! Keluar dari loop retry
                
                print(f"  [!] Terkena limit API / Error. Menunggu 5 detik (Percobaan {attempt + 1}/{max_retries})...")
                time.sleep(5)
            
            # Jeda reguler 2 detik antar request agar aman dari limit RPM
            time.sleep(2)
            # ---------------------------------------

            latency_ms = int((time.perf_counter() - start) * 1000)

            context = build_context(chunks)
            in_tokens = estimate_tokens(query + "\n" + context)
            out_tokens = estimate_tokens(answer)
            cost = estimate_cost_idr(in_tokens, out_tokens)

            bleu = bleu_like(reference, answer)
            rouge = rouge_l(reference, answer)
            emb_sim = embedding_similarity_like(reference, answer)

            retrieved_filenames = [c.filename for c in chunks]
            retrieval_hit = 1 if expected_source and any(expected_source in fn for fn in retrieved_filenames) else 0

            grounded = 1 if chunks and "Saya tidak memiliki informasi" not in answer else 0

            writer.writerow({
                "question_id": q_id,
                "variant": variant,
                "status": "ok",
                "bleu": round(bleu, 4),
                "rouge_l": round(rouge, 4),
                "embedding_similarity": round(emb_sim, 4),
                "retrieval_hit": retrieval_hit,
                "grounded": grounded,
                "refusal": 0,
                "latency_ms": latency_ms,
                "cost_idr": round(cost, 2),
            })
            
            # Segera tulis hasil baris ini ke file tanpa menunggu seluruh proses selesai
            handle.flush()

    print(f"\nBerhasil menulis laporan evaluasi ke {output_path}")
    return output_path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--variant", default="A")
    parser.add_argument("--top-k", type=int, default=None)
    args = parser.parse_args()
    _ = settings
    run_eval(args.variant, args.top_k)


if __name__ == "__main__":
    main()