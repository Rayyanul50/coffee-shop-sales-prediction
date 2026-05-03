# main.py - Main application entry point
import sys
import logging
from gui_app import CoffeeShopSalesApp

def setup_logging():
    """Setup logging configuration"""
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler('coffee_shop.log'),
            logging.StreamHandler(sys.stdout)
        ]
    )

def main():
    """Main application entry point"""
    print("=" * 60)
    print("☕ COFFEE SHOP SALES PREDICTION SYSTEM")
    print("=" * 60)
    print(f"Version: 2.0.0")
    print(f"IBM DB2 Integration: Enabled")
    print("=" * 60)
    print("\nStarting application...\n")
    
    # Setup logging
    setup_logging()
    
    # Run application
    app = CoffeeShopSalesApp()
    app.run()

if __name__ == "__main__":
    main()