from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from typing import List

from app.dependencies import (
    dep_request_id,
    dep_usuario_activo,
    dep_verificar_permiso,
    get_db,
    dep_inicio_tiempo,
    calcular_duracion_ms,
)
from app.services.rol_service import (
    crear_rol,
    obtener_rol_por_id,
    listar_roles,
    actualizar_rol,
    desactivar_rol,
)
from app.schemas.rol import RolCreate, RolUpdate, RolResponse
from app.core.response import build_response
from app.core.audit import disparar_auditoria

router = APIRouter(prefix="/roles", tags=["roles"])


@router.post("/", response_model=dict)
async def crear_nuevo_rol(
    rol_data: RolCreate,
    request_id: str = Depends(dep_request_id),
    usuario: dict = Depends(dep_usuario_activo),
    db: Session = Depends(get_db),
    inicio: float = Depends(dep_inicio_tiempo),
):
    await dep_verificar_permiso("ROL_CREATE", usuario, request_id)

    try:
        rol = crear_rol(db, rol_data)
        duracion = calcular_duracion_ms(inicio)

        await log_auditoria(
            db=db,
            usuario_id=usuario.get("usuario_id"),
            accion="CREAR_ROL",
            recurso=f"rol:{rol.id}",
            detalles=f"Rol '{rol.nombre}' creado",
            request_id=request_id,
            duracion_ms=duracion,
        )

        return build_response(
            request_id=request_id,
            success=True,
            message="Rol creado exitosamente",
            data=RolResponse.from_orm(rol),
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.get("/", response_model=dict)
async def listar_todos_los_roles(
    request_id: str = Depends(dep_request_id),
    usuario: dict = Depends(dep_usuario_activo),
    db: Session = Depends(get_db),
    inicio: float = Depends(dep_inicio_tiempo),
):
    await dep_verificar_permiso("ROL_READ", usuario, request_id)

    roles = listar_roles(db)
    duracion = calcular_duracion_ms(inicio)

    await log_auditoria(
        db=db,
        usuario_id=usuario.get("usuario_id"),
        accion="LISTAR_ROLES",
        recurso="roles",
        detalles=f"{len(roles)} roles listados",
        request_id=request_id,
        duracion_ms=duracion,
    )

    return build_response(
        request_id=request_id,
        success=True,
        message="Roles listados exitosamente",
        data=[RolResponse.from_orm(rol) for rol in roles],
    )


@router.get("/{rol_id}", response_model=dict)
async def obtener_rol(
    rol_id: int,
    request_id: str = Depends(dep_request_id),
    usuario: dict = Depends(dep_usuario_activo),
    db: Session = Depends(get_db),
    inicio: float = Depends(dep_inicio_tiempo),
):
    await dep_verificar_permiso("ROL_READ", usuario, request_id)

    rol = obtener_rol_por_id(db, rol_id)
    if not rol:
        raise HTTPException(status_code=404, detail="Rol no encontrado")

    duracion = calcular_duracion_ms(inicio)

    await log_auditoria(
        db=db,
        usuario_id=usuario.get("usuario_id"),
        accion="OBTENER_ROL",
        recurso=f"rol:{rol_id}",
        detalles=f"Rol '{rol.nombre}' consultado",
        request_id=request_id,
        duracion_ms=duracion,
    )

    return build_response(
        request_id=request_id,
        success=True,
        message="Rol obtenido exitosamente",
        data=RolResponse.from_orm(rol),
    )


@router.put("/{rol_id}", response_model=dict)
async def actualizar_rol_endpoint(
    rol_id: int,
    rol_data: RolUpdate,
    request_id: str = Depends(dep_request_id),
    usuario: dict = Depends(dep_usuario_activo),
    db: Session = Depends(get_db),
    inicio: float = Depends(dep_inicio_tiempo),
):
    await dep_verificar_permiso("ROL_UPDATE", usuario, request_id)

    try:
        rol = actualizar_rol(db, rol_id, rol_data)
        duracion = calcular_duracion_ms(inicio)

        await log_auditoria(
            db=db,
            usuario_id=usuario.get("usuario_id"),
            accion="ACTUALIZAR_ROL",
            recurso=f"rol:{rol_id}",
            detalles=f"Rol '{rol.nombre}' actualizado",
            request_id=request_id,
            duracion_ms=duracion,
        )

        return build_response(
            request_id=request_id,
            success=True,
            message="Rol actualizado exitosamente",
            data=RolResponse.from_orm(rol),
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))


@router.delete("/{rol_id}", response_model=dict)
async def desactivar_rol_endpoint(
    rol_id: int,
    request_id: str = Depends(dep_request_id),
    usuario: dict = Depends(dep_usuario_activo),
    db: Session = Depends(get_db),
    inicio: float = Depends(dep_inicio_tiempo),
):
    await dep_verificar_permiso("ROL_DELETE", usuario, request_id)

    try:
        rol = desactivar_rol(db, rol_id)
        duracion = calcular_duracion_ms(inicio)

        await log_auditoria(
            db=db,
            usuario_id=usuario.get("usuario_id"),
            accion="DESACTIVAR_ROL",
            recurso=f"rol:{rol_id}",
            detalles=f"Rol '{rol.nombre}' desactivado",
            request_id=request_id,
            duracion_ms=duracion,
        )

        return build_response(
            request_id=request_id,
            success=True,
            message="Rol desactivado exitosamente",
            data=RolResponse.from_orm(rol),
        )
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))