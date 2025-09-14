from typing import List
from fastapi import APIRouter, HTTPException, Depends, status, Response

from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select

from models.artigo_model import ArtigoModel
from models.usuario_model import UsuarioModel
from schemas.artigo_schema import ArtigoSchema

from core.deps import get_session, get_usuario_logado

router = APIRouter()

@router.post('/', status_code=status.HTTP_201_CREATED, response_model=ArtigoSchema)
async def post_artigo(
    artigo: ArtigoSchema, 
    usuario_loggado = Depends(get_usuario_logado), 
    db: AsyncSession = Depends(get_session)
):
    novo_artigo = ArtigoModel(
        titulo=artigo.titulo,
        descricao=artigo.descricao,
        url_fonte=artigo.url_fonte,
        usuario_id=usuario_loggado.id
    )    
    db.add(novo_artigo)
    await db.commit()
    return novo_artigo


@router.get('/', response_model=List[ArtigoSchema], status_code=status.HTTP_200_OK)
async def get_artigos(db: AsyncSession = Depends(get_session)):
        async with db as session:
            query = select(ArtigoModel)
            result = await session.execute(query)
            artigos: List[ArtigoModel] = result.scalars().all()
            return artigos


@router.get('/{artigo_id}', response_model=ArtigoSchema, status_code=status.HTTP_200_OK)
async def get_artigo(artigo_id: int, db: AsyncSession = Depends(get_session)):
    async with db as session:
        query = select(ArtigoModel).filter(ArtigoModel.id == artigo_id)
        result = await session.execute(query)
        artigo: ArtigoModel = result.scalars().unique().one_or_none()
        if artigo:
            return artigo
        raise HTTPException(detail='Artigo não encontrado', status_code=status.HTTP_404_NOT_FOUND)
    
    
@router.put('/{artigo_id}', response_model=ArtigoSchema, status_code=status.HTTP_200_OK)
async def put_artigo(
    artigo_id: int, 
    artigo: ArtigoSchema, 
    usuario_loggado = Depends(get_usuario_logado), 
    db: AsyncSession = Depends(get_session)
):
    async with db as session:
        query = select(ArtigoModel).filter(ArtigoModel.id == artigo_id)
        result = await session.execute(query)
        artigo_up: ArtigoModel = result.scalars().unique().one_or_none()
        if not artigo_up:
            raise HTTPException(detail='Artigo não encontrado', status_code=status.HTTP_404_NOT_FOUND)
        if artigo_up.usuario_id != usuario_loggado.id:
            raise HTTPException(detail='Não autorizado', status_code=status.HTTP_401_UNAUTHORIZED)
        
        artigo_up.titulo = artigo.titulo
        artigo_up.descricao = artigo.descricao
        artigo_up.url_fonte = artigo.url_fonte
        
        await session.commit()
        return artigo_up
    
    
@router.delete('/{artigo_id}', status_code=status.HTTP_204_NO_CONTENT)
async def delete_artigo(
    artigo_id: int, 
    usuario_loggado = Depends(get_usuario_logado), 
    db: AsyncSession = Depends(get_session),
):
    async with db as session:
        query = select(ArtigoModel).filter(ArtigoModel.id == artigo_id)
        result = await session.execute(query)
        artigo_del: ArtigoModel = result.scalars().unique().one_or_none()
        if not artigo_del:
            raise HTTPException(detail='Artigo não encontrado', status_code=status.HTTP_404_NOT_FOUND)
        if artigo_del.usuario_id != usuario_loggado.id:
            raise HTTPException(detail='Não autorizado', status_code=status.HTTP_401_UNAUTHORIZED)
        
        await session.delete(artigo_del)
        await session.commit()
        return Response(status_code=status.HTTP_204_NO_CONTENT)