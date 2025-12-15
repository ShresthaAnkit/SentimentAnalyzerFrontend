from pydantic import BaseModel


class PreprocessRequest(BaseModel):
    text: str
    lowercase: bool = False
    remove_punctuations: bool = False
    remove_stopwords: bool = False


class PreprocessResponse(BaseModel):
    text: str
