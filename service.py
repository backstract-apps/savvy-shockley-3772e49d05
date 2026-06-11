from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_waypoints(
    request: Request,
    db: Session,
):

    query = db.query(models.Waypoints)

    waypoints_all = query.all()
    waypoints_all = (
        [new_data.to_dict() for new_data in waypoints_all]
        if waypoints_all
        else waypoints_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waypoints_all": waypoints_all},
    }
    return res


async def get_gps_tracks(
    request: Request,
    db: Session,
):

    query = db.query(models.GpsTracks)

    gps_tracks_all = query.all()
    gps_tracks_all = (
        [new_data.to_dict() for new_data in gps_tracks_all]
        if gps_tracks_all
        else gps_tracks_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gps_tracks_all": gps_tracks_all},
    }
    return res


async def get_map_packages(
    request: Request,
    db: Session,
):

    query = db.query(models.MapPackages)

    map_packages_all = query.all()
    map_packages_all = (
        [new_data.to_dict() for new_data in map_packages_all]
        if map_packages_all
        else map_packages_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"map_packages_all": map_packages_all},
    }
    return res


async def get_app_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.AppSettings)

    app_settings_all = query.all()
    app_settings_all = (
        [new_data.to_dict() for new_data in app_settings_all]
        if app_settings_all
        else app_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_all": app_settings_all},
    }
    return res


async def get_waypoint_collections(
    request: Request,
    db: Session,
):

    query = db.query(models.WaypointCollections)

    waypoint_collections_all = query.all()
    waypoint_collections_all = (
        [new_data.to_dict() for new_data in waypoint_collections_all]
        if waypoint_collections_all
        else waypoint_collections_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waypoint_collections_all": waypoint_collections_all},
    }
    return res


async def get_saved_routes(
    request: Request,
    db: Session,
):

    query = db.query(models.SavedRoutes)

    saved_routes_all = query.all()
    saved_routes_all = (
        [new_data.to_dict() for new_data in saved_routes_all]
        if saved_routes_all
        else saved_routes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_routes_all": saved_routes_all},
    }
    return res


async def get_gps_tracks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GpsTracks)
    query = query.filter(and_(models.GpsTracks.id == id))

    gps_tracks_one = query.first()

    gps_tracks_one = (
        (
            gps_tracks_one.to_dict()
            if hasattr(gps_tracks_one, "to_dict")
            else vars(gps_tracks_one)
        )
        if gps_tracks_one
        else gps_tracks_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gps_tracks_one": gps_tracks_one},
    }
    return res


async def post_gps_tracks(
    request: Request,
    db: Session,
    raw_data: schemas.PostGpsTracks,
):
    name: str = raw_data.name
    track_points: str = raw_data.track_points
    distance_km: float = raw_data.distance_km
    duration_min: Union[int, float] = raw_data.duration_min
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    record_to_be_added = {
        "name": name,
        "distance_km": distance_km,
        "duration_min": duration_min,
        "track_points": track_points,
        "recorded_at_dt": recorded_at_dt,
    }
    new_gps_tracks = models.GpsTracks(**record_to_be_added)
    db.add(new_gps_tracks)
    db.commit()
    db.refresh(new_gps_tracks)
    gps_tracks_inserted_record = new_gps_tracks.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gps_tracks_inserted_record": gps_tracks_inserted_record},
    }
    return res


async def put_gps_tracks_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGpsTracksId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    track_points: str = raw_data.track_points
    distance_km: float = raw_data.distance_km
    duration_min: Union[int, float] = raw_data.duration_min
    recorded_at_dt: str = convert_to_datetime(raw_data.recorded_at_dt)

    query = db.query(models.GpsTracks)
    query = query.filter(and_(models.GpsTracks.id == id))
    gps_tracks_edited_record = query.first()

    if gps_tracks_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "distance_km": distance_km,
            "duration_min": duration_min,
            "track_points": track_points,
            "recorded_at_dt": recorded_at_dt,
        }.items():
            setattr(gps_tracks_edited_record, key, value)

        db.commit()

        db.refresh(gps_tracks_edited_record)

        gps_tracks_edited_record = (
            gps_tracks_edited_record.to_dict()
            if hasattr(gps_tracks_edited_record, "to_dict")
            else vars(gps_tracks_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gps_tracks_edited_record": gps_tracks_edited_record},
    }
    return res


async def delete_gps_tracks_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GpsTracks)
    query = query.filter(and_(models.GpsTracks.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        gps_tracks_deleted = record_to_delete.to_dict()
    else:
        gps_tracks_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"gps_tracks_deleted": gps_tracks_deleted},
    }
    return res


