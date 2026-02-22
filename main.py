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