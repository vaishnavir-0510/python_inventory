import argparse
import sys
from pathlib import Path

def parse_arguments():
    """Parse command line arguments"""
    parser = argparse.ArgumentParser(description="Inventory Management System")
    parser.add_argument(
        "--mode", 
        choices=["gui", "api"], 
        default="gui",
        help="Run in GUI or API mode (default: gui)"
    )
    return parser.parse_args()

def run_gui():
    """Run the GUI application"""
    from src.interfaces.web.gui.app import run_gui as run_gui_app
    run_gui_app()

def run_api():
    """Run the API server"""
    import uvicorn
    from src.interfaces.web.main import app
    uvicorn.run(app, host="0.0.0.0", port=8000)

def main():
    """Main entry point for the application"""
    # Add the src directory to the Python path
    sys.path.append(str(Path(__file__).parent))
    
    args = parse_arguments()
    
    if args.mode == "gui":
        run_gui()
    else:  # api mode
        run_api()

if __name__ == "__main__":
    main()
