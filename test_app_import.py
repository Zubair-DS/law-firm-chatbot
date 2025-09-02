"""
Simple test script to check if the app can be loaded
"""

try:
    print("Testing app import...")
    from app.main import app
    print("✅ App imported successfully!")
    print(f"App type: {type(app)}")
    print(f"App title: {app.title if hasattr(app, 'title') else 'No title'}")
except Exception as e:
    print(f"❌ Error importing app: {e}")
    import traceback
    traceback.print_exc()
