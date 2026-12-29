import argparse, json
from src.document_parser import extract_text_from_path
from src.workflow import screen


def main():
    ap = argparse.ArgumentParser(description="AI Resume Screening Agent")
    ap.add_argument("--resume", required=True)
    ap.add_argument("--job-file", required=True)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()

    resume = extract_text_from_path(a.resume)
    job = open(a.job_file, encoding="utf-8").read()
    d = screen(resume, job)["decision"]

    if a.json:
        print(d.model_dump_json(indent=2))
    else:
        print(f"Score: {d.match_score:.0%}  Confidence: {d.confidence:.0%}")
        print(f"Recommendation: {d.recommendation}")
        print(f"Needs human review: {d.requires_human}")
        print(d.reasoning_summary)


if __name__ == "__main__":
    main()
