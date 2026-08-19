import json
import sys
from pathlib import Path

from app.workflow import run_resume_workflow


def main():
    input_path = Path(sys.argv[1]) if len(sys.argv) > 1 else Path("data/sample_input.json")

    if not input_path.exists():
        raise SystemExit(f"Input file not found: {input_path}")

    with input_path.open("r", encoding="utf-8") as f:
        input_data = json.load(f)

    result = run_resume_workflow(input_data)

    output_dir = Path("output")
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "final_resume.json"

    with output_path.open("w", encoding="utf-8") as f:
        json.dump(result, f, indent=2, ensure_ascii=False)

    print("\nResume workflow completed successfully.")
    print(f"Output: {output_path.resolve()}")
    print("\n--- PROFESSIONAL SUMMARY ---")
    print(result["professional_summary"])

    print("\n--- SKILLS ---")
    for category, skills in result["skills"].items():
        if skills:
            print(f"{category}: {', '.join(skills)}")

    print("\n--- PROJECTS ---")
    for project in result["projects"]:
        print(f"- {project['title']}: {project['description']}")

    print("\n--- CERTIFICATIONS ---")
    for cert in result["certifications"]:
        print(f"- {cert['name']}")


if __name__ == "__main__":
    main()
