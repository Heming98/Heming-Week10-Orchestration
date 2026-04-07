# Mini-Assignment 4: Orchestration (CrewAI)

## Pipeline Overview

This project implements a 2-stage orchestrated multi-crew pipeline on the topic:
**The impact of generative AI on undergraduate learning effectiveness**.

Stages:
1. **research** (Crew 1)  
   - Agent: `EdTech Researcher`  
   - Task: Produce structured research notes (benefits, risks, examples, metrics).
2. **analysis** (Crew 2)  
   - Agent: `Learning Strategy Analyst`  
   - Task: Use stage-1 output (`previous_result`) to produce a decision-oriented strategy memo.

The output of one crew is passed to the next via `crew.kickoff(inputs={...})`.

## Files

- `crews.py`: CrewAI agent/task/crew definitions and stage construction.
- `pipeline.py`: Orchestrator with sequential execution, retries, checkpointing, and resume logic.
- `checkpoint.json`: Checkpoint state written after each successful stage.
- `output.txt`: End-to-end execution log (includes retry + resume evidence).
- `requirements.txt`: Python dependencies.
- `prompt-log.md`: Complete AI chat history used during development.

## How to Run

1. Create and activate a virtual environment:
   - `python3 -m venv .venv`
   - `source .venv/bin/activate`
2. Install dependencies:
   - `pip install -r requirements.txt`
3. Set API config in `.env` (already ignored by git):
   - `DEEPSEEK_API_KEY=...`
   - `DEEPSEEK_MODEL=deepseek-chat`
   - `DEEPSEEK_API_BASE=https://api.deepseek.com`
4. Run pipeline:
   - `python pipeline.py`

## Resume After Failure

- The pipeline writes `checkpoint.json` after each completed stage.
- On re-run, stages already found in the checkpoint are skipped.
- Example behavior is shown in `output.txt`:
  - transient failure at `analysis` is retried and succeeds,
  - second run skips both completed stages.

## Reliability Features Implemented

- **Retry logic**: each stage retries up to 3 times with exponential delay.
- **Checkpointing**: stage outputs are persisted to JSON after success.
- **Resume logic**: completed stages are skipped on re-run.
- **Status logs**: each stage logs `STARTED`, `COMPLETED`, `FAILED`, and `SKIPPED`.

## Challenge and Solution

- **Challenge**: proving reliability features in a deterministic way.
- **Solution**: added optional `SIMULATE_TRANSIENT_FAILURE_STAGE` (used only for testing) so logs can clearly demonstrate retry behavior in `output.txt`.
