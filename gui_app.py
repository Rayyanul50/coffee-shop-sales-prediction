# gui_app.py - Professional GUI with customtkinter
import customtkinter as ctk
from tkinter import ttk, messagebox
import tkinter as tk
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
import seaborn as sns
from datetime import datetime
import threading
from typing import Optional
import logging

from database import db_instance
from data_generator import SalesDataGenerator
from ml_model import SalesPredictor
from config import APP_CONFIG

# Configure appearance
ctk.set_appearance_mode(APP_CONFIG['theme'])
ctk.set_default_color_theme("blue")

logger = logging.getLogger(__name__)

class CoffeeShopSalesApp:
    """Professional Coffee Shop Sales Prediction Application"""
    
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title(f"{APP_CONFIG['app_name']} v{APP_CONFIG['app_version']}")
        self.root.geometry(APP_CONFIG['window_size'])
        self.root.minsize(1200, 700)
        
        # Initialize components
        self.data_generator = SalesDataGenerator()
        self.predictor = SalesPredictor()
        self.data = None
        
        # Setup GUI
        self.setup_styles()
        self.create_widgets()
        
        # Load initial data
        self.load_initial_data()
    
    def setup_styles(self):
        """Setup custom styles"""
        self.colors = {
            'primary': '#2E8B57',
            'secondary': '#4169E1',
            'success': '#28a745',
            'danger': '#dc3545',
            'warning': '#ffc107',
            'info': '#17a2b8',
            'dark': '#343a40',
            'light': '#f8f9fa'
        }
    
    def create_widgets(self):
        """Create main application widgets"""
        # Create header
        self.create_header()
        
        # Create main notebook (tabbed interface)
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Create tabs
        self.create_prediction_tab()
        self.create_analytics_tab()
        self.create_data_management_tab()
        self.create_database_tab()
        
        # Create status bar
        self.create_status_bar()
    
    def create_header(self):
        """Create application header"""
        header_frame = ctk.CTkFrame(self.root, height=80, fg_color=self.colors['primary'])
        header_frame.pack(fill='x')
        
        # Company logo/name
        title_label = ctk.CTkLabel(
            header_frame, 
            text="☕ COFFEE SHOP SALES PREDICTION SYSTEM",
            font=ctk.CTkFont(size=24, weight="bold"),
            text_color="white"
        )
        title_label.pack(side='left', padx=20, pady=20)
        
        # Current date/time
        self.time_label = ctk.CTkLabel(
            header_frame,
            text="",
            font=ctk.CTkFont(size=14),
            text_color="white"
        )
        self.time_label.pack(side='right', padx=20, pady=20)
        self.update_time()
    
    def create_prediction_tab(self):
        """Create prediction tab with input form and results"""
        self.prediction_tab = ctk.CTkFrame(self.notebook)
        self.notebook.add(self.prediction_tab, text="🎯 Sales Prediction")
        
        # Main container
        main_container = ctk.CTkFrame(self.prediction_tab)
        main_container.pack(fill='both', expand=True, padx=20, pady=20)
        
        # Left panel - Input form
        input_panel = ctk.CTkFrame(main_container)
        input_panel.pack(side='left', fill='both', expand=True, padx=(0, 10))
        
        ctk.CTkLabel(
            input_panel, 
            text="Input Parameters",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=10)
        
        # Create input fields
        self.input_vars = {}
        fields = [
            ("Hour (6-22):", "hour", 12, 6, 22),
            ("Temperature (°C):", "temperature", 20.0, -10, 45),
            ("Promotion Active:", "promotion", False, None, None)
        ]
        
        for label, key, default, min_val, max_val in fields:
            frame = ctk.CTkFrame(input_panel)
            frame.pack(fill='x', padx=20, pady=5)
            
            ctk.CTkLabel(frame, text=label, width=150).pack(side='left')
            
            if isinstance(default, bool):
                var = ctk.BooleanVar(value=default)
                ctk.CTkSwitch(frame, text="", variable=var).pack(side='left')
            else:
                var = ctk.IntVar(value=default) if isinstance(default, int) else ctk.DoubleVar(value=default)
                spinner = ctk.CTkEntry(frame, textvariable=var, width=100)
                spinner.pack(side='left')
            
            self.input_vars[key] = var
        
        # Dropdown fields
        dropdown_frame = ctk.CTkFrame(input_panel)
        dropdown_frame.pack(fill='x', padx=20, pady=5)
        
        ctk.CTkLabel(dropdown_frame, text="Day of Week:", width=150).pack(side='left')
        self.day_var = ctk.StringVar(value="Monday")
        days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        day_combo = ctk.CTkComboBox(dropdown_frame, values=days, variable=self.day_var, width=200)
        day_combo.pack(side='left')
        
        dropdown_frame2 = ctk.CTkFrame(input_panel)
        dropdown_frame2.pack(fill='x', padx=20, pady=5)
        
        ctk.CTkLabel(dropdown_frame2, text="Weather:", width=150).pack(side='left')
        self.weather_var = ctk.StringVar(value="Sunny")
        weathers = ['Sunny', 'Cloudy', 'Rainy', 'Snowy', 'Foggy']
        weather_combo = ctk.CTkComboBox(dropdown_frame2, values=weathers, variable=self.weather_var, width=200)
        weather_combo.pack(side='left')
        
        dropdown_frame3 = ctk.CTkFrame(input_panel)
        dropdown_frame3.pack(fill='x', padx=20, pady=5)
        
        ctk.CTkLabel(dropdown_frame3, text="Drink Category:", width=150).pack(side='left')
        self.drink_var = ctk.StringVar(value="Latte")
        drinks = ['Espresso', 'Latte', 'Cappuccino', 'Americano', 'Mocha', 'Tea', 'Hot Chocolate', 'Iced Coffee']
        drink_combo = ctk.CTkComboBox(dropdown_frame3, values=drinks, variable=self.drink_var, width=200)
        drink_combo.pack(side='left')
        
        # Predict button
        predict_btn = ctk.CTkButton(
            input_panel,
            text="🔮 Generate Prediction",
            command=self.make_prediction,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold")
        )
        predict_btn.pack(pady=20)
        
        # Right panel - Results
        results_panel = ctk.CTkFrame(main_container)
        results_panel.pack(side='right', fill='both', expand=True, padx=(10, 0))
        
        ctk.CTkLabel(
            results_panel,
            text="Prediction Results",
            font=ctk.CTkFont(size=18, weight="bold")
        ).pack(pady=10)
        
        # Results text area
        self.results_text = ctk.CTkTextbox(results_panel, height=300, font=ctk.CTkFont(size=12))
        self.results_text.pack(fill='both', expand=True, padx=10, pady=10)
        
        # Model metrics
        self.metrics_frame = ctk.CTkFrame(results_panel)
        self.metrics_frame.pack(fill='x', padx=10, pady=10)
        
        self.metrics_label = ctk.CTkLabel(
            self.metrics_frame,
            text="Model Metrics: Not yet trained",
            font=ctk.CTkFont(size=12)
        )
        self.metrics_label.pack()
    
    def create_analytics_tab(self):
        """Create analytics tab with visualizations"""
        self.analytics_tab = ctk.CTkFrame(self.notebook)
        self.notebook.add(self.analytics_tab, text="📊 Analytics Dashboard")
        
        # Control panel
        control_panel = ctk.CTkFrame(self.analytics_tab)
        control_panel.pack(fill='x', padx=10, pady=10)
        
        # Buttons for different charts
        chart_buttons = [
            ("Hourly Sales", self.plot_hourly_sales),
            ("Daily Revenue", self.plot_daily_revenue),
            ("Weather Impact", self.plot_weather_impact),
            ("Promotion Effect", self.plot_promotion_effect),
            ("Drink Popularity", self.plot_drink_popularity),
            ("Revenue Trends", self.plot_revenue_trends)
        ]
        
        for text, command in chart_buttons:
            btn = ctk.CTkButton(control_panel, text=text, command=command, width=120)
            btn.pack(side='left', padx=5)
        
        # Chart display area
        self.chart_frame = ctk.CTkFrame(self.analytics_tab)
        self.chart_frame.pack(fill='both', expand=True, padx=10, pady=10)
    
    def create_data_management_tab(self):
        """Create data management tab"""
        self.data_tab = ctk.CTkFrame(self.notebook)
        self.notebook.add(self.data_tab, text="💾 Data Management")
        
        # Control buttons
        btn_frame = ctk.CTkFrame(self.data_tab)
        btn_frame.pack(fill='x', padx=10, pady=10)
        
        generate_btn = ctk.CTkButton(
            btn_frame,
            text="Generate New Data",
            command=self.generate_new_data,
            fg_color=self.colors['success']
        )
        generate_btn.pack(side='left', padx=5)
        
        train_btn = ctk.CTkButton(
            btn_frame,
            text="Train Models",
            command=self.train_models,
            fg_color=self.colors['info']
        )
        train_btn.pack(side='left', padx=5)
        
        # Data preview
        preview_frame = ctk.CTkFrame(self.data_tab)
        preview_frame.pack(fill='both', expand=True, padx=10, pady=10)
        
        ctk.CTkLabel(
            preview_frame,
            text="Data Preview",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=5)
        
        # Treeview for data preview
        self.tree_frame = ctk.CTkFrame(preview_frame)
        self.tree_frame.pack(fill='both', expand=True)
        
        # Statistics
        stats_frame = ctk.CTkFrame(self.data_tab)
        stats_frame.pack(fill='x', padx=10, pady=10)
        
        self.stats_text = ctk.CTkTextbox(stats_frame, height=100)
        self.stats_text.pack(fill='x', padx=10, pady=10)
    
    def create_database_tab(self):
        """Create IBM DB2 management tab"""
        self.db_tab = ctk.CTkFrame(self.notebook)
        self.notebook.add(self.db_tab, text="🗄️ IBM DB2 Manager")
        
        # Status indicator
        status_frame = ctk.CTkFrame(self.db_tab)
        status_frame.pack(fill='x', padx=20, pady=10)
        
        self.db_status = ctk.CTkLabel(
            status_frame,
            text="Database Status: Checking connection...",
            font=ctk.CTkFont(size=12)
        )
        self.db_status.pack(side='left', padx=10)
        
        # Buttons
        btn_frame = ctk.CTkFrame(self.db_tab)
        btn_frame.pack(fill='x', padx=20, pady=10)
        
        ctk.CTkButton(
            btn_frame,
            text="Check Connection",
            command=self.check_db_connection,
            fg_color=self.colors['info']
        ).pack(side='left', padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Create Tables",
            command=self.create_db_tables,
            fg_color=self.colors['primary']
        ).pack(side='left', padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Save Data to DB2",
            command=self.save_to_db2,
            fg_color=self.colors['success']
        ).pack(side='left', padx=5)
        
        ctk.CTkButton(
            btn_frame,
            text="Load from DB2",
            command=self.load_from_db2,
            fg_color=self.colors['warning']
        ).pack(side='left', padx=5)
        
        # Database statistics
        db_stats_frame = ctk.CTkFrame(self.db_tab)
        db_stats_frame.pack(fill='both', expand=True, padx=20, pady=10)
        
        ctk.CTkLabel(
            db_stats_frame,
            text="Database Statistics",
            font=ctk.CTkFont(size=14, weight="bold")
        ).pack(pady=5)
        
        self.db_stats_text = ctk.CTkTextbox(db_stats_frame, height=200)
        self.db_stats_text.pack(fill='both', expand=True, padx=10, pady=10)
    
    def create_status_bar(self):
        """Create status bar"""
        self.status_bar = ctk.CTkLabel(
            self.root,
            text="Ready",
            font=ctk.CTkFont(size=11),
            anchor='w'
        )
        self.status_bar.pack(side='bottom', fill='x', padx=10, pady=5)
    
    def update_time(self):
        """Update time display"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.configure(text=current_time)
        self.root.after(1000, self.update_time)
    
    def load_initial_data(self):
        """Load initial data and train models"""
        self.status_bar.configure(text="Generating initial data...")
        threading.Thread(target=self._generate_and_train, daemon=True).start()
    
    def _generate_and_train(self):
        """Generate data and train models in background"""
        try:
            self.data = self.data_generator.generate_data()
            self.train_models()
            self.update_data_preview()
            self.update_statistics()
            self.status_bar.configure(text="Ready - Data and models loaded")
        except Exception as e:
            logger.error(f"Initialization error: {e}")
            self.status_bar.configure(text=f"Error: {str(e)}")
    
    def make_prediction(self):
        """Make sales prediction"""
        if self.predictor.customers_model is None:
            messagebox.showwarning("Warning", "Please train the models first!")
            return
        
        try:
            # Collect input data
            day_of_week = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 
                          'Friday', 'Saturday', 'Sunday'].index(self.day_var.get())
            
            input_data = {
                'hour': self.input_vars['hour'].get(),
                'day_of_week': day_of_week,
                'is_weekend': 1 if day_of_week >= 5 else 0,
                'temperature': self.input_vars['temperature'].get(),
                'weather_condition': self.weather_var.get(),
                'promotion': 1 if self.input_vars['promotion'].get() else 0,
                'drink_category': self.drink_var.get(),
                'payment_method': 'Credit Card'  # Default
            }
            
            # Make prediction
            result = self.predictor.predict(input_data)
            
            # Display results
            self.results_text.delete("1.0", "end")
            self.results_text.insert("1.0", self.format_prediction_results(input_data, result))
            
            # Save to database
            db_instance.save_prediction(input_data, result)
            
        except Exception as e:
            messagebox.showerror("Error", f"Prediction failed: {str(e)}")
    
    def format_prediction_results(self, input_data: dict, result: dict) -> str:
        """Format prediction results for display"""
        text = "=" * 60 + "\n"
        text += "☕ SALES PREDICTION RESULTS\n"
        text += "=" * 60 + "\n\n"
        
        text += "📋 INPUT PARAMETERS:\n"
        text += f"   • Hour: {input_data['hour']}:00\n"
        text += f"   • Day: {self.day_var.get()}\n"
        text += f"   • Temperature: {input_data['temperature']}°C\n"
        text += f"   • Weather: {input_data['weather_condition']}\n"
        text += f"   • Promotion: {'Active' if input_data['promotion'] else 'Inactive'}\n"
        text += f"   • Popular Drink: {input_data['drink_category']}\n\n"
        
        text += "=" * 60 + "\n"
        text += "🎯 PREDICTIONS:\n"
        text += "=" * 60 + "\n\n"
        text += f"   👥 Expected Customers: {result['predicted_customers']}\n"
        text += f"   💰 Expected Revenue: ${result['predicted_revenue']:,.2f}\n"
        text += f"   📊 Confidence Score: {result['confidence_score']:.1%}\n\n"
        
        # Recommendations
        if result['predicted_customers'] > 50:
            text += "📈 RECOMMENDATION: HIGH TRAFFIC EXPECTED!\n"
            text += "   • Add 3-4 extra staff members\n"
            text += "   • Prepare extra ingredients and supplies\n"
            text += "   • Extend operating hours if possible\n"
        elif result['predicted_customers'] > 30:
            text += "📊 RECOMMENDATION: MODERATE TRAFFIC\n"
            text += "   • Normal staffing is sufficient\n"
            text += "   • Ensure all equipment is ready\n"
        else:
            text += "⏰ RECOMMENDATION: LOW TRAFFIC EXPECTED\n"
            text += "   • Consider running special promotions\n"
            text += "   • Use time for staff training\n"
        
        text += "\n" + "=" * 60 + "\n"
        return text
    
    def train_models(self):
        """Train machine learning models"""
        if self.data is None or self.data.empty:
            messagebox.showwarning("Warning", "No data available for training!")
            return
        
        self.status_bar.configure(text="Training models...")
        
        def train():
            try:
                metrics = self.predictor.train(self.data)
                self.predictor.save_models()
                
                # Update metrics display
                metrics_text = (
                    f"📊 Model Metrics:\n"
                    f"   Customers MAE: {metrics['customers_mae']:.2f}\n"
                    f"   Revenue MAE: ${metrics['revenue_mae']:.2f}\n"
                    f"   Accuracy (R²): {metrics['customers_r2']:.2%}"
                )
                
                self.metrics_label.configure(text=metrics_text)
                self.status_bar.configure(text="Models trained successfully!")
                
            except Exception as e:
                logger.error(f"Training error: {e}")
                self.status_bar.configure(text=f"Training failed: {str(e)}")
        
        threading.Thread(target=train, daemon=True).start()
    
    def generate_new_data(self):
        """Generate new synthetic data"""
        self.status_bar.configure(text="Generating new data...")
        
        def generate():
            self.data = self.data_generator.generate_data()
            self.update_data_preview()
            self.update_statistics()
            self.status_bar.configure(text=f"Generated {len(self.data)} records")
            messagebox.showinfo("Success", f"Generated {len(self.data)} records successfully!")
        
        threading.Thread(target=generate, daemon=True).start()
    
    def update_data_preview(self):
        """Update data preview in treeview"""
        if self.data is None:
            return
        
        # Clear existing treeview
        for widget in self.tree_frame.winfo_children():
            widget.destroy()
        
        # Create new treeview
        tree = ttk.Treeview(self.tree_frame)
        scroll_y = ttk.Scrollbar(self.tree_frame, orient='vertical', command=tree.yview)
        scroll_x = ttk.Scrollbar(self.tree_frame, orient='horizontal', command=tree.xview)
        tree.configure(yscrollcommand=scroll_y.set, xscrollcommand=scroll_x.set)
        
        # Configure columns
        columns = list(self.data.columns)
        tree['columns'] = columns
        tree['show'] = 'headings'
        
        for col in columns:
            tree.heading(col, text=col)
            tree.column(col, width=100)
        
        # Insert data
        for _, row in self.data.head(100).iterrows():
            tree.insert('', 'end', values=[str(row[col]) for col in columns])
        
        tree.pack(side='left', fill='both', expand=True)
        scroll_y.pack(side='right', fill='y')
        scroll_x.pack(side='bottom', fill='x')
    
    def update_statistics(self):
        """Update statistics display"""
        if self.data is None:
            return
        
        stats = f"""