async def get_app_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))

    app_settings_one = query.first()

    app_settings_one = (
        (
            app_settings_one.to_dict()
            if hasattr(app_settings_one, "to_dict")
            else vars(app_settings_one)
        )
        if app_settings_one
        else app_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_one": app_settings_one},
    }
    return res


async def post_app_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostAppSettings,
):
    unit_system: str = raw_data.unit_system
    voice_guidance_enabled: Union[int, float] = raw_data.voice_guidance_enabled
    voice_guidance_language: str = raw_data.voice_guidance_language
    voice_guidance_volume: Union[int, float] = raw_data.voice_guidance_volume
    map_theme: str = raw_data.map_theme
    high_contrast_mode: Union[int, float] = raw_data.high_contrast_mode
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "map_theme": map_theme,
        "unit_system": unit_system,
        "updated_at_dt": updated_at_dt,
        "high_contrast_mode": high_contrast_mode,
        "voice_guidance_volume": voice_guidance_volume,
        "voice_guidance_enabled": voice_guidance_enabled,
        "voice_guidance_language": voice_guidance_language,
    }
    new_app_settings = models.AppSettings(**record_to_be_added)
    db.add(new_app_settings)
    db.commit()
    db.refresh(new_app_settings)
    app_settings_inserted_record = new_app_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_inserted_record": app_settings_inserted_record},
    }
    return res


async def put_app_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutAppSettingsId,
):
    id: str = raw_data.id
    unit_system: str = raw_data.unit_system
    voice_guidance_enabled: Union[int, float] = raw_data.voice_guidance_enabled
    voice_guidance_language: str = raw_data.voice_guidance_language
    voice_guidance_volume: Union[int, float] = raw_data.voice_guidance_volume
    map_theme: str = raw_data.map_theme
    high_contrast_mode: Union[int, float] = raw_data.high_contrast_mode
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))
    app_settings_edited_record = query.first()

    if app_settings_edited_record:
        for key, value in {
            "id": id,
            "map_theme": map_theme,
            "unit_system": unit_system,
            "updated_at_dt": updated_at_dt,
            "high_contrast_mode": high_contrast_mode,
            "voice_guidance_volume": voice_guidance_volume,
            "voice_guidance_enabled": voice_guidance_enabled,
            "voice_guidance_language": voice_guidance_language,
        }.items():
            setattr(app_settings_edited_record, key, value)

        db.commit()

        db.refresh(app_settings_edited_record)

        app_settings_edited_record = (
            app_settings_edited_record.to_dict()
            if hasattr(app_settings_edited_record, "to_dict")
            else vars(app_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_edited_record": app_settings_edited_record},
    }
    return res


async def delete_app_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.AppSettings)
    query = query.filter(and_(models.AppSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        app_settings_deleted = record_to_delete.to_dict()
    else:
        app_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"app_settings_deleted": app_settings_deleted},
    }
    return res


async def get_saved_routes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedRoutes)
    query = query.filter(and_(models.SavedRoutes.id == id))

    saved_routes_one = query.first()

    saved_routes_one = (
        (
            saved_routes_one.to_dict()
            if hasattr(saved_routes_one, "to_dict")
            else vars(saved_routes_one)
        )
        if saved_routes_one
        else saved_routes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_routes_one": saved_routes_one},
    }
    return res


async def get_map_packages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MapPackages)
    query = query.filter(and_(models.MapPackages.id == id))

    map_packages_one = query.first()

    map_packages_one = (
        (
            map_packages_one.to_dict()
            if hasattr(map_packages_one, "to_dict")
            else vars(map_packages_one)
        )
        if map_packages_one
        else map_packages_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"map_packages_one": map_packages_one},
    }
    return res


async def post_saved_routes(
    request: Request,
    db: Session,
    raw_data: schemas.PostSavedRoutes,
):
    name: str = raw_data.name
    origin_label: str = raw_data.origin_label
    destination_label: str = raw_data.destination_label
    route_geometry: str = raw_data.route_geometry
    distance_km: float = raw_data.distance_km
    estimated_duration_min: Union[int, float] = raw_data.estimated_duration_min
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "distance_km": distance_km,
        "origin_label": origin_label,
        "created_at_dt": created_at_dt,
        "route_geometry": route_geometry,
        "destination_label": destination_label,
        "estimated_duration_min": estimated_duration_min,
    }
    new_saved_routes = models.SavedRoutes(**record_to_be_added)
    db.add(new_saved_routes)
    db.commit()
    db.refresh(new_saved_routes)
    saved_routes_inserted_record = new_saved_routes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_routes_inserted_record": saved_routes_inserted_record},
    }
    return res


