# Resume Maker Workflow using LangChain + LangGraph

A deterministic, modular resume-generation workflow built with LangChain + LangGraph.

## Workflow
1. Input Validation
2. JD Analysis
3. Candidate Profile Analysis
4. Professional Summary Generation
5. Skills Optimization
6. Experience Enhancement
7. Projects Generation
8. Certifications Organization
9. Final Resume Assembly

No autonomous agents are used.

## Setup

Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and add your Gemini API key.

```env
GOOGLE_API_KEY=your_key
MODEL_NAME=gemini-2.5-flash
```

## Run

```bash
python main.py
```

Or provide your own input JSON:

```bash
python main.py data/my_resume_input.json
```

Output:
`output/final_resume.json`

## Programmatic interface

```python
from app.workflow import run_resume_workflow

result = run_resume_workflow(input_data)
```

The returned object is JSON serializable and can later be wrapped by an API,
MCP tool, DOCX/PDF generator, ATS pipeline, or external client.

## Truthfulness

The workflow is explicitly instructed not to invent employers, degrees,
certifications, skills, technologies, dates, metrics, responsibilities,
projects, or achievements. It can only rewrite, organize, select, and
prioritize information supplied by the candidate.
