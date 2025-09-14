from typing import List, Optional, Any
from fastapi import APIRouter, HTTPException, Depends, status, Response
from fastapi.security import OAuth2PasswordRequestForm
from fastapi.responses import JSONResponse

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from models.usuario_model import UsuarioModel
from schemas.usuario_schema import UsuarioSchemaBase, UsuarioSchemaCreate, UsuarioSchemaArigos, UsuarioSchemaUp
from core.deps import get_session, get_usuario_logado
from core.security import gerar_hash_senha
from core.auth import autenticar_usuario, criar_token_acesso

router = APIRouter()

@router.post('/logado', response_model=UsuarioSchemaBase, status_code=status.HTTP_200_OK)
def get_logged_user(usuario_logado: UsuarioModel = Depends(get_usuario_logado)):
    return usuario_logado


@router.post('/signup', status_code=status.HTTP_201_CREATED, response_model=UsuarioSchemaBase)
async def post_usuario(usuario: UsuarioSchemaCreate, db: AsyncSession = Depends(get_session)):
    novo_usuario = UsuarioModel(
        nome=usuario.nome,
        sobrenome=usuario.sobrenome,
        email=usuario.email,
        senha=gerar_hash_senha(usuario.senha),
        is_admin=usuario.is_admin
    )
    async with db as session:
        session.add(novo_usuario)
        await session.commit()
        return novo_usuario


@router.post('/login', status_code=status.HTTP_201_CREATED, response_model=UsuarioSchemaBase)
async def login(form_data: OAuth2PasswordRequestForm = Depends(), db: AsyncSession = Depends(get_session)):
    usuario = await autenticar_usuario(form_data.username, form_data.password, db)
    if not usuario:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, 
            detail='Usuário ou senha inválidos'
        )
    token = criar_token_acesso(sub=usuario.id)
    return JSONResponse(
        content={
            'access_token': token,
            'token_type': 'bearer'            
        },
        status_code=status.HTTP_200_OK
    )
    
    
@router.get('/', response_model=List[UsuarioSchemaBase], status_code=status.HTTP_200_OK)
async def get_usuarios(db: AsyncSession = Depends(get_session)):
    async with db as session:
        query = select(UsuarioModel)
        result = await session.execute(query)
        usuarios: List[UsuarioModel] = result.scalars().unique().all()
        return usuarios


@router.get('/{usuario_id}', response_model=UsuarioSchemaArigos, status_code=status.HTTP_200_OK)
async def get_usuario(usuario_id: int, db: AsyncSession = Depends(get_session)):
    async with db as session:
        query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id)
        result = await session.execute(query)
        usuario: UsuarioModel = result.scalars().unique().one_or_none()
        if usuario:
            return usuario
        raise HTTPException(detail='Usuário não encontrado', status_code=status.HTTP_404_NOT_FOUND)
    


@router.put('/{usuario_id}', response_model=UsuarioSchemaBase, status_code=status.HTTP_200_OK)
async def put_usuario(
    usuario_id: int, 
    usuario: UsuarioSchemaUp, 
    usuario_loggado: UsuarioModel = Depends(get_usuario_logado), 
    db: AsyncSession = Depends(get_session)
):
    async with db as session:
        query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id)
        result = await session.execute(query)
        usuario_up: UsuarioModel = result.scalars().unique().one_or_none()
        if not usuario_up:
            raise HTTPException(detail='Usuário não encontrado', status_code=status.HTTP_404_NOT_FOUND)
        if usuario_up.id != usuario_loggado.id and not usuario_loggado.is_admin:
            raise HTTPException(detail='Não autorizado', status_code=status.HTTP_401_UNAUTHORIZED)
        
        if usuario.nome:
            usuario_up.nome = usuario.nome
        if usuario.sobrenome:
            usuario_up.sobrenome = usuario.sobrenome
        if usuario.email:
            usuario_up.email = usuario.email
        if usuario.senha:
            usuario_up.senha = gerar_hash_senha(usuario.senha)
        if usuario.is_admin is not None:
            if not usuario_loggado.is_admin:
                raise HTTPException(detail='Não autorizado a alterar is_admin', status_code=status.HTTP_401_UNAUTHORIZED)
            usuario_up.is_admin = usuario.is_admin
        
        await session.commit()
        return usuario_up
    

@router.delete('/{usuario_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_usuario(
    usuario_id: int, 
    #usuario_loggado: UsuarioModel = Depends(get_usuario_logado), 
    db: AsyncSession = Depends(get_session)
):
    async with db as session:
        query = select(UsuarioModel).filter(UsuarioModel.id == usuario_id)
        result = await session.execute(query)
        usuario_del: UsuarioModel = result.scalars().unique().one_or_none()
        if not usuario_del:
            raise HTTPException(detail='Usuário não encontrado', status_code=status.HTTP_404_NOT_FOUND)
        #if usuario_del.id != usuario_loggado.id and not usuario_loggado.is_admin:
        #    raise HTTPException(detail='Não autorizado', status_code=status.HTTP_401_UNAUTHORIZED)
        
        await session.delete(usuario_del)
        await session.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)