from pydantic import BaseModel

class Quote(BaseModel):
    ativo: str
    ultimo: str
    variacao: str
    hora: str