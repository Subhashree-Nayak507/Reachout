from pydantic import BaseModel, Field


class DraftBody(BaseModel):
    subject: str = Field(min_length=1, max_length=200)
    body: str = Field(min_length=1, max_length=5000)


class DraftRequest(BaseModel):
    fresh: bool = False  


class StatusBody(BaseModel):
    status: str
    note: str = Field("", max_length=500)
