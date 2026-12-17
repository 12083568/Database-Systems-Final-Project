# Database Systems Final Project

## Insurance Health Analytics System

This project integrates the relational database, data lake,
machine learning models, and application developed in
Parts I-IV of the Database Systems course.

## Features

- County-level diabetes prevalence analysis
- Linear Regression and Random Forest predictions
- Model performance comparison
- State-level health statistics
- Automated data change detection and model retraining
- PostgreSQL integration through SQLAlchemy ORM
- Materialized views and query optimization

## Technologies

- Python
- Streamlit
- SQLAlchemy
- Supabase PostgreSQL
- Scikit-learn
- Pandas

## Setup

Create a Python virtual environment and install dependencies:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt

Create a .env file based on .env.example and configure
the PostgreSQL database connection.

The application requires the insurance database schema
and data developed in Parts II and III.

## Run the Application

    python -m streamlit run app.py

## Run the Data Pipeline

Check for data changes and retrain when necessary:

    python pipeline.py

Enable automatic monitoring every 60 seconds:

    python pipeline.py --watch

Force model retraining:

    python pipeline.py --force

## Project Structure

- app.py: Streamlit dashboard
- database.py: Database connection management
- models.py: SQLAlchemy ORM mappings
- pipeline.py: Automated data pipeline
- train_model.py: Machine learning training and evaluation
- Data lake/: Raw and curated datasets
- results/: Trained models and evaluation results
- previous_parts/: Previous project deliverables

## Responsible Data Usage

The application is intended for aggregate health analysis
and resource planning, not individual insurance pricing.

## Data Sources

- CDC PLACES
- CDC BRFSS
- CDC Social Vulnerability Index
