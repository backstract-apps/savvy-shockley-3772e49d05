from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class AppSettings(Base):
    __tablename__ = "app_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    unit_system = Column(String)
    voice_guidance_enabled = Column(Integer)
    voice_guidance_language = Column(String)
    voice_guidance_volume = Column(Integer)
    map_theme = Column(String)
    high_contrast_mode = Column(Integer)
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GpsTracks(Base):
    __tablename__ = "gps_tracks"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    track_points = Column(String)
    distance_km = Column(Float, nullable=True)
    duration_min = Column(Integer, nullable=True)
    recorded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class MapPackages(Base):
    __tablename__ = "map_packages"

    id = Column(Integer, primary_key=True, autoincrement=True)
    region_name = Column(String)
    bounding_box = Column(String)
    file_path = Column(String, nullable=True)
    size_mb = Column(Float, nullable=True)
    version = Column(String, nullable=True)
    status = Column(String)
    downloaded_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SavedRoutes(Base):
    __tablename__ = "saved_routes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    origin_label = Column(String)
    destination_label = Column(String)
    route_geometry = Column(String)
    distance_km = Column(Float, nullable=True)
    estimated_duration_min = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class WaypointCollections(Base):
    __tablename__ = "waypoint_collections"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Waypoints(Base):
    __tablename__ = "waypoints"

    id = Column(Integer, primary_key=True, autoincrement=True)
    collection_id = Column(Integer, nullable=True)
    name = Column(String)
    latitude = Column(Float)
    longitude = Column(Float)
    icon_type = Column(String)
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


