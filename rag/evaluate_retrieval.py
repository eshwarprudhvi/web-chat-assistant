"""
rag/evaluate_retrieval.py
=========================
Expanded Retrieval Evaluation Benchmark comparing:
1. BM25 alone (BM25Okapi via rank-bm25)
2. Dense alone (Qdrant + Google Gemini models/gemini-embedding-001)
3. Hybrid RRF (Reciprocal Rank Fusion with k=60)

Evaluates:
- Recall@1
- Recall@3
- Recall@5
- MRR (Mean Reciprocal Rank)
- Category-level performance breakdown
- Diagnostic failure analysis for misses (Recall@5 = 0) and non-#1 ranks
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Set

# Ensure UTF-8 output on Windows consoles
if sys.platform == "win32":
    if hasattr(sys.stdout, "reconfigure"):
        getattr(sys.stdout, "reconfigure")(encoding="utf-8")
    if hasattr(sys.stderr, "reconfigure"):
        getattr(sys.stderr, "reconfigure")(encoding="utf-8")

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from rag.retriever import HybridRetriever

CHUNKS_PATH = PROJECT_ROOT / "rag" / "output" / "chunks" / "all_chunks.json"

# ==============================================================================
# BENCHMARK DATASET (50 Realistic Queries Across 12 Categories)
# Grounded strictly in actual indexed website chunks from all_chunks.json
# ==============================================================================
EVALUATION_DATASET: List[Dict[str, Any]] = [
    # 1. How-to / Procedural Questions
    {
        "category": "How-to / Procedural",
        "query": "How do I create a project?",
        "relevant_chunk_ids": [
            "resources_guides__2_creating_projects_and_sprints__04",
            "home__create_workspace_projects__11",
        ],
    },
    {
        "category": "How-to / Procedural",
        "query": "How do I invite team members and set permissions?",
        "relevant_chunk_ids": [
            "resources_guides__3_inviting_members_role_based_permi__05",
        ],
    },
    {
        "category": "How-to / Procedural",
        "query": "How to configure workspace settings and default timezone?",
        "relevant_chunk_ids": [
            "resources_guides__1_setting_up_your_workspace_organiz__03",
        ],
    },
    {
        "category": "How-to / Procedural",
        "query": "How do I track tasks and submit them for review?",
        "relevant_chunk_ids": [
            "resources_guides__4_tracking_tasks_and_submitting_rev__06",
        ],
    },
    {
        "category": "How-to / Procedural",
        "query": "How to set up two-factor authentication for my account?",
        "relevant_chunk_ids": [
            "resources_guides__1_two_factor_authentication_2fa_set__15",
        ],
    },
    {
        "category": "How-to / Procedural",
        "query": "How do I set capacity and WIP limits for a sprint?",
        "relevant_chunk_ids": [
            "resources_guides__2_setting_capacity_and_wip_limits__09",
        ],
    },

    # 2. Feature Questions
    {
        "category": "Features",
        "query": "Dynamic Kanban sprint planning and WIP limits",
        "relevant_chunk_ids": [
            "features__dynamic_kanban_sprint_planning__02",
            "home__dynamic_kanban_timeline_boards__04",
        ],
    },
    {
        "category": "Features",
        "query": "Team chat channels and unified project communication",
        "relevant_chunk_ids": [
            "features__team_channels_unified_communication__04",
            "features__team_channels_unified_communication__05",
            "home__cross_functional_team_collaboration__05",
        ],
    },
    {
        "category": "Features",
        "query": "Real-time productivity telemetry and velocity tracking",
        "relevant_chunk_ids": [
            "features__actionable_productivity_health_anal__06",
            "features__actionable_productivity_health_anal__07",
            "home__real_time_productivity_telemetry__06",
        ],
    },
    {
        "category": "Features",
        "query": "Native document previews and file versioning",
        "relevant_chunk_ids": [
            "features__native_document_previews__10",
            "resources_guides__2_file_previews_and_version_history__13",
        ],
    },
    {
        "category": "Features",
        "query": "Centralized project files and asset repository",
        "relevant_chunk_ids": [
            "features__centralized_project_files_assets__09",
            "home__centralized_project_file_repositori__08",
        ],
    },
    {
        "category": "Features",
        "query": "Workflow automation triggers and webhooks",
        "relevant_chunk_ids": [
            "home__workflow_automation_triggers__07",
        ],
    },

    # 3. Navigation Questions
    {
        "category": "Navigation",
        "query": "Where can I see all my projects?",
        "relevant_chunk_ids": [
            "resources_help__where_can_i_see_all_my_projects__03",
            "resources_help__where_can_i_see_all_my_projects__16",
        ],
    },
    {
        "category": "Navigation",
        "query": "Where can I find the productivity report?",
        "relevant_chunk_ids": [
            "resources_help__where_can_i_find_the_productivity_r__07",
            "resources_help__where_can_i_find_the_productivity_r__25",
        ],
    },
    {
        "category": "Navigation",
        "query": "Where are project files and attachments stored?",
        "relevant_chunk_ids": [
            "resources_help__where_are_project_files_stored__09",
            "resources_help__where_are_project_files_and_attachm__19",
        ],
    },
    {
        "category": "Navigation",
        "query": "Where can I see my team members directory?",
        "relevant_chunk_ids": [
            "resources_help__where_can_i_see_my_team_members__06",
        ],
    },
    {
        "category": "Navigation",
        "query": "Where can I find the assigned project manager?",
        "relevant_chunk_ids": [
            "resources_help__where_can_i_find_the_project_manage__13",
            "resources_help__where_can_i_find_the_project_manage__18",
        ],
    },

    # 4. Pricing Questions
    {
        "category": "Pricing",
        "query": "What features are included in the Starter plan?",
        "relevant_chunk_ids": [
            "pricing__starter__02",
            "home__starter__17",
        ],
    },
    {
        "category": "Pricing",
        "query": "What does the Pro plan offer?",
        "relevant_chunk_ids": [
            "pricing__pro__03",
            "home__pro_team__18",
        ],
    },
    {
        "category": "Pricing",
        "query": "What features come with Enterprise tier?",
        "relevant_chunk_ids": [
            "pricing__enterprise__04",
            "home__enterprise__19",
        ],
    },
    {
        "category": "Pricing",
        "query": "What payment methods are supported?",
        "relevant_chunk_ids": [
            "pricing__what_payment_methods_are_supported__08",
        ],
    },
    {
        "category": "Pricing",
        "query": "Do you offer non-profit or educational discounts?",
        "relevant_chunk_ids": [
            "pricing__do_you_offer_non_profit_or_educatio__09",
        ],
    },

    # 5. Account & Settings Questions
    {
        "category": "Account & Settings",
        "query": "Where can I change my password?",
        "relevant_chunk_ids": [
            "resources_help__where_can_i_change_my_password__04",
            "resources_help__where_can_i_change_my_password__22",
        ],
    },
    {
        "category": "Account & Settings",
        "query": "How do I update my profile information?",
        "relevant_chunk_ids": [
            "resources_help__how_do_i_update_my_profile__11",
            "resources_help__how_do_i_update_my_profile_informat__21",
        ],
    },
    {
        "category": "Account & Settings",
        "query": "How do I update my notification preferences?",
        "relevant_chunk_ids": [
            "resources_help__how_do_i_update_my_notification_pre__05",
            "resources_help__how_do_i_update_my_notification_pre__23",
        ],
    },
    {
        "category": "Account & Settings",
        "query": "Where can I check my billing information and invoices?",
        "relevant_chunk_ids": [
            "resources_help__where_can_i_check_my_billing_inform__10",
            "resources_help__where_can_i_check_my_billing_inform__28",
        ],
    },

    # 6. Security & Compliance Questions
    {
        "category": "Security & Compliance",
        "query": "Enterprise security SOC-2 compliance",
        "relevant_chunk_ids": [
            "home__enterprise_security_soc_2_complianc__09",
            "resources_guides__enterprise_security_2fa_and_audit_l__14",
        ],
    },
    {
        "category": "Security & Compliance",
        "query": "Audit log and versioning compliance",
        "relevant_chunk_ids": [
            "features__audit_log_versioning__12",
        ],
    },
    {
        "category": "Security & Compliance",
        "query": "Managing active login sessions and session security",
        "relevant_chunk_ids": [
            "resources_guides__2_managing_active_login_sessions__16",
        ],
    },
    {
        "category": "Security & Compliance",
        "query": "Company security values and data encryption standards",
        "relevant_chunk_ids": [
            "about__uncompromising_security__06",
        ],
    },

    # 7. Help & FAQ Questions
    {
        "category": "Help & FAQ",
        "query": "How do I see tasks for a specific project?",
        "relevant_chunk_ids": [
            "resources_help__how_do_i_view_tasks_for_a_specific__17",
        ],
    },
    {
        "category": "Help & FAQ",
        "query": "How do I see tasks for the Website Redesign project?",
        "relevant_chunk_ids": [
            "resources_help__how_do_i_see_tasks_for_the_website__08",
        ],
    },
    {
        "category": "Help & FAQ",
        "query": "Where can I see upcoming deadlines and deliverables?",
        "relevant_chunk_ids": [
            "resources_help__where_can_i_see_upcoming_deadlines__12",
        ],
    },
    {
        "category": "Help & FAQ",
        "query": "Where can I view completed tasks across projects?",
        "relevant_chunk_ids": [
            "resources_help__where_can_i_view_completed_tasks__14",
        ],
    },

    # 8. Resource & Guide Questions
    {
        "category": "Resource & Guides",
        "query": "Backlog grooming and priority matrix guide",
        "relevant_chunk_ids": [
            "resources_guides__1_backlog_grooming_and_priority_mat__08",
        ],
    },
    {
        "category": "Resource & Guides",
        "query": "Monitoring burndown and productivity reports playbook",
        "relevant_chunk_ids": [
            "resources_guides__3_monitoring_burndown_and_productiv__10",
        ],
    },
    {
        "category": "Resource & Guides",
        "query": "Navigating project files and asset repository guide",
        "relevant_chunk_ids": [
            "resources_guides__1_navigating_project_files__12",
        ],
    },
    {
        "category": "Resource & Guides",
        "query": "Quickstart guide from signup to first sprint in 10 minutes",
        "relevant_chunk_ids": [
            "resources_guides__workflowhub_quickstart_from_signup__02",
        ],
    },

    # 9. Semantic Paraphrases
    {
        "category": "Semantic Paraphrases",
        "query": "Where do I go to start a new project?",
        "relevant_chunk_ids": [
            "resources_guides__2_creating_projects_and_sprints__04",
            "home__create_workspace_projects__11",
        ],
    },
    {
        "category": "Semantic Paraphrases",
        "query": "Can I upgrade or downgrade my tier later?",
        "relevant_chunk_ids": [
            "pricing__can_i_switch_plans_later__07",
        ],
    },
    {
        "category": "Semantic Paraphrases",
        "query": "Who is the Chief Technology Officer or founder of WorkFlowHub?",
        "relevant_chunk_ids": [
            "about__alex_morgan__08",
            "about__sarah_chen__09",
            "about__leadership_team__07",
        ],
    },
    {
        "category": "Semantic Paraphrases",
        "query": "How can I speak with customer support on the phone?",
        "relevant_chunk_ids": [
            "contact__call_us_directly__05",
            "contact__direct_support_channels__02",
        ],
    },

    # 10. Keyword-oriented Queries
    {
        "category": "Keyword-oriented",
        "query": "SOC-2 Single Sign-On SAML 2.0",
        "relevant_chunk_ids": [
            "pricing__enterprise__04",
            "home__enterprise_security_soc_2_complianc__09",
        ],
    },
    {
        "category": "Keyword-oriented",
        "query": "Burndown telemetry velocity snapshot",
        "relevant_chunk_ids": [
            "features__sprint_4_velocity_snapshot__08",
            "resources_guides__3_monitoring_burndown_and_productiv__10",
        ],
    },
    {
        "category": "Keyword-oriented",
        "query": "San Francisco HQ London office hubs",
        "relevant_chunk_ids": [
            "about__san_francisco_hq__17",
            "about__london_office__19",
            "about__global_headquarters_hubs__16",
        ],
    },

    # 11. Natural Conversational Queries
    {
        "category": "Natural Conversational",
        "query": "I want to create a new project. How do I do that?",
        "relevant_chunk_ids": [
            "resources_guides__2_creating_projects_and_sprints__04",
            "home__create_workspace_projects__11",
        ],
    },
    {
        "category": "Natural Conversational",
        "query": "Could you tell me how much the Starter plan costs?",
        "relevant_chunk_ids": [
            "pricing__starter__02",
            "home__starter__17",
        ],
    },
    {
        "category": "Natural Conversational",
        "query": "I need to contact your sales team about a partnership",
        "relevant_chunk_ids": [
            "contact__email_sales_partnerships__03",
        ],
    },

    # 12. Short Queries
    {
        "category": "Short Queries",
        "query": "Create project",
        "relevant_chunk_ids": [
            "resources_guides__2_creating_projects_and_sprints__04",
            "home__create_workspace_projects__11",
        ],
    },
    {
        "category": "Short Queries",
        "query": "Starter pricing",
        "relevant_chunk_ids": [
            "pricing__starter__02",
            "home__starter__17",
        ],
    },
]


def validate_dataset_quality(dataset: List[Dict[str, Any]], all_chunk_ids: Set[str]) -> None:
    """
    Validates dataset integrity before running the benchmark (Task 8):
    - Every ground-truth chunk ID exists in all_chunks.json.
    - No duplicate queries.
    - Every query has a non-empty category.
    - Every query has at least one relevant chunk ID.
    - No benchmark query references nonexistent website content.
    """
    seen_queries: Set[str] = set()

    for i, item in enumerate(dataset, 1):
        q = item.get("query", "").strip()
        cat = item.get("category", "").strip()
        targets = item.get("relevant_chunk_ids", [])

        if not q:
            raise ValueError(f"Benchmark error: Query #{i} is empty.")
        if not cat:
            raise ValueError(f"Benchmark error: Query '{q}' lacks a category.")
        if not targets:
            raise ValueError(f"Benchmark error: Query '{q}' has no relevant chunk IDs.")

        q_lower = q.lower()
        if q_lower in seen_queries:
            raise ValueError(f"Benchmark error: Duplicate query detected: '{q}'.")
        seen_queries.add(q_lower)

        missing_ids = [cid for cid in targets if cid not in all_chunk_ids]
        if missing_ids:
            raise ValueError(
                f"Benchmark error: Query '{q}' references nonexistent chunk IDs: {missing_ids}"
            )


def evaluate_system(
    retrieved_chunk_ids_per_query: List[List[str]],
    ground_truth_per_query: List[List[str]],
) -> Dict[str, float]:
    """Compute Recall@1, Recall@3, Recall@5, and MRR."""
    num_queries = len(ground_truth_per_query)
    if num_queries == 0:
        return {"recall@1": 0.0, "recall@3": 0.0, "recall@5": 0.0, "mrr": 0.0}

    recall_at_1 = 0
    recall_at_3 = 0
    recall_at_5 = 0
    reciprocal_ranks = []

    for retrieved, targets in zip(retrieved_chunk_ids_per_query, ground_truth_per_query):
        target_set = set(targets)

        # Recall @ 1
        if any(cid in target_set for cid in retrieved[:1]):
            recall_at_1 += 1

        # Recall @ 3
        if any(cid in target_set for cid in retrieved[:3]):
            recall_at_3 += 1

        # Recall @ 5
        if any(cid in target_set for cid in retrieved[:5]):
            recall_at_5 += 1

        # MRR
        rr = 0.0
        for rank_0, cid in enumerate(retrieved):
            if cid in target_set:
                rr = 1.0 / (rank_0 + 1)
                break
        reciprocal_ranks.append(rr)

    return {
        "recall@1": recall_at_1 / num_queries,
        "recall@3": recall_at_3 / num_queries,
        "recall@5": recall_at_5 / num_queries,
        "mrr": sum(reciprocal_ranks) / num_queries,
    }


def main() -> None:
    # 1. Load Chunks for Verification & Section Lookup
    if not CHUNKS_PATH.exists():
        raise FileNotFoundError(f"Missing all_chunks.json at: {CHUNKS_PATH}")
    with open(CHUNKS_PATH, "r", encoding="utf-8") as f:
        all_chunks = json.load(f)

    all_chunk_ids = {c["chunk_id"] for c in all_chunks}
    chunk_titles = {c["chunk_id"]: c.get("section_title", "Unknown") for c in all_chunks}

    # 2. Validate Dataset Quality (Task 8)
    print("==================================================")
    print("Validating Evaluation Dataset Quality...")
    validate_dataset_quality(EVALUATION_DATASET, all_chunk_ids)
    print(f"Dataset validated successfully: {len(EVALUATION_DATASET)} unique, grounded queries.")
    print("==================================================")

    # 3. Run Benchmark Retrieval
    retriever = HybridRetriever()

    categories: List[str] = []
    bm25_retrieved: List[List[str]] = []
    dense_retrieved: List[List[str]] = []
    hybrid_retrieved: List[List[str]] = []
    ground_truths: List[List[str]] = []

    print("\nExecuting Retrieval on 50 Benchmark Queries...")
    try:
        for idx, item in enumerate(EVALUATION_DATASET, 1):
            q = item["query"]
            cat = item["category"]
            targets = item["relevant_chunk_ids"]

            categories.append(cat)
            ground_truths.append(targets)

            # Retrieve top 5 for each explicit mode using unified search API
            b_res = retriever.search(q, mode="bm25", top_k=5)
            d_res = retriever.search(q, mode="dense", top_k=5)
            h_res = retriever.search(q, mode="hybrid", top_k=5, bm25_top_k=10, dense_top_k=10)

            bm25_retrieved.append([r.chunk_id for r in b_res])
            dense_retrieved.append([r.chunk_id for r in d_res])
            hybrid_retrieved.append([r.chunk_id for r in h_res])

            # Quick status indicator
            top_hit = h_res[0].chunk_id if h_res else "None"
            hit_symbol = "✓" if any(cid in targets for cid in [top_hit]) else "•"
            print(f"  [{hit_symbol}] Q{idx:02d} [{cat}]: {q[:50]:<50} → Top 1: {top_hit}")

    finally:
        retriever.close()

    # 4. Overall Metrics (Task 4)
    bm25_all = evaluate_system(bm25_retrieved, ground_truths)
    dense_all = evaluate_system(dense_retrieved, ground_truths)
    hybrid_all = evaluate_system(hybrid_retrieved, ground_truths)

    print("\n==================================================")
    print("OVERALL RETRIEVAL EVALUATION")
    print("==================================================")
    print(f"Queries evaluated: {len(EVALUATION_DATASET)}\n")
    print(f"{'Method':<16} {'Recall@1':<12} {'Recall@3':<12} {'Recall@5':<12} {'MRR':<10}")
    print("-" * 54)
    print(
        f"{'BM25':<16} {bm25_all['recall@1'] * 100:>7.1f}%    {bm25_all['recall@3'] * 100:>7.1f}%    {bm25_all['recall@5'] * 100:>7.1f}%   {bm25_all['mrr']:>7.4f}"
    )
    print(
        f"{'Dense':<16} {dense_all['recall@1'] * 100:>7.1f}%    {dense_all['recall@3'] * 100:>7.1f}%    {dense_all['recall@5'] * 100:>7.1f}%   {dense_all['mrr']:>7.4f}"
    )
    print(
        f"{'Hybrid RRF':<16} {hybrid_all['recall@1'] * 100:>7.1f}%    {hybrid_all['recall@3'] * 100:>7.1f}%    {hybrid_all['recall@5'] * 100:>7.1f}%   {hybrid_all['mrr']:>7.4f}"
    )
    print("=" * 54)

    # 5. Breakdown by Query Type / Category (Task 5)
    print("\n==================================================")
    print("CATEGORY BREAKDOWN")
    print("==================================================")
    print(f"{'Category':<26} {'Method':<12} {'Recall@1':<10} {'Recall@5':<10} {'MRR':<8}")
    print("-" * 70)

    unique_categories = sorted(list(set(categories)))
    for cat in unique_categories:
        cat_indices = [i for i, c in enumerate(categories) if c == cat]
        c_gt = [ground_truths[i] for i in cat_indices]
        c_b = [bm25_retrieved[i] for i in cat_indices]
        c_d = [dense_retrieved[i] for i in cat_indices]
        c_h = [hybrid_retrieved[i] for i in cat_indices]

        m_b = evaluate_system(c_b, c_gt)
        m_d = evaluate_system(c_d, c_gt)
        m_h = evaluate_system(c_h, c_gt)

        print(f"{cat:<26} {'BM25':<12} {m_b['recall@1']*100:>6.1f}%    {m_b['recall@5']*100:>6.1f}%    {m_b['mrr']:>6.4f}")
        print(f"{'':<26} {'Dense':<12} {m_d['recall@1']*100:>6.1f}%    {m_d['recall@5']*100:>6.1f}%    {m_d['mrr']:>6.4f}")
        print(f"{'':<26} {'Hybrid RRF':<12} {m_h['recall@1']*100:>6.1f}%    {m_h['recall@5']*100:>6.1f}%    {m_h['mrr']:>6.4f}")
        print("-" * 70)

    # 6. Detailed Failure Analysis (Task 6)
    print("\n==================================================")
    print("DIAGNOSTIC FAILURE ANALYSIS (Recall@5 Failures)")
    print("==================================================")

    methods = [("BM25", bm25_retrieved), ("Dense", dense_retrieved), ("Hybrid RRF", hybrid_retrieved)]
    found_any_failure = False

    for method_name, ret_list in methods:
        method_failures = []
        for i, (ret, targets) in enumerate(zip(ret_list, ground_truths)):
            target_set = set(targets)
            if not any(cid in target_set for cid in ret[:5]):
                method_failures.append((i, EVALUATION_DATASET[i], ret))

        if method_failures:
            found_any_failure = True
            print(f"\n--- {method_name} Misses (Failed Recall@5, Total: {len(method_failures)}) ---")
            for idx, item, ret in method_failures:
                print(f"Query [{item['category']}]: \"{item['query']}\"")
                print(f"  Expected Relevant Chunk(s): {item['relevant_chunk_ids']}")
                print(f"  Retrieved Top 5 IDs:")
                for r_idx, r_cid in enumerate(ret[:5], 1):
                    t = chunk_titles.get(r_cid, "Unknown")
                    print(f"    {r_idx}. {r_cid} ({t})")
                print()
        else:
            print(f"\n--- {method_name}: 0 failures at Recall@5 (100% Top-5 coverage) ---")

    # 7. Non-#1 Ranks Diagnostics (Task 6)
    print("\n==================================================")
    print("RANK POSITION DIAGNOSTICS (Found in Top-5 but Rank > 1)")
    print("==================================================")
    for method_name, ret_list in methods:
        suboptimal = []
        for i, (ret, targets) in enumerate(zip(ret_list, ground_truths)):
            target_set = set(targets)
            first_rank = None
            for r_idx, cid in enumerate(ret[:5], 1):
                if cid in target_set:
                    first_rank = r_idx
                    break
            if first_rank and first_rank > 1:
                suboptimal.append((i, EVALUATION_DATASET[i], first_rank))

        print(f"\n{method_name}: {len(suboptimal)} queries surfaced relevant chunk at Rank 2-5:")
        for idx, item, rank in suboptimal:
            print(f"  • Rank {rank} | [{item['category']}] \"{item['query']}\"")

    # 8. Method Comparison Summary (Task 7)
    total_q = len(EVALUATION_DATASET)
    print("\n==================================================")
    print("METHOD COMPARISON SUMMARY (Factual Observations)")
    print("==================================================")
    print(f"• BM25 retrieved a relevant chunk at rank 1 for {bm25_all['recall@1']*100:.1f}% of queries ({int(bm25_all['recall@1']*total_q)}/{total_q}).")
    print(f"• BM25 retrieved a relevant chunk within the top 5 for {bm25_all['recall@5']*100:.1f}% of queries ({int(bm25_all['recall@5']*total_q)}/{total_q}).")
    print(f"• Dense retrieved a relevant chunk at rank 1 for {dense_all['recall@1']*100:.1f}% of queries ({int(dense_all['recall@1']*total_q)}/{total_q}).")
    print(f"• Dense retrieved a relevant chunk within the top 5 for {dense_all['recall@5']*100:.1f}% of queries ({int(dense_all['recall@5']*total_q)}/{total_q}).")
    print(f"• Hybrid RRF retrieved a relevant chunk at rank 1 for {hybrid_all['recall@1']*100:.1f}% of queries ({int(hybrid_all['recall@1']*total_q)}/{total_q}).")
    print(f"• Hybrid RRF retrieved a relevant chunk within the top 5 for {hybrid_all['recall@5']*100:.1f}% of queries ({int(hybrid_all['recall@5']*total_q)}/{total_q}).")
    print("==================================================")


if __name__ == "__main__":
    main()
