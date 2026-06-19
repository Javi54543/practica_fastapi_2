from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class CategoriaBase(BaseModel):
    nombre: str


class CategoriaCreate(CategoriaBase):
    pass


class CategoriaRead(CategoriaBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class TagBase(BaseModel):
    nombre: str


class TagCreate(TagBase):
    pass


class TagRead(TagBase):
    id: int

    model_config = ConfigDict(from_attributes=True)


class ItemBase(BaseModel):
    nombre: str
    descripcion: Optional[str] = None
    precio: float
    en_stock: bool = True
    categoria_id: Optional[int] = None


class ItemCreate(ItemBase):
    tag_ids: list[int] = Field(default_factory=list)


class ItemUpdate(BaseModel):
    nombre: Optional[str] = None
    descripcion: Optional[str] = None
    precio: Optional[float] = None
    en_stock: Optional[bool] = None
    categoria_id: Optional[int] = None
    tag_ids: Optional[list[int]] = None


class ItemRead(BaseModel):
    id: int
    nombre: str
    descripcion: Optional[str] = None
    precio: float
    en_stock: bool
    categoria: Optional[CategoriaRead] = None
    tags: list[TagRead] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)
