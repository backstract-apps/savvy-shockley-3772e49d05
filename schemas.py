from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class AppSettings(BaseModel):
    unit_system: str
    voice_guidance_enabled: int
    voice_guidance_language: str
    voice_guidance_volume: int
    map_theme: str
    high_contrast_mode: int
    updated_at_dt: Optional[Any]=None


class ReadAppSettings(BaseModel):
    unit_system: str
    voice_guidance_enabled: int
    voice_guidance_language: str
    voice_guidance_volume: int
    map_theme: str
    high_contrast_mode: int
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GpsTracks(BaseModel):
    name: str
    track_points: str
    distance_km: Optional[float]=None
    duration_min: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None


class ReadGpsTracks(BaseModel):
    name: str
    track_points: str
    distance_km: Optional[float]=None
    duration_min: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class MapPackages(BaseModel):
    region_name: str
    bounding_box: str
    file_path: Optional[str]=None
    size_mb: Optional[float]=None
    version: Optional[str]=None
    status: str
    downloaded_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None


class ReadMapPackages(BaseModel):
    region_name: str
    bounding_box: str
    file_path: Optional[str]=None
    size_mb: Optional[float]=None
    version: Optional[str]=None
    status: str
    downloaded_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SavedRoutes(BaseModel):
    name: str
    origin_label: str
    destination_label: str
    route_geometry: str
    distance_km: Optional[float]=None
    estimated_duration_min: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadSavedRoutes(BaseModel):
    name: str
    origin_label: str
    destination_label: str
    route_geometry: str
    distance_km: Optional[float]=None
    estimated_duration_min: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class WaypointCollections(BaseModel):
    name: str
    created_at_dt: Optional[Any]=None


class ReadWaypointCollections(BaseModel):
    name: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Waypoints(BaseModel):
    collection_id: Optional[Union[int, float]]=None
    name: str
    latitude: float
    longitude: float
    icon_type: str
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadWaypoints(BaseModel):
    collection_id: Optional[Union[int, float]]=None
    name: str
    latitude: float
    longitude: float
    icon_type: str
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostGpsTracks(BaseModel):
    name: str = Field(..., max_length=255)
    track_points: str = Field(..., max_length=100)
    distance_km: Optional[Any]=None
    duration_min: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGpsTracksId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    track_points: str = Field(..., max_length=100)
    distance_km: Optional[Any]=None
    duration_min: Optional[Union[int, float]]=None
    recorded_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostAppSettings(BaseModel):
    unit_system: str = Field(..., max_length=20)
    voice_guidance_enabled: Union[int, float] = Field(...)
    voice_guidance_language: str = Field(..., max_length=50)
    voice_guidance_volume: Union[int, float] = Field(...)
    map_theme: str = Field(..., max_length=30)
    high_contrast_mode: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutAppSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    unit_system: str = Field(..., max_length=20)
    voice_guidance_enabled: Union[int, float] = Field(...)
    voice_guidance_language: str = Field(..., max_length=50)
    voice_guidance_volume: Union[int, float] = Field(...)
    map_theme: str = Field(..., max_length=30)
    high_contrast_mode: Union[int, float] = Field(...)
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSavedRoutes(BaseModel):
    name: str = Field(..., max_length=255)
    origin_label: str = Field(..., max_length=255)
    destination_label: str = Field(..., max_length=255)
    route_geometry: str = Field(..., max_length=100)
    distance_km: Optional[Any]=None
    estimated_duration_min: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostMapPackages(BaseModel):
    region_name: str = Field(..., max_length=255)
    bounding_box: str = Field(..., max_length=100)
    file_path: Optional[str]=None
    size_mb: Optional[Any]=None
    version: Optional[str]=None
    status: str = Field(..., max_length=20)
    downloaded_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWaypointCollectionsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWaypointCollections(BaseModel):
    name: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWaypoints(BaseModel):
    collection_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    icon_type: str = Field(..., max_length=50)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSavedRoutesId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    origin_label: str = Field(..., max_length=255)
    destination_label: str = Field(..., max_length=255)
    route_geometry: str = Field(..., max_length=100)
    distance_km: Optional[Any]=None
    estimated_duration_min: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWaypointsId(BaseModel):
    id: str = Field(..., max_length=100)
    collection_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=255)
    latitude: Any = Field(...)
    longitude: Any = Field(...)
    icon_type: str = Field(..., max_length=50)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutMapPackagesId(BaseModel):
    id: str = Field(..., max_length=100)
    region_name: str = Field(..., max_length=255)
    bounding_box: str = Field(..., max_length=100)
    file_path: Optional[str]=None
    size_mb: Optional[Any]=None
    version: Optional[str]=None
    status: str = Field(..., max_length=20)
    downloaded_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetGpsTracksIdQueryParams(BaseModel):
    """Query parameter validation for get_gps_tracks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGpsTracksIdQueryParams(BaseModel):
    """Query parameter validation for delete_gps_tracks_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetAppSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_app_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteAppSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_app_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSavedRoutesIdQueryParams(BaseModel):
    """Query parameter validation for get_saved_routes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetMapPackagesIdQueryParams(BaseModel):
    """Query parameter validation for get_map_packages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWaypointCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for get_waypoint_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWaypointsIdQueryParams(BaseModel):
    """Query parameter validation for get_waypoints_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSavedRoutesIdQueryParams(BaseModel):
    """Query parameter validation for delete_saved_routes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWaypointsIdQueryParams(BaseModel):
    """Query parameter validation for delete_waypoints_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteMapPackagesIdQueryParams(BaseModel):
    """Query parameter validation for delete_map_packages_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWaypointCollectionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_waypoint_collections_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
