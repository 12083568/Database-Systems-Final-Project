from sqlalchemy import Column, BigInteger, Integer
from sqlalchemy import String, Float, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class GeoArea(Base):
    __tablename__ = "geo_area"
    __table_args__ = {"schema": "insurance"}

    geo_area_id = Column(BigInteger, primary_key=True)
    geography_code = Column(String)
    geography_type = Column(String)
    state_code = Column(String)


class CountyHealthPrediction(Base):
    __tablename__ = "county_health_prediction"
    __table_args__ = {"schema": "insurance"}

    prediction_id = Column(BigInteger, primary_key=True)
    geo_area_id = Column(
        BigInteger,
        ForeignKey("insurance.geo_area.geo_area_id")
    )
    period_year = Column(Integer)
    model_name = Column(String)
    actual_prevalence = Column(Float)
    predicted_prevalence = Column(Float)
