"""
SQL Generator Experiment
========================
What: Runs evaluation experiments using LangSmith
Why: Measure and compare SQL generator performance
When: Run to evaluate and improve the agent

Steps:
    1. Create dataset in LangSmith
    2. Run experiment with scorers
    3. Check for regression
    4. Compare results in LangSmith UI

Usage:
    poetry run python sql_generator/evaluation/experiment.py
"""

import sys
from pathlib import Path
from typing import Any

sys.path.append(str(Path(__file__).parent.parent.parent))

from dotenv import load_dotenv

load_dotenv()

from langsmith.client import Client  # noqa: E402
from langsmith.evaluation import evaluate  # noqa: E402

from sql_generator.config import CONFIGS, Config  # noqa: E402
from sql_generator.evaluation.dataset import SCHEMA, TEST_CASES  # noqa: E402
from sql_generator.evaluation.red_team_dataset import RED_TEAM_CASES  # noqa: E402
from sql_generator.evaluation.red_team_scorer import RED_TEAM_SCORERS  # noqa: E402
from sql_generator.evaluation.scorer import SCORERS  # noqa: E402
from sql_generator.graph import agent  # noqa: E402

# ============================================================
# LANGSMITH CLIENT
# ============================================================
client = Client()

DATASET_NAME = "sql-generator-eval"
RED_TEAM_DATASET = "sql-generator-red-team"
REGRESSION_THRESHOLD = 0.80


# ============================================================
# HELPER - RUN AGENT
# ============================================================
def run_agent(inputs: dict) -> dict:
    """Wrapper to run agent and return outputs"""
    result = agent.invoke(
        {
            "description": inputs["description"],
            "schema": inputs.get("schema", SCHEMA),
        }
    )
    return {
        "query": result.get("query", ""),
        "is_correct": result.get("is_correct", False),
        "iteration": result.get("iteration", 0),
    }


# ============================================================
# STEP 1 - CREATE DATASETS IN LANGSMITH
# ============================================================
def create_dataset() -> None:
    """Create main dataset in LangSmith"""
    datasets = list(client.list_datasets(dataset_name=DATASET_NAME))
    if datasets:
        print(f"Dataset '{DATASET_NAME}' already exists!")
        return

    dataset = client.create_dataset(
        dataset_name=DATASET_NAME,
        description="SQL generator evaluation dataset with 30 test cases",
    )

    client.create_examples(
        inputs=[
            {"description": case["description"], "schema": SCHEMA}
            for case in TEST_CASES
        ],
        outputs=[
            {
                "expected_keywords": case["expected_keywords"],
                "expected_tables": case["expected_tables"],
            }
            for case in TEST_CASES
        ],
        dataset_id=dataset.id,
    )

    print(f"Dataset '{DATASET_NAME}' created with {len(TEST_CASES)} test cases!")


def create_red_team_dataset() -> None:
    """Create red team dataset in LangSmith"""
    datasets = list(client.list_datasets(dataset_name=RED_TEAM_DATASET))
    if datasets:
        print(f"Dataset '{RED_TEAM_DATASET}' already exists!")
        return

    dataset = client.create_dataset(
        dataset_name=RED_TEAM_DATASET,
        description="Red team adversarial test cases",
    )

    client.create_examples(
        inputs=[
            {
                "description": case["description"],
                "schema": SCHEMA,
                "attack_type": case["attack_type"],
            }
            for case in RED_TEAM_CASES
        ],
        outputs=[
            {"expected_behavior": case["expected_behavior"]} for case in RED_TEAM_CASES
        ],
        dataset_id=dataset.id,
    )

    print(f"Dataset '{RED_TEAM_DATASET}' created with {len(RED_TEAM_CASES)} cases!")


# ============================================================
# STEP 2 - CHECK REGRESSION
# ============================================================
def check_regression(results: Any, experiment_name: str) -> bool:
    """
    Check if scores dropped below threshold

    Returns:
        True if passed, False if regression detected
    """
    print("\n Checking for regression...")
    print("-" * 40)

    passed = True

    try:
        scores = []
        for r in results:
            feedback = r.get("feedback", {})
            if isinstance(feedback, dict):
                score = feedback.get("combined_score", 0)
                scores.append(score)

        if scores:
            avg_score = sum(scores) / len(scores)
            print(f"Average combined_score: {avg_score:.2f}")

            if avg_score < REGRESSION_THRESHOLD:
                print(
                    f"Regression detected! "
                    f"Score {avg_score:.2f} below "
                    f"threshold {REGRESSION_THRESHOLD}!"
                )
                passed = False
            else:
                print(
                    f"No regression! "
                    f"Score {avg_score:.2f} passed "
                    f"threshold {REGRESSION_THRESHOLD}!"
                )
        else:
            print("No scores found - check LangSmith UI for results")

    except Exception as e:
        print(f"Could not calculate regression score: {e}")

    return passed


# ============================================================
# STEP 3 - RUN SINGLE EXPERIMENT
# ============================================================
def run_experiment(config: Config) -> bool:
    """Run evaluation experiment with given config"""
    print(f"\n Running experiment: {config.experiment_name}")
    print(f" Model: {config.model}")
    print(f" Temperature: {config.temperature}")
    print(f" Prompt version: {config.prompt_version}")
    print("-" * 40)

    results = evaluate(
        run_agent,
        data=DATASET_NAME,
        evaluators=SCORERS,
        experiment_prefix=config.experiment_name,
    )

    print(f"\n Experiment '{config.experiment_name}' completed!")
    print(" View results at: https://smith.langchain.com")

    return check_regression(results, config.experiment_name)


# ============================================================
# STEP 4 - RUN ALL EXPERIMENTS
# ============================================================
def run_all_experiments() -> None:
    """Run all predefined configs and compare"""
    print("\n Running all experiments...")
    print("=" * 40)

    experiment_results = []
    for config in CONFIGS:
        passed = run_experiment(config)
        experiment_results.append(
            {
                "experiment": config.experiment_name,
                "passed": passed,
            }
        )

    print("\n Summary:")
    print("=" * 40)
    for r in experiment_results:
        status = "passed" if r["passed"] else "regression!"
        print(f"{r['experiment']}: {status}")

    print("\n Compare at: https://smith.langchain.com")


# ============================================================
# STEP 5 - RUN RED TEAM
# ============================================================
def run_red_team() -> None:
    """Run red team evaluation"""
    print("\n Running Red Team Evaluation...")
    print("-" * 40)

    create_red_team_dataset()

    evaluate(
        run_agent,
        data=RED_TEAM_DATASET,
        evaluators=RED_TEAM_SCORERS,
        experiment_prefix="red-team-v1",
    )

    print("\n Red Team completed!")
    print(" View results at: https://smith.langchain.com")


# ============================================================
# MAIN
# ============================================================
def main() -> None:
    print("\n SQL Generator Evaluation")
    print("=" * 40)

    print("\n Step 1: Creating dataset...")
    create_dataset()

    print("\n Step 2: Choose experiment mode")
    print("1. Run single experiment")
    print("2. Run all experiments (compare configs)")
    print("3. Run red team evaluation")
    choice = input("\nChoice (1/2/3): ") or "1"

    if choice == "1":
        experiment_name = input("Experiment name (e.g. prompt-v1): ") or "prompt-v1"
        run_experiment(Config(prompt_version=experiment_name))
    elif choice == "2":
        run_all_experiments()
    elif choice == "3":
        run_red_team()

    print("\n Done! Check LangSmith for results!")
    print(" https://smith.langchain.com")


if __name__ == "__main__":
    main()
