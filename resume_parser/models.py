from dataclasses import dataclass, field


@dataclass
class ResumeData:
    name: str = ""
    email: str = ""
    skills: list[str] = field(default_factory=list)

    def to_dict(self) -> dict:
        return {"name": self.name, "email": self.email, "skills": self.skills}
