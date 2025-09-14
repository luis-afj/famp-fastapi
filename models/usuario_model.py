from sqlalchemy import Column, Integer, String, Boolean
from sqlalchemy.orm import relationship

from core.configs import settings

class UsuarioModel(settings.DBBaseModel):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    nome = Column(String(256), nullable=True)
    sobrenome = Column(String(256), nullable=True)
    email = Column(String(100), unique=True, index=True, nullable=False)
    senha = Column(String(255), nullable=False)
    is_admin = Column(Boolean, default=False)
    artigos = relationship(
        "ArtigoModel", 
        back_populates="criador", 
        cascade="all, delete-orphan", 
        lazy="joined", 
        uselist=True
    )
