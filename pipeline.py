import json
import os
import time
from datetime import datetime
from typing import Dict, List

from crews import get_pipeline_stages

_simulated_failures = set()


def log(stage: str, status: str, message: str = "") -> None:
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    suffix = f" | {message}" if message else ""
    print(f"[{ts}] [{status}] {stage}{suffix}")


def load_checkpoint(checkpoint_path: str) -> Dict[str, str]:
    if not os.path.exists(checkpoint_path):
        return {}
    try:
        with open(checkpoint_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict):
            return data
    except (json.JSONDecodeError, OSError):
        pass
    return {}


def save_checkpoint(checkpoint_path: str, state: Dict[str, str]) -> None:
    temp_path = f"{checkpoint_path}.tmp"
    with open(temp_path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=True)
    os.replace(temp_path, checkpoint_path)


def run_pipeline(
    stages: List[Dict[str, object]],
    checkpoint_path: str = "checkpoint.json",
    max_retries: int = 3,
    retry_delay_seconds: int = 2,
) -> Dict[str, str]:
    state = load_checkpoint(checkpoint_path)
    previous_result = ""

    if state:
        # If resuming, seed previous_result from the latest completed stage.
        for stage in stages:
            name = str(stage["name"])
            if name in state:
                previous_result = state[name]

    for stage in stages:
        stage_name = str(stage["name"])
        crew = stage["crew"]

        if stage_name in state:
            log(stage_name, "SKIPPED", "already completed in checkpoint")
            previous_result = state[stage_name]
            continue

        log(stage_name, "STARTED")
        inputs = {"previous_result": previous_result} if previous_result else {}

        for attempt in range(1, max_retries + 1):
            try:
                simulated_stage = os.getenv("SIMULATE_TRANSIENT_FAILURE_STAGE", "").strip()
                if simulated_stage == stage_name and stage_name not in _simulated_failures:
                    _simulated_failures.add(stage_name)
                    raise RuntimeError("Simulated transient failure for reliability testing.")

                result = crew.kickoff(inputs=inputs)
                result_text = str(result)
                state[stage_name] = result_text
                save_checkpoint(checkpoint_path, state)
                previous_result = result_text
                log(stage_name, "COMPLETED", f"attempt {attempt}/{max_retries}")
                break
            except Exception as exc:
                log(stage_name, "FAILED", f"attempt {attempt}/{max_retries}: {exc}")
                if attempt == max_retries:
                    raise RuntimeError(
                        f"Stage '{stage_name}' failed after {max_retries} retries."
                    ) from exc
                sleep_seconds = retry_delay_seconds ** attempt
                time.sleep(sleep_seconds)

    return state


if __name__ == "__main__":
    pipeline_stages = get_pipeline_stages()
    final_state = run_pipeline(pipeline_stages, checkpoint_path="checkpoint.json")
    print("\nPipeline finished. Completed stages:")
    for key in final_state:
        print(f"- {key}")