📊 DATASET STATISTICS
{'=' * 40}

Total Records: {len(self.data):,}
Total Revenue: ${self.data['total_revenue'].sum():,.2f}
Average Revenue/Day: ${self.data.groupby('sale_date')['total_revenue'].sum().mean():,.2f}
Average Customers/Day: {self.data.groupby('sale_date')['customer_count'].sum().mean():.0f}
Peak Hour: {self.data.groupby('sale_hour')['customer_count'].mean().idxmax()}:00
Date Range: {self.data['sale_date'].min()} to {self.data['sale_date'].max()}

Highest Revenue Day: {self.data.loc[self.data['total_revenue'].idxmax(), 'sale_date']}
Most Popular Drink: {self.data.groupby('drink_category')['customer_count'].sum().idxmax()}
        """
        
        self.stats_text.delete("1.0", "end")
        self.stats_text.insert("1.0", stats)
    
    def check_db_connection(self):
        """Check IBM DB2 connection"""
        if db_instance.connection:
            self.db_status.configure(text="✅ Database Status: Connected", text_color="green")
            messagebox.showinfo("Success", "Successfully connected to IBM DB2!")
        else:
            self.db_status.configure(text="❌ Database Status: Disconnected", text_color="red")
            messagebox.showerror("Error", "Failed to connect to IBM DB2. Please check your credentials.")
    
    def create_db_tables(self):
        """Create database tables"""
        if db_instance.create_tables():
            messagebox.showinfo("Success", "Tables created successfully!")
        else:
            messagebox.showerror("Error", "Failed to create tables!")
    
    def save_to_db2(self):
        """Save data to IBM DB2"""
        if self.data is None:
            messagebox.showwarning("Warning", "No data to save!")
            return
        
        self.status_bar.configure(text="Saving to IBM DB2...")
        
        def save():
            count = db_instance.insert_sales_batch(self.data)
            self.status_bar.configure(text=f"Saved {count} records to DB2")
            messagebox.showinfo("Success", f"Saved {count} records to IBM DB2!")
            self.update_db_stats()
        
        threading.Thread(target=save, daemon=True).start()
    
    def load_from_db2(self):
        """Load data from IBM DB2"""
        self.status_bar.configure(text="Loading from IBM DB2...")
        
        def load():
            self.data = db_instance.load_sales_data()
            if not self.data.empty:
                self.update_data_preview()
                self.update_statistics()
                self.status_bar.configure(text=f"Loaded {len(self.data)} records from DB2")
                messagebox.showinfo("Success", f"Loaded {len(self.data)} records from DB2!")
                self.train_models()
            else:
                messagebox.showwarning("Warning", "No data found in database!")
        
        threading.Thread(target=load, daemon=True).start()
    
    def update_db_stats(self):
        """Update database statistics display"""
        stats = db_instance.get_statistics()
        if stats:
            text = f"""
