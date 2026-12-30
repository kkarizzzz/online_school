"""Публичные страницы: главная, «Выпускникам», «Родителям», «Тарифы». Без авторизации"""
from fastapi import APIRouter, Response

from app.db.database import SessionDep
from app.schemas.landing_schemas import LandingOut
from app.services.landing import landing

router = APIRouter(prefix='/landing', tags=['Главная'])


@router.get('', response_model=LandingOut, summary='Предметы, структура экзаменов, тарифы и отзывы')
async def get_landing(session: SessionDep, response: Response):
    # Меняется только с релизом или новой шкалой — браузер может держать ответ несколько минут
    response.headers['Cache-Control'] = 'public, max-age=300'
    return await landing(session)
