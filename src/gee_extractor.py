import ee # pyright: ignore[reportMissingImports]
import time
def extract_mumbai_data(project_id):
    # 1. Initialize GEE
    print(f"Initializing Earth Engine for project: {project_id}")
    try:
        ee.Initialize(project=project_id)
    except Exception as e:
        print("You need to log in first! Opening your browser...")
        ee.Authenticate()
        ee.Initialize(project=project_id)

    # 2. Define Mumbai Bounding Box (Longitude, Latitude)
    mumbai_roi = ee.Geometry.Rectangle([72.77, 18.89, 73.12, 19.33])

    # 3. Timeframe: The hot, dry months for clear skies
    start_date = '2025-03-01'
    end_date = '2025-05-31'

    # 4. Fetch Landsat 8 Collection (Level 2 - Surface Temp & Reflectance)
    print("Querying Landsat 8 Data...")
    dataset = (ee.ImageCollection('LANDSAT/LC08/C02/T1_L2')
               .filterBounds(mumbai_roi)
               .filterDate(start_date, end_date)
               .filter(ee.Filter.lt('CLOUD_COVER', 5)))

    # Clean composite image (median)
    image = dataset.median()

    # 5. Define Calculation Functions
    def calculate_indices(img):
        # NDVI (Trees): Bands 5 & 4
        ndvi = img.normalizedDifference(['SR_B5', 'SR_B4']).rename('NDVI')
        
        # NDBI (Concrete): Bands 6 & 5
        ndbi = img.normalizedDifference(['SR_B6', 'SR_B5']).rename('NDBI')
        
        # LST (Temperature in Celsius): Apply scale factors
        lst_kelvin = img.select('ST_B10').multiply(0.00341802).add(149.0)
        lst_celsius = lst_kelvin.subtract(273.15).rename('LST_Celsius')
        
        return img.addBands([ndvi, ndbi, lst_celsius])

    # Apply calculations
    print("Calculating Thermal and Vegetation Indices...")
    processed_image = calculate_indices(image)

    # 6. Select features and add Latitude/Longitude coordinates
    print("Adding geographic coordinates...")
    final_image = processed_image.select(['LST_Celsius', 'NDVI', 'NDBI']).addBands(ee.Image.pixelLonLat())

    # 7. Convert the Image to a Table by sampling the pixels (CRUCIAL FIX)
    print("Sampling pixels to convert Image to Table...")
    sampled_features = final_image.sample(
        region=mumbai_roi,
        scale=100, # 100-meter resolution
        numPixels=1000000, # Safe limit to prevent memory overload
        geometries=False 
    )

    # 8. Export the TABLE to Google Drive
    print("Starting Export to Google Drive...")
    export_task = ee.batch.Export.table.toDrive(
        collection=sampled_features,
        description='Mumbai_Heat_Data',
        folder='EarthEngineData', 
        fileNamePrefix='california_lst_features',
        fileFormat='CSV'
    )

    export_task.start()
    
    # 9. Monitor task
    print("Export Task Submitted! Monitoring status...")
    while export_task.active():
        print(f"Polling... Task state: {export_task.status()['state']}")
        time.sleep(15)

    print("✅ Export Complete! Check your Google Drive.")

if __name__ == "__main__":
    # ---> PUT YOUR GEE PROJECT ID HERE <---
    MY_PROJECT_ID = 'theta-cider-478214-b4' 
    extract_mumbai_data(MY_PROJECT_ID)