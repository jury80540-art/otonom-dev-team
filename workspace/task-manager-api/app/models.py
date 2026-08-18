from pydantic import BaseModel, field_validator


class TaskCreate(BaseModel):
    title: str

    @field_validator("title")
    @classmethod
    def title_must_not_be_blank(cls, v: str) -> str:
        stripped = v.strip()
        if not stripped:
            raise ValueError("title boş veya yalnızca boşluk karakterlerinden oluşamaz")
        if len(stripped) > 500:
            raise ValueError("title 500 karakterden uzun olamaz")
        return stripped


class Task(BaseModel):
    id: str
    title: str
    completed: bool = False
