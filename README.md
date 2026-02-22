# Resume Parser

Extracts structured information (name, email, skills) from PDF and Word resumes.

## Setup

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_sm
```

Copy the example env file and fill in GEMINI API key:

```bash
cp .env.example .env
```

## Usage

```python
from resume_parser import ResumeParserFramework, ResumeExtractor
from resume_parser.extractors import EmailExtractor, NameExtractor, SkillsExtractor

extractor = ResumeExtractor({
    "name": NameExtractor(),
    "email": EmailExtractor(),
    "skills": SkillsExtractor(),
})
framework = ResumeParserFramework(extractor)
result = framework.parse_resume("example/resume.pdf")
print(result.to_dict())
```

# Examples
There are three example resumes under the ``example/`` directory: 
- A simple word doc resume: ``example/resume.docx``
- A pdf resume with embedded text: ``example/resume.pdf`` 
- The same pdf resume without embedded text: ``example/resume_ocr.pdf`` 


## Sources
Example pdf resume taken from: https://www.guelphhumber.ca/sites/default/files/page_files/Sample_CV-new2.pdf

Example docx resume taken from: https://www.sbs.ox.ac.uk/sites/default/files/2019-01/cv-template.pdf