📊 DATABASE STATISTICS
{'=' * 40}

Total Records in DB: {stats.get('total_records', 0):,}
Total Revenue: ${stats.get('total_revenue', 0):,.2f}
Average Revenue: ${stats.get('avg_revenue', 0):,.2f}
Average Customers: {stats.get('avg_customers', 0):.0f}
Earliest Date: {stats.get('earliest_date', 'N/A')}
Latest Date: {stats.get('latest_date', 'N/A')}
Unique Days: {stats.get('unique_days', 0)}
            """
            self.db_stats_text.delete("1.0", "end")
            self.db_stats_text.insert("1.0", text)
    
    # Analytics visualization methods
    def plot_hourly_sales(self):
        self._clear_chart()
        if self.data is None: return
        
        fig, ax = plt.subplots(figsize=(10, 6))
        hourly = self.data.groupby('sale_hour')['total_revenue'].mean()
        ax.bar(hourly.index, hourly.values, color='#2E8B57', alpha=0.7)
        ax.set_xlabel('Hour of Day', fontsize=12)
        ax.set_ylabel('Average Revenue ($)', fontsize=12)
        ax.set_title('Average Revenue by Hour', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        self._display_chart(fig)
    
    def plot_daily_revenue(self):
        self._clear_chart()
        if self.data is None: return
        
        fig, ax = plt.subplots(figsize=(10, 6))
        daily = self.data.groupby('day_of_week')['total_revenue'].sum()
        days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
        ax.bar(days, daily.values, color='#4169E1', alpha=0.7)
        ax.set_xlabel('Day of Week', fontsize=12)
        ax.set_ylabel('Total Revenue ($)', fontsize=12)
        ax.set_title('Total Revenue by Day of Week', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        self._display_chart(fig)
    
    def plot_weather_impact(self):
        self._clear_chart()
        if self.data is None: return
        
        fig, ax = plt.subplots(figsize=(10, 6))
        weather_impact = self.data.groupby('weather_condition')['total_revenue'].mean().sort_values()
        ax.barh(weather_impact.index, weather_impact.values, color='#17a2b8', alpha=0.7)
        ax.set_xlabel('Average Revenue ($)', fontsize=12)
        ax.set_ylabel('Weather Condition', fontsize=12)
        ax.set_title('Weather Impact on Revenue', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        self._display_chart(fig)
    
    def plot_promotion_effect(self):
        self._clear_chart()
        if self.data is None: return
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
        promo_revenue = self.data.groupby('is_promotion')['total_revenue'].mean()
        promo_customers = self.data.groupby('is_promotion')['customer_count'].mean()
        
        ax1.bar(['No', 'Promo'], promo_revenue.values, color=['#dc3545', '#28a745'])
        ax1.set_ylabel('Avg Revenue ($)')
        ax1.set_title('Revenue Impact')
        ax1.grid(True, alpha=0.3)
        
        ax2.bar(['No', 'Promo'], promo_customers.values, color=['#dc3545', '#28a745'])
        ax2.set_ylabel('Avg Customers')
        ax2.set_title('Customer Impact')
        ax2.grid(True, alpha=0.3)
        
        plt.tight_layout()
        self._display_chart(fig)
    
    def plot_drink_popularity(self):
        self._clear_chart()
        if self.data is None: return
        
        fig, ax = plt.subplots(figsize=(12, 6))
        drinks = self.data.groupby('drink_category')['customer_count'].sum().sort_values(ascending=True)
        ax.barh(drinks.index, drinks.values, color='#8B4513', alpha=0.7)
        ax.set_xlabel('Total Customers', fontsize=12)
        ax.set_ylabel('Drink Category', fontsize=12)
        ax.set_title('Drink Popularity', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        self._display_chart(fig)
    
    def plot_revenue_trends(self):
        self._clear_chart()
        if self.data is None: return
        
        fig, ax = plt.subplots(figsize=(12, 6))
        daily_revenue = self.data.groupby('sale_date')['total_revenue'].sum()
        ax.plot(daily_revenue.index, daily_revenue.values, color='#2E8B57', linewidth=2)
        ax.set_xlabel('Date', fontsize=12)
        ax.set_ylabel('Daily Revenue ($)', fontsize=12)
        ax.set_title('Daily Revenue Trends', fontsize=14, fontweight='bold')
        ax.grid(True, alpha=0.3)
        plt.xticks(rotation=45)
        plt.tight_layout()
        self._display_chart(fig)
    
    def _clear_chart(self):
        """Clear chart frame"""
        for widget in self.chart_frame.winfo_children():
            widget.destroy()
    
    def _display_chart(self, fig):
        """Display chart in frame"""
        canvas = FigureCanvasTkAgg(fig, self.chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = CoffeeShopSalesApp()
    app.run()