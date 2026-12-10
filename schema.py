"""
schema.py - defines WHAT we want to pull out of a resume.

Pydantic models do two jobs for us:
  1. They describe the exact JSON shape we want (sent to the LLM).
  2. They validate the LLM's answer, so bad output fails loudly
     instead of silently ending up in our results.
"""
from typing import Optional

from pydantic import BaseModel, Field


class Experience(BaseModel):
    company: str
    title: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    description: Optional[str] = None


class Education(BaseModel):
    institution: str
    degree: Optional[str] = None
    year: Optional[str] = None


class Resume(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    location: Optional[str] = None
    summary: Optional[str] = None
    skills: list[str] = Field(default_factory=list)
    experience: list[Experience] = Field(default_factory=list)
    education: list[Education] = Field(default_factory=list)
