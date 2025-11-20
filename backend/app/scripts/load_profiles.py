"""
Script to load rack profiles from Excel file into database
"""
import sys
import os
import json
import pandas as pd
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from app.db.session import SessionLocal
from app.models.profile import Profile, ProfileType
from app.config import settings


def load_profiles_from_excel(excel_path: str = "data/rack_profiles_SSK.xlsx"):
    """
    Load profiles from Excel file into database.
    Expected Excel structure:
    - Code: profile code
    - Name: profile name
    - Type: FRAME, TRAVERSE, CROSSBAR, or BOARD
    - Max Load (kg): maximum load in kg
    - Dimensions: JSON string or columns for dimensions
    - Material: material type
    - Series: profile series
    """
    db = SessionLocal()
    
    try:
        # Check if file exists
        if not os.path.exists(excel_path):
            print(f"Warning: Excel file not found at {excel_path}")
            print("Creating sample profiles...")
            create_sample_profiles(db)
            return
        
        # Read Excel file
        df = pd.read_excel(excel_path)
        
        print(f"Loaded {len(df)} rows from Excel file")
        
        # Process each row
        for index, row in df.iterrows():
            try:
                # Extract data
                code = str(row.get('Code', row.get('code', '')))
                name = str(row.get('Name', row.get('name', '')))
                type_str = str(row.get('Type', row.get('type', 'FRAME'))).upper()
                max_load = int(row.get('Max Load (kg)', row.get('max_load_kg', 0)) or 0)
                material = str(row.get('Material', row.get('material', '')) or '')
                series = str(row.get('Series', row.get('series', '')) or '')
                
                # Parse dimensions
                dimensions = {}
                if 'Dimensions' in row and pd.notna(row['Dimensions']):
                    try:
                        dimensions = json.loads(row['Dimensions'])
                    except:
                        dimensions = {}
                
                # Map type string to ProfileType enum
                type_mapping = {
                    'FRAME': ProfileType.FRAME,
                    'TRAVERSE': ProfileType.TRAVERSE,
                    'CROSSBAR': ProfileType.CROSSBAR,
                    'BOARD': ProfileType.BOARD,
                }
                profile_type = type_mapping.get(type_str, ProfileType.FRAME)
                
                # Check if profile already exists
                existing = db.query(Profile).filter(Profile.code == code).first()
                if existing:
                    print(f"Profile {code} already exists, skipping...")
                    continue
                
                # Create profile
                profile = Profile(
                    code=code,
                    name=name,
                    type=profile_type,
                    max_load_kg=max_load if max_load > 0 else None,
                    dimensions_json=dimensions if dimensions else None,
                    material=material if material else None,
                    series=series if series else None
                )
                
                db.add(profile)
                print(f"Added profile: {code} - {name}")
                
            except Exception as e:
                print(f"Error processing row {index}: {e}")
                continue
        
        db.commit()
        print(f"Successfully loaded profiles from {excel_path}")
        
    except Exception as e:
        print(f"Error loading profiles: {e}")
        db.rollback()
        raise
    finally:
        db.close()


def create_sample_profiles(db: SessionLocal):
    """
    Create sample profiles if Excel file is not available.
    """
    sample_profiles = [
        {
            "code": "FRAME_C50",
            "name": "Рама серия CИ50",
            "type": ProfileType.FRAME,
            "max_load_kg": None,
            "dimensions_json": {"profile": "CИ50", "height": "по проекту"},
            "material": "Сталь",
            "series": "CИ50"
        },
        {
            "code": "CИ50 тр. 1500",
            "name": "Траверса CИ50 1500 мм",
            "type": ProfileType.TRAVERSE,
            "max_load_kg": 360,
            "dimensions_json": {"length": 1500, "profile": "40x40x1.5"},
            "material": "Сталь",
            "series": "CИ50"
        },
        {
            "code": "CИ50 тр. 1800",
            "name": "Траверса CИ50 1800 мм",
            "type": ProfileType.TRAVERSE,
            "max_load_kg": 660,
            "dimensions_json": {"length": 1800, "profile": "60x40x1.5"},
            "material": "Сталь",
            "series": "CИ50"
        },
        {
            "code": "CИ50 тр. 2100",
            "name": "Траверса CИ50 2100 мм",
            "type": ProfileType.TRAVERSE,
            "max_load_kg": 480,
            "dimensions_json": {"length": 2100, "profile": "60x40x1.5"},
            "material": "Сталь",
            "series": "CИ50"
        },
        {
            "code": "CROSSBAR_40x20x1.5",
            "name": "Перемычка 40×20×1.5",
            "type": ProfileType.CROSSBAR,
            "max_load_kg": None,
            "dimensions_json": {"profile": "40x20x1.5"},
            "material": "Сталь",
            "series": "CИ50"
        },
    ]
    
    for profile_data in sample_profiles:
        existing = db.query(Profile).filter(Profile.code == profile_data["code"]).first()
        if not existing:
            profile = Profile(**profile_data)
            db.add(profile)
            print(f"Created sample profile: {profile_data['code']}")
    
    db.commit()
    print("Sample profiles created successfully")


if __name__ == "__main__":
    import json
    # Try to load from Excel, fall back to sample profiles
    load_profiles_from_excel()