async def post_map_packages(
    request: Request,
    db: Session,
    raw_data: schemas.PostMapPackages,
):
    region_name: str = raw_data.region_name
    bounding_box: str = raw_data.bounding_box
    file_path: str = raw_data.file_path
    size_mb: float = raw_data.size_mb
    version: str = raw_data.version
    status: str = raw_data.status
    downloaded_at_dt: str = convert_to_datetime(raw_data.downloaded_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "status": status,
        "size_mb": size_mb,
        "version": version,
        "file_path": file_path,
        "region_name": region_name,
        "bounding_box": bounding_box,
        "created_at_dt": created_at_dt,
        "downloaded_at_dt": downloaded_at_dt,
    }
    new_map_packages = models.MapPackages(**record_to_be_added)
    db.add(new_map_packages)
    db.commit()
    db.refresh(new_map_packages)
    map_packages_inserted_record = new_map_packages.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"map_packages_inserted_record": map_packages_inserted_record},
    }
    return res


async def put_waypoint_collections_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWaypointCollectionsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WaypointCollections)
    query = query.filter(and_(models.WaypointCollections.id == id))
    waypoint_collections_edited_record = query.first()

    if waypoint_collections_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(waypoint_collections_edited_record, key, value)

        db.commit()

        db.refresh(waypoint_collections_edited_record)

        waypoint_collections_edited_record = (
            waypoint_collections_edited_record.to_dict()
            if hasattr(waypoint_collections_edited_record, "to_dict")
            else vars(waypoint_collections_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "waypoint_collections_edited_record": waypoint_collections_edited_record
        },
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def get_waypoint_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WaypointCollections)
    query = query.filter(and_(models.WaypointCollections.id == id))

    waypoint_collections_one = query.first()

    waypoint_collections_one = (
        (
            waypoint_collections_one.to_dict()
            if hasattr(waypoint_collections_one, "to_dict")
            else vars(waypoint_collections_one)
        )
        if waypoint_collections_one
        else waypoint_collections_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waypoint_collections_one": waypoint_collections_one},
    }
    return res


async def get_waypoints_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Waypoints)
    query = query.filter(and_(models.Waypoints.id == id))

    waypoints_one = query.first()

    waypoints_one = (
        (
            waypoints_one.to_dict()
            if hasattr(waypoints_one, "to_dict")
            else vars(waypoints_one)
        )
        if waypoints_one
        else waypoints_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waypoints_one": waypoints_one},
    }
    return res


async def post_waypoint_collections(
    request: Request,
    db: Session,
    raw_data: schemas.PostWaypointCollections,
):
    name: str = raw_data.name
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {"name": name, "created_at_dt": created_at_dt}
    new_waypoint_collections = models.WaypointCollections(**record_to_be_added)
    db.add(new_waypoint_collections)
    db.commit()
    db.refresh(new_waypoint_collections)
    waypoint_collections_inserted_record = new_waypoint_collections.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "waypoint_collections_inserted_record": waypoint_collections_inserted_record
        },
    }
    return res


