from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from app.crud_registry import insert_registry, get_registry, update_registry, soft_delete

router = APIRouter(prefix="/registry", tags=["registry"])


class RegistryCreate(BaseModel):
    table_name: str
    database_name: str
    description: str = None


class RegistryUpdate(BaseModel):
    table_name: str = None
    database_name: str = None
    description: str = None


@router.post("", status_code=201)
async def create_registry_entry(body: RegistryCreate):
    """创建表注册信息"""
    result = await insert_registry(body.table_name, body.database_name, body.description)
    if "SQL 执行出错" in result:
        raise HTTPException(status_code=500, detail=result)
    return {"message": result}


@router.get("/{table_name}")
async def get_registry_entry(table_name: str):
    """获取表注册信息"""
    result = await get_registry(table_name)
    if isinstance(result, str) and "SQL 执行出错" in result:
        raise HTTPException(status_code=500, detail=result)
    if not result:
        raise HTTPException(status_code=404, detail="表注册信息不存在")
    return result


@router.patch("/{table_name}")
async def update_registry_entry(table_name: str, body: RegistryUpdate):
    """更新表注册信息"""
    update_data = body.dict(exclude_unset=True)
    result = await update_registry(table_name, **update_data)
    if "SQL 执行出错" in result:
        raise HTTPException(status_code=500, detail=result)
    return {"message": result}


@router.delete("/{table_name}")
async def delete_registry_entry(table_name: str):
    """删除表注册信息"""
    result = await soft_delete(table_name)
    if "SQL 执行出错" in result:
        raise HTTPException(status_code=500, detail=result)
    return {"message": result}
