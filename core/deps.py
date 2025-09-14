from typing import AsyncGenerator, List, Optional

from fastapi import Depends, HTTPException, status
from jose import jwt, JWTError

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from pydantic import BaseModel

from core.database import Session
from core.auth import oauth2_schema
from core.configs import settings
from models.usuario_model import UsuarioModel


class TokenData(BaseModel):
    user_id: Optional[str] = None
    
    
async def get_session() -> AsyncGenerator:
    session: AsyncSession = Session()    
    try:
        yield session
    finally:
        await session.close()
        
        
async def get_usuario_logado(
    db: AsyncSession = Depends(get_session),
    token: str = Depends(oauth2_schema)
) -> UsuarioModel:
    
    credenciais_invalidas = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail='Não foi possível validar as credenciais',
        headers={'WWW-Authenticate': 'Bearer'}
    )
    
    try:
        payload = jwt.decode(
            token,
            settings.JWT_SECRET,
            algorithms=[settings.ALGORITHM],
            options={'verify_aud': False}
        )
        
        user_id: str = payload.get('sub')
        if user_id is None:
            raise credenciais_invalidas
        token_data = TokenData(user_id=user_id)
        
    except JWTError:
        raise credenciais_invalidas
    
    async with db as session:
        query = select(UsuarioModel).filter(UsuarioModel.id == token_data.user_id)
        result = await session.execute(query)
        usuario: UsuarioModel = result.scalars().unique().one_or_none()
        if usuario is None:
            raise credenciais_invalidas
        return usuario