async def post_waypoints(
    request: Request,
    db: Session,
    raw_data: schemas.PostWaypoints,
):
    collection_id: Union[int, float] = raw_data.collection_id
    name: str = raw_data.name
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    icon_type: str = raw_data.icon_type
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "notes": notes,
        "latitude": latitude,
        "icon_type": icon_type,
        "longitude": longitude,
        "collection_id": collection_id,
        "created_at_dt": created_at_dt,
    }
    new_waypoints = models.Waypoints(**record_to_be_added)
    db.add(new_waypoints)
    db.commit()
    db.refresh(new_waypoints)
    waypoints_inserted_record = new_waypoints.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waypoints_inserted_record": waypoints_inserted_record},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """VS9iW_0mB3rA22MuJUG8MWBmJP8dP5t0JihoD5_Btns="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_saved_routes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSavedRoutesId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    origin_label: str = raw_data.origin_label
    destination_label: str = raw_data.destination_label
    route_geometry: str = raw_data.route_geometry
    distance_km: float = raw_data.distance_km
    estimated_duration_min: Union[int, float] = raw_data.estimated_duration_min
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SavedRoutes)
    query = query.filter(and_(models.SavedRoutes.id == id))
    saved_routes_edited_record = query.first()

    if saved_routes_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "distance_km": distance_km,
            "origin_label": origin_label,
            "created_at_dt": created_at_dt,
            "route_geometry": route_geometry,
            "destination_label": destination_label,
            "estimated_duration_min": estimated_duration_min,
        }.items():
            setattr(saved_routes_edited_record, key, value)

        db.commit()

        db.refresh(saved_routes_edited_record)

        saved_routes_edited_record = (
            saved_routes_edited_record.to_dict()
            if hasattr(saved_routes_edited_record, "to_dict")
            else vars(saved_routes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_routes_edited_record": saved_routes_edited_record},
    }
    return res


async def delete_saved_routes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SavedRoutes)
    query = query.filter(and_(models.SavedRoutes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        saved_routes_deleted = record_to_delete.to_dict()
    else:
        saved_routes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"saved_routes_deleted": saved_routes_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJkaXNoYXN1dGFyMTM5MEBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICJjMWFlZTU2MDZjNmM0YTJkYTQ5ZmZmNTQwN2Q2MjU5OSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJWZWRhbnQyNDU4dnNTdXRhciIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTc4NDM4MywgImV4cGlyeV90aW1lIjogMTc4MTc4NDM4M30hLPfv4cTuZBGTv5hXRCx9Mr0tu9GHxbrHkr4JvcdefEy62gYDA0zEUMb_i1T3UZNRpLXDwwYPfdTu3Y44ttAP",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_70c0772d89c347978c3ebc5af995e9ae",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def put_waypoints_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWaypointsId,
):
    id: str = raw_data.id
    collection_id: Union[int, float] = raw_data.collection_id
    name: str = raw_data.name
    latitude: float = raw_data.latitude
    longitude: float = raw_data.longitude
    icon_type: str = raw_data.icon_type
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Waypoints)
    query = query.filter(and_(models.Waypoints.id == id))
    waypoints_edited_record = query.first()

    if waypoints_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "notes": notes,
            "latitude": latitude,
            "icon_type": icon_type,
            "longitude": longitude,
            "collection_id": collection_id,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(waypoints_edited_record, key, value)

        db.commit()

        db.refresh(waypoints_edited_record)

        waypoints_edited_record = (
            waypoints_edited_record.to_dict()
            if hasattr(waypoints_edited_record, "to_dict")
            else vars(waypoints_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waypoints_edited_record": waypoints_edited_record},
    }
    return res


async def delete_waypoints_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Waypoints)
    query = query.filter(and_(models.Waypoints.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        waypoints_deleted = record_to_delete.to_dict()
    else:
        waypoints_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waypoints_deleted": waypoints_deleted},
    }
    return res


async def put_map_packages_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutMapPackagesId,
):
    id: str = raw_data.id
    region_name: str = raw_data.region_name
    bounding_box: str = raw_data.bounding_box
    file_path: str = raw_data.file_path
    size_mb: float = raw_data.size_mb
    version: str = raw_data.version
    status: str = raw_data.status
    downloaded_at_dt: str = convert_to_datetime(raw_data.downloaded_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.MapPackages)
    query = query.filter(and_(models.MapPackages.id == id))
    map_packages_edited_record = query.first()

    if map_packages_edited_record:
        for key, value in {
            "id": id,
            "status": status,
            "size_mb": size_mb,
            "version": version,
            "file_path": file_path,
            "region_name": region_name,
            "bounding_box": bounding_box,
            "created_at_dt": created_at_dt,
            "downloaded_at_dt": downloaded_at_dt,
        }.items():
            setattr(map_packages_edited_record, key, value)

        db.commit()

        db.refresh(map_packages_edited_record)

        map_packages_edited_record = (
            map_packages_edited_record.to_dict()
            if hasattr(map_packages_edited_record, "to_dict")
            else vars(map_packages_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"map_packages_edited_record": map_packages_edited_record},
    }
    return res


async def delete_map_packages_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.MapPackages)
    query = query.filter(and_(models.MapPackages.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        map_packages_deleted = record_to_delete.to_dict()
    else:
        map_packages_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"map_packages_deleted": map_packages_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """VS9iW_0mB3rA22MuJUG8MWBmJP8dP5t0JihoD5_Btns="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def delete_waypoint_collections_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WaypointCollections)
    query = query.filter(and_(models.WaypointCollections.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        waypoint_collections_deleted = record_to_delete.to_dict()
    else:
        waypoint_collections_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"waypoint_collections_deleted": waypoint_collections_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """VS9iW_0mB3rA22MuJUG8MWBmJP8dP5t0JihoD5_Btns=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
