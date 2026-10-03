"""
api/benchmark_latency.py
========================
High-resolution performance benchmark for the WorkFlowHub AI Assistant /chat pipeline.
Measures timing across all 9 stages using monotonic timers:
1. validation_ms
2. history_ms
3. query_rewrite_ms
4. embedding_ms
5. retrieval_ms
6. context_ms
7. generation_ms
8. other_ms
9. total_ms

Runs:
- Standalone queries ("How much does the Pro plan cost?")
- Conversational follow-ups (Turn 1: "How do I create a project?" -> Turn 2: "Where do I do that?")
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path
from typing import Any, Dict, List

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        getattr(sys.stdout, "reconfigure")(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        getattr(sys.stderr, "reconfigure")(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from fastapi.testclient import TestClient
from api.app import app


def parse_timings(res) -> Dict[str, Any]:
    header = res.headers.get("x-chat-timings")
    if header:
        return json.loads(header)
    return {}


def percentile(data: List[float], p: float) -> float:
    if not data:
        return 0.0
    sorted_data = sorted(data)
    idx = int(len(sorted_data) * p)
    idx = min(idx, len(sorted_data) - 1)
    return sorted_data[idx]


def run_benchmark():
    print("==================================================")
    print("STARTING /chat PIPELINE LATENCY BENCHMARK")
    print("==================================================")

    standalone_records: List[Dict[str, Any]] = []
    turn1_records: List[Dict[str, Any]] = []
    turn2_records: List[Dict[str, Any]] = []
    all_successful_records: List[Dict[str, Any]] = []

    iterations = 3

    with TestClient(app) as client:
        # Warmup query
        print("Executing pipeline warmup...")
        client.post("/chat", json={"message": "WorkFlowHub overview"})
        print("Warmup complete.\n")

        # ----------------------------------------------------
        # Benchmark 1: Standalone query ("How much does the Pro plan cost?")
        # ----------------------------------------------------
        print(f"--- Running Standalone Query ({iterations} iterations) ---")
        for i in range(1, iterations + 1):
            query = "How much does the Pro plan cost?"
            res = client.post("/chat", json={"message": query})
            assert res.status_code == 200, f"Request failed: {res.status_code}"
            t = parse_timings(res)
            standalone_records.append(t)
            all_successful_records.append(t)
            print(f"  Run {i}: total={t['total_ms']:.1f}ms | rewrite={t['query_rewrite_ms']:.1f}ms | embed={t['embedding_ms']:.1f}ms | retrieve={t['retrieval_ms']:.1f}ms | gen={t['generation_ms']:.1f}ms (used_history={t['used_history']})")

        # ----------------------------------------------------
        # Benchmark 2: Conversational follow-up (Turn 1 -> Turn 2)
        # ----------------------------------------------------
        print(f"\n--- Running Conversational Follow-up ({iterations} pairs) ---")
        for i in range(1, iterations + 1):
            # Turn 1
            query1 = "How do I create a project?"
            res1 = client.post("/chat", json={"message": query1})
            assert res1.status_code == 200
            t1 = parse_timings(res1)
            conv_id = res1.json()["conversation_id"]
            turn1_records.append(t1)
            all_successful_records.append(t1)

            # Turn 2: Follow-up using pronoun "that"
            query2 = "Where do I do that?"
            res2 = client.post("/chat", json={"conversation_id": conv_id, "message": query2})
            assert res2.status_code == 200
            t2 = parse_timings(res2)
            turn2_records.append(t2)
            all_successful_records.append(t2)

            print(f"  Pair {i}:")
            print(f"    Turn 1 (Standalone): total={t1['total_ms']:.1f}ms | rewrite={t1['query_rewrite_ms']:.1f}ms | embed={t1['embedding_ms']:.1f}ms | retrieve={t1['retrieval_ms']:.1f}ms | gen={t1['generation_ms']:.1f}ms (used_history={t1['used_history']})")
            print(f"    Turn 2 (Follow-up) : total={t2['total_ms']:.1f}ms | rewrite={t2['query_rewrite_ms']:.1f}ms | embed={t2['embedding_ms']:.1f}ms | retrieve={t2['retrieval_ms']:.1f}ms | gen={t2['generation_ms']:.1f}ms (used_history={t2['used_history']})")

    # ----------------------------------------------------
    # Statistical Aggregation
    # ----------------------------------------------------
    totals = [r["total_ms"] for r in all_successful_records]
    stages = [
        "validation_ms",
        "history_ms",
        "query_rewrite_ms",
        "embedding_ms",
        "retrieval_ms",
        "context_ms",
        "generation_ms",
        "other_ms",
    ]

    print("\n==================================================")
    print("BENCHMARK RESULTS SUMMARY")
    print("==================================================")
    print(f"Total Requests Analyzed: {len(all_successful_records)}")
    print(f"Minimum Total Latency : {min(totals):.1f} ms")
    print(f"Maximum Total Latency : {max(totals):.1f} ms")
    print(f"Average Total Latency : {statistics.mean(totals):.1f} ms")
    print(f"Median (p50) Latency  : {percentile(totals, 0.50):.1f} ms")
    print(f"95th % (p95) Latency  : {percentile(totals, 0.95):.1f} ms")

    print("\n--- AVERAGE LATENCY PER PIPELINE STAGE ---")
    for s in stages:
        avg_s = statistics.mean(r[s] for r in all_successful_records)
        pct = (avg_s / statistics.mean(totals)) * 100.0 if statistics.mean(totals) > 0 else 0
        print(f"  {s:<18}: {avg_s:7.1f} ms  ({pct:5.1f}%)")

    # Compare Standalone vs Follow-up
    standalone_totals = [r["total_ms"] for r in standalone_records + turn1_records]
    followup_totals = [r["total_ms"] for r in turn2_records]

    print("\n--- COMPARISON: STANDALONE VS FOLLOW-UP ---")
    print(f"Standalone Queries (N={len(standalone_totals)})  : Avg Total = {statistics.mean(standalone_totals):.1f} ms (Rewrite Avg = {statistics.mean(r['query_rewrite_ms'] for r in standalone_records + turn1_records):.1f} ms)")
    print(f"Follow-up Queries  (N={len(followup_totals)})  : Avg Total = {statistics.mean(followup_totals):.1f} ms (Rewrite Avg = {statistics.mean(r['query_rewrite_ms'] for r in turn2_records):.1f} ms)")
    print("==================================================")


if __name__ == "__main__":
    run_benchmark()
