import math
from collections import Counter

from src.text_utils import tokenize


def bleu_like(reference: str, candidate: str) -> float:
    # TODO(STAGE 2): Implement unigram precision with brevity penalty.
    ref_tokens = tokenize(reference)
    cand_tokens = tokenize(candidate)

    if not cand_tokens or not ref_tokens:
        return 0.0

    cand_counter = Counter(cand_tokens)
    ref_counter = Counter(ref_tokens)

    overlap = sum(min(count, ref_counter[token]) for token, count in cand_counter.items())
    precision = overlap / len(cand_tokens)

    c = len(cand_tokens)
    r = len(ref_tokens)
    bp = 1.0 if c > r else math.exp(1 - r / c)

    return bp * precision


def rouge_l(reference: str, candidate: str) -> float:
    # TODO(STAGE 2): Implement ROUGE-L using longest common subsequence.
    ref_tokens = tokenize(reference)
    cand_tokens = tokenize(candidate)

    if not cand_tokens or not ref_tokens:
        return 0.0

    m, n = len(ref_tokens), len(cand_tokens)
    
    dp = [[0] * (n + 1) for _ in range(m + 1)]

    for i in range(1, m + 1):
        for j in range(1, n + 1):
            if ref_tokens[i - 1] == cand_tokens[j - 1]:
                dp[i][j] = dp[i - 1][j - 1] + 1
            else:
                dp[i][j] = max(dp[i - 1][j], dp[i][j - 1])

    lcs_len = dp[m][n]

    precision = lcs_len / n
    recall = lcs_len / m

    if precision + recall == 0:
        return 0.0

    return (2 * precision * recall) / (precision + recall)


def meteor_like(reference: str, candidate: str) -> float:
    # TODO(STAGE 2): Implement simple F-score style METEOR approximation.
    ref_tokens = tokenize(reference)
    cand_tokens = tokenize(candidate)

    if not cand_tokens or not ref_tokens:
        return 0.0

    cand_counter = Counter(cand_tokens)
    ref_counter = Counter(ref_tokens)

    overlap = sum(min(cand_counter[t], ref_counter[t]) for t in cand_counter)

    if overlap == 0:
        return 0.0

    precision = overlap / len(cand_tokens)
    recall = overlap / len(ref_tokens)


    return (2 * precision * recall) / (precision + recall)


def embedding_similarity_like(reference: str, candidate: str) -> float:
    # TODO(STAGE 2): Use lexical cosine or real embedding cosine.

    ref_tokens = tokenize(reference)
    cand_tokens = tokenize(candidate)

    if not cand_tokens or not ref_tokens:
        return 0.0

    ref_counter = Counter(ref_tokens)
    cand_counter = Counter(cand_tokens)

    dot_product = sum(ref_counter[t] * cand_counter[t] for t in ref_counter)
    
    ref_mag = math.sqrt(sum(v ** 2 for v in ref_counter.values()))
    cand_mag = math.sqrt(sum(v ** 2 for v in cand_counter.values()))

    if ref_mag == 0 or cand_mag == 0:
        return 0.0

    return dot_product / (ref_mag * cand_mag)