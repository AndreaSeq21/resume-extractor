from typing import Optional

from pydantic import BaseModel, Field

class Experience(BaseModel):
    company: str
    title: str
    start_date: Optional[str] = Field(None, description="Start month and year, e.g. Jun 2023")
    end_date: Optional[str] = Field(None, description="End month and year, or Present")
    description: Optional[str] = Field(None, description="One short sentence, max 20 words")


class Education(BaseModel):
    institution: str
    degree: Optional[str] = None
    year: Optional[str] = Field(None, description="Graduation year, e.g. 2021")


class Resume(BaseModel):
    name: str = Field(description="Full name of the candidate")
    email: Optional[str] = Field(None, description="Email address, e.g. name@example.com")
    phone: Optional[str] = Field(None, description="Phone number exactly as written")
    location: Optional[str] = Field(None, description="City and country")
    summary: Optional[str] = Field(None, description="The SUMMARY or OBJECTIVE section, copied as written")
    skills: list[str] = Field(default_factory=list, description="Every skill listed, one item per skill")
    experience: list[Experience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)