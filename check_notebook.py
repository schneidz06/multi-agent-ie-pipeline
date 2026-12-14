"""Offline smoke test of the original notebook functions; no API calls."""
import ast
import contextlib
import io
import json
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
notebook = json.loads((ROOT / "IE_pipeline_batch.ipynb").read_text(encoding="utf-8"))


def source(i):
    return "".join(notebook["cells"][i]["source"])


def main():
    scope = {"Path": Path}
    with contextlib.redirect_stdout(io.StringIO()):
        for idx in (7, 9, 11):
            exec(compile(source(idx), f"notebook_cell_{idx}", "exec"), scope)
        # Execute only declarations/imports from the batch cell, never its API loop.
        tree = ast.parse(source(13))
        declarations = [node for node in tree.body if isinstance(node, (ast.Import, ast.ImportFrom, ast.FunctionDef))]
        exec(compile(ast.Module(body=declarations, type_ignores=[]), "batch_functions", "exec"), scope)
    scope["MAX_ATTEMPTS"] = 3
    scope["STEPS"] = [("Gemini", "gemini", "step1_gemini"), ("Claude", "claude", "step2_claude"), ("GPT", "gpt", "step3_gpt")]
    table = "| Features | Target | Data points | Models and metrics | Problem type |\n|---|---|---|---|---|\n| A, B | PCE | 10 | RF: R2=0.8 | Regression |"
    response = "### 6. Summary\n" + table
    lines = scope["find_summary_table"](response)
    rows = scope["parse_markdown_table"](lines)
    assert len(rows) == 1 and rows[0]["Target"] == "PCE" and len(rows[0]) == 5
    prompt = scope["_build_prompt_text"]("Audit", table)
    assert table in prompt and scope["PROMPTS"][5] in prompt
    calls = []

    def fake_runner(name):
        def run(pdfs, instruction, previous):
            calls.append((name, previous))
            return response, {"model": name, "input_tokens": 10, "output_tokens": 10, "cost_usd": 0.0, "elapsed_s": 0.0}
        return run

    scope["RUNNERS"] = {name: (fake_runner(name), scope[key]) for name, key in (("gemini", "STEP1_INSTRUCTION"), ("claude", "STEP2_INSTRUCTION"), ("gpt", "STEP3_INSTRUCTION"))}
    with tempfile.TemporaryDirectory() as temp:
        path = Path(temp)
        source_file = path / "main_paper.pdf"
        # Bytes are only used for fingerprinting; this is not a real PDF.
        source_file.write_bytes(b"synthetic test bytes")
        scope["OUTPUT_DIR"] = path / "results"
        with contextlib.redirect_stdout(io.StringIO()):
            assert scope["run_one_paper"]("Paper_01", [source_file]) == "completed"
            assert [name for name, _ in calls] == ["gemini", "claude", "gpt"]
            assert calls[0][1] is None and calls[1][1] == table and calls[2][1] == table
            output = scope["OUTPUT_DIR"] / "Paper_01"
            assert json.loads((output / "step3_gpt.json").read_text())[0]["Target"] == "PCE"
            assert (output / "step3_gpt.csv").exists() and (output / "step3_gpt.meta.json").exists()
            scope["run_one_paper"]("Paper_01", [source_file])
            assert len(calls) == 3, "Checkpoint reuse should make no new calls"
            source_file.write_bytes(b"changed synthetic test bytes")
            scope["run_one_paper"]("Paper_01", [source_file])
            assert len(calls) == 6, "Changed source should invalidate checkpoints"
    print("PASS: prompt assembly, Markdown parsing, mocked three-stage handoff, CSV/JSON export, checkpoint reuse and invalidation.")


if __name__ == "__main__":
    main()
