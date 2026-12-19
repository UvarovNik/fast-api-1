from contextlib import asynccontextmanager
from datetime import datetime
from decimal import Decimal
from typing import AsyncGenerator

from fastapi import Depends, FastAPI, HTTPException, Query, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import engine, get_session, init_db
from app.models import Advertisement
from app.schemas import (
    AdvertisementCreate,
    AdvertisementResponse,
    AdvertisementUpdate,
    DeleteResponse,
)


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncGenerator[None, None]:
    await init_db()
    yield
    await engine.dispose()


app = FastAPI(
    title="Сервис объявлений купли/продажи",
    description="REST API для создания, обновления, удаления, получения и поиска объявлений.",
    version="1.0.0",
    lifespan=lifespan,
)


def _escape_like(value: str) -> str:
    return value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")


@app.get("/health", tags=["health"])
async def health_check() -> dict[str, str]:
    return {"status": "ok"}


@app.post(
    "/advertisement",
    response_model=AdvertisementResponse,
    status_code=status.HTTP_201_CREATED,
    tags=["advertisements"],
)
async def create_advertisement(
    payload: AdvertisementCreate,
    session: AsyncSession = Depends(get_session),
) -> Advertisement:
    advertisement = Advertisement(
        title=payload.title,
        description=payload.description,
        price=payload.price,
        author=payload.author,
    )
    session.add(advertisement)
    await session.commit()
    await session.refresh(advertisement)
    return advertisement


@app.get(
    "/advertisement/{advertisement_id}",
    response_model=AdvertisementResponse,
    tags=["advertisements"],
)
async def get_advertisement(
    advertisement_id: int,
    session: AsyncSession = Depends(get_session),
) -> Advertisement:
    advertisement = await session.get(Advertisement, advertisement_id)
    if advertisement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Объявление не найдено",
        )
    return advertisement


@app.patch(
    "/advertisement/{advertisement_id}",
    response_model=AdvertisementResponse,
    tags=["advertisements"],
)
async def update_advertisement(
    advertisement_id: int,
    payload: AdvertisementUpdate,
    session: AsyncSession = Depends(get_session),
) -> Advertisement:
    advertisement = await session.get(Advertisement, advertisement_id)
    if advertisement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Объявление не найдено",
        )

    update_data = payload.model_dump(exclude_unset=True)
    for field_name, value in update_data.items():
        setattr(advertisement, field_name, value)

    if update_data:
        await session.commit()
        await session.refresh(advertisement)

    return advertisement


@app.delete(
    "/advertisement/{advertisement_id}",
    response_model=DeleteResponse,
    tags=["advertisements"],
)
async def delete_advertisement(
    advertisement_id: int,
    session: AsyncSession = Depends(get_session),
) -> DeleteResponse:
    advertisement = await session.get(Advertisement, advertisement_id)
    if advertisement is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Объявление не найдено",
        )

    await session.delete(advertisement)
    await session.commit()
    return DeleteResponse(id=advertisement_id)


@app.get(
    "/advertisement",
    response_model=list[AdvertisementResponse],
    tags=["advertisements"],
)
async def search_advertisements(
    title: str | None = Query(default=None, description="Подстрока заголовка"),
    description: str | None = Query(default=None, description="Подстрока описания"),
    author: str | None = Query(default=None, description="Подстрока автора"),
    price: Decimal | None = Query(default=None, ge=0, description="Точная цена"),
    min_price: Decimal | None = Query(default=None, ge=0, description="Цена от"),
    max_price: Decimal | None = Query(default=None, ge=0, description="Цена до"),
    created_from: datetime | None = Query(
        default=None, description="Дата создания от (ISO 8601)"
    ),
    created_to: datetime | None = Query(
        default=None, description="Дата создания до (ISO 8601)"
    ),
    limit: int = Query(default=100, ge=1, le=500, description="Лимит выдачи"),
    offset: int = Query(default=0, ge=0, description="Смещение"),
    session: AsyncSession = Depends(get_session),
) -> list[Advertisement]:
    stmt = select(Advertisement)

    if title is not None:
        stmt = stmt.where(
            Advertisement.title.ilike(f"%{_escape_like(title)}%", escape="\\")
        )
    if description is not None:
        stmt = stmt.where(
            Advertisement.description.ilike(
                f"%{_escape_like(description)}%", escape="\\"
            )
        )
    if author is not None:
        stmt = stmt.where(
            Advertisement.author.ilike(f"%{_escape_like(author)}%", escape="\\")
        )
    if price is not None:
        stmt = stmt.where(Advertisement.price == price)
    if min_price is not None:
        stmt = stmt.where(Advertisement.price >= min_price)
    if max_price is not None:
        stmt = stmt.where(Advertisement.price <= max_price)
    if created_from is not None:
        stmt = stmt.where(Advertisement.created_at >= created_from)
    if created_to is not None:
        stmt = stmt.where(Advertisement.created_at <= created_to)

    stmt = stmt.order_by(Advertisement.id.desc()).offset(offset).limit(limit)
    result = await session.scalars(stmt)
    return list(result.all())
