import ee

def initialize_gee():
    """
    Authenticates and initializes the Google Earth Engine Python API.
    Run this script ONCE to log in via your web browser.
    """
    try:
        print("Starting Earth Engine Authentication...")
       
        ee.Authenticate() 
        
        ee.Initialize()
        print("✅ Authentication successful! Earth Engine is ready to use.")
        
    except Exception as e:
        print(f"❌ Error during authentication: {e}")
        print("Ensure you are registered at code.earthengine.google.com")

if __name__ == "__main__":
    initialize_gee()