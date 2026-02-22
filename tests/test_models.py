from resume_parser.models import ResumeData


class TestResumeData:
    def test_defaults(self):
        data = ResumeData()
        assert data.name == ""
        assert data.email == ""
        assert data.skills == []

    def test_with_values(self):
        data = ResumeData(name="Jane", email="j@x.com", skills=["Python"])
        assert data.name == "Jane"
        assert data.email == "j@x.com"
        assert data.skills == ["Python"]

    def test_to_dict(self):
        data = ResumeData(name="Jane", email="j@x.com", skills=["Python", "SQL"])
        assert data.to_dict() == {
            "name": "Jane",
            "email": "j@x.com",
            "skills": ["Python", "SQL"],
        }

    def test_skills_default_not_shared(self):
        a = ResumeData()
        b = ResumeData()
        a.skills.append("Python")
        assert b.skills == []
