from fastapi import Depends, FastAPI, HTTPException, status
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

import models
import schemas
from database import Base, engine, get_db

app = FastAPI(
    title="Practica 2 FASTAPI - Base de datos y relaciones",
    description="API con FastAPI, SQLite, SQLAlchemy async, relaciones 1:N y N:N.",
    version="1.0.0",
)


@app.on_event("startup")
async def crear_tablas():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


@app.get("/")
async def inicio():
    return {
        "mensaje": "Practica 2 FASTAPI - Javier Blanco Vila",
        "docs": "/docs",
        "redoc": "/redoc",
    }


async def obtener_categoria_o_404(categoria_id: int, db: AsyncSession):
    categoria = await db.get(models.Categoria, categoria_id)
    if categoria is None:
        raise HTTPException(status_code=404, detail="Categoria no encontrada")
    return categoria


async def obtener_tag_o_404(tag_id: int, db: AsyncSession):
    tag = await db.get(models.Tag, tag_id)
    if tag is None:
        raise HTTPException(status_code=404, detail="Etiqueta no encontrada")
    return tag


async def obtener_item_con_relaciones_o_404(item_id: int, db: AsyncSession):
    consulta = (
        select(models.Item)
        .where(models.Item.id == item_id)
        .options(selectinload(models.Item.categoria), selectinload(models.Item.tags))
    )
    resultado = await db.execute(consulta)
    item = resultado.scalar_one_or_none()
    if item is None:
        raise HTTPException(status_code=404, detail="Item no encontrado")
    return item


@app.post("/categorias/", response_model=schemas.CategoriaRead, status_code=status.HTTP_201_CREATED)
async def crear_categoria(categoria: schemas.CategoriaCreate, db: AsyncSession = Depends(get_db)):
    nueva_categoria = models.Categoria(nombre=categoria.nombre)
    db.add(nueva_categoria)
    await db.commit()
    await db.refresh(nueva_categoria)
    return nueva_categoria


@app.get("/categorias/", response_model=list[schemas.CategoriaRead])
async def listar_categorias(db: AsyncSession = Depends(get_db)):
    resultado = await db.execute(select(models.Categoria))
    return resultado.scalars().all()


@app.get("/categorias/{categoria_id}", response_model=schemas.CategoriaRead)
async def detalle_categoria(categoria_id: int, db: AsyncSession = Depends(get_db)):
    return await obtener_categoria_o_404(categoria_id, db)


@app.post("/tags/", response_model=schemas.TagRead, status_code=status.HTTP_201_CREATED)
async def crear_tag(tag: schemas.TagCreate, db: AsyncSession = Depends(get_db)):
    nuevo_tag = models.Tag(nombre=tag.nombre)
    db.add(nuevo_tag)
    await db.commit()
    await db.refresh(nuevo_tag)
    return nuevo_tag


@app.get("/tags/", response_model=list[schemas.TagRead])
async def listar_tags(db: AsyncSession = Depends(get_db)):
    resultado = await db.execute(select(models.Tag))
    return resultado.scalars().all()


@app.post("/items/", response_model=schemas.ItemRead, status_code=status.HTTP_201_CREATED)
async def crear_item(item: schemas.ItemCreate, db: AsyncSession = Depends(get_db)):
    if item.categoria_id is not None:
        await obtener_categoria_o_404(item.categoria_id, db)

    nuevo_item = models.Item(
        nombre=item.nombre,
        descripcion=item.descripcion,
        precio=item.precio,
        en_stock=item.en_stock,
        categoria_id=item.categoria_id,
    )

    if item.tag_ids:
        resultado_tags = await db.execute(select(models.Tag).where(models.Tag.id.in_(item.tag_ids)))
        tags = resultado_tags.scalars().all()
        if len(tags) != len(set(item.tag_ids)):
            raise HTTPException(status_code=404, detail="Alguna etiqueta no existe")
        nuevo_item.tags = tags

    db.add(nuevo_item)
    await db.commit()
    return await obtener_item_con_relaciones_o_404(nuevo_item.id, db)


@app.get("/items/", response_model=list[schemas.ItemRead])
async def listar_items(db: AsyncSession = Depends(get_db)):
    consulta = select(models.Item).options(
        selectinload(models.Item.categoria),
        selectinload(models.Item.tags),
    )
    resultado = await db.execute(consulta)
    return resultado.scalars().all()


@app.get("/items/{item_id}", response_model=schemas.ItemRead)
async def detalle_item(item_id: int, db: AsyncSession = Depends(get_db)):
    return await obtener_item_con_relaciones_o_404(item_id, db)


@app.put("/items/{item_id}", response_model=schemas.ItemRead)
async def actualizar_item(item_id: int, datos: schemas.ItemUpdate, db: AsyncSession = Depends(get_db)):
    item = await obtener_item_con_relaciones_o_404(item_id, db)
    datos_actualizados = datos.model_dump(exclude_unset=True)

    if "categoria_id" in datos_actualizados and datos_actualizados["categoria_id"] is not None:
        await obtener_categoria_o_404(datos_actualizados["categoria_id"], db)

    tag_ids = datos_actualizados.pop("tag_ids", None)
    for campo, valor in datos_actualizados.items():
        setattr(item, campo, valor)

    if tag_ids is not None:
        if tag_ids:
            resultado_tags = await db.execute(select(models.Tag).where(models.Tag.id.in_(tag_ids)))
            tags = resultado_tags.scalars().all()
            if len(tags) != len(set(tag_ids)):
                raise HTTPException(status_code=404, detail="Alguna etiqueta no existe")
            item.tags = tags
        else:
            item.tags = []

    await db.commit()
    return await obtener_item_con_relaciones_o_404(item_id, db)


@app.delete("/items/{item_id}")
async def eliminar_item(item_id: int, db: AsyncSession = Depends(get_db)):
    item = await obtener_item_con_relaciones_o_404(item_id, db)
    await db.delete(item)
    await db.commit()
    return {"mensaje": "Item eliminado correctamente", "item_id": item_id}


@app.post("/items/{item_id}/tags/{tag_id}", response_model=schemas.ItemRead)
async def asociar_tag_a_item(item_id: int, tag_id: int, db: AsyncSession = Depends(get_db)):
    item = await obtener_item_con_relaciones_o_404(item_id, db)
    tag = await obtener_tag_o_404(tag_id, db)
    if tag not in item.tags:
        item.tags.append(tag)
        await db.commit()
    return await obtener_item_con_relaciones_o_404(item_id, db)


@app.delete("/items/{item_id}/tags/{tag_id}", response_model=schemas.ItemRead)
async def quitar_tag_de_item(item_id: int, tag_id: int, db: AsyncSession = Depends(get_db)):
    item = await obtener_item_con_relaciones_o_404(item_id, db)
    tag = await obtener_tag_o_404(tag_id, db)
    if tag in item.tags:
        item.tags.remove(tag)
        await db.commit()
    return await obtener_item_con_relaciones_o_404(item_id, db)
