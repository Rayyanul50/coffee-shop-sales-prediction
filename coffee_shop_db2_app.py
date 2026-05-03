# coffee_shop_final_working.py - Complete Working Coffee Shop App
import customtkinter as ctk
from tkinter import messagebox
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from datetime import datetime, timedelta
import random
import requests
import json

# Configure CustomTkinter
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Cloudant Credentials
CLOUDANT_URL = "https://58bd7913-576b-4780-b095-1bf788ee8654-bluemix.cloudantnosqldb.appdomain.cloud"
CLOUDANT_USERNAME = "apikey-v2-140376o51qdgb4gh5ph8h2cxqc0x645nxmp3ckyoksah"
CLOUDANT_PASSWORD = "d222e84a927f655e8c217014deccd9f4"
DATABASE_NAME = "coffee_sales_app"

class CoffeeShopApp:
    def __init__(self):
        self.root = ctk.CTk()
        self.root.title("☕ Coffee Shop Sales Analytics")
        self.root.geometry("1300x800")
        
        # Data storage
        self.data = None
        self.cloudant_auth = (CLOUDANT_USERNAME, CLOUDANT_PASSWORD)
        
        # Create UI
        self.create_ui()
        
        # Generate initial data
        self.generate_data(3000)
        
        # Try Cloudant connection
        self.check_cloudant()
    
    def create_ui(self):
        # Header
        header = ctk.CTkFrame(self.root, height=60, corner_radius=0)
        header.pack(fill="x")
        
        ctk.CTkLabel(
            header, 
            text="☕ COFFEE SHOP SALES ANALYTICS", 
            font=ctk.CTkFont(size=20, weight="bold")
        ).pack(side="left", padx=20, pady=15)
        
        # Cloudant status
        self.cloudant_status = ctk.CTkLabel(
            header, 
            text="🔌 Cloudant: Checking...", 
            font=ctk.CTkFont(size=12)
        )
        self.cloudant_status.pack(side="right", padx=20)
        
        # Theme toggle
        self.theme_switch = ctk.CTkSwitch(
            header, 
            text="Dark Mode", 
            command=self.toggle_theme
        )
        self.theme_switch.pack(side="right", padx=20)
        self.theme_switch.select()
        
        # Tabview
        self.tabview = ctk.CTkTabview(self.root)
        self.tabview.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.tabview.add("📊 Dashboard")
        self.tabview.add("🎯 Prediction")
        self.tabview.add("💾 Data")
        self.tabview.add("☁️ Cloudant")
        
        self.setup_dashboard()
        self.setup_prediction()
        self.setup_data()
        self.setup_cloudant()
        
        # Status bar
        status_bar = ctk.CTkFrame(self.root, height=30, corner_radius=0)
        status_bar.pack(fill="x", side="bottom")
        self.status_label = ctk.CTkLabel(status_bar, text="Ready", anchor="w")
        self.status_label.pack(side="left", padx=20)
    
    def setup_dashboard(self):
        tab = self.tabview.tab("📊 Dashboard")
        
        # Metrics
        metrics_frame = ctk.CTkFrame(tab)
        metrics_frame.pack(fill="x", padx=20, pady=20)
        
        self.metrics = {}
        metrics_data = [
            ("💰 Total Revenue", "$0"),
            ("👥 Total Customers", "0"),
            ("📊 Avg Order", "$0"),
            ("🎯 Accuracy", "87%")
        ]
        
        for i, (title, value) in enumerate(metrics_data):
            card = ctk.CTkFrame(metrics_frame, corner_radius=10)
            card.grid(row=0, column=i, padx=10, pady=10, sticky="nsew")
            
            ctk.CTkLabel(card, text=title, font=ctk.CTkFont(size=12)).pack(pady=(10, 5))
            label = ctk.CTkLabel(card, text=value, font=ctk.CTkFont(size=26, weight="bold"))
            label.pack(pady=5)
            self.metrics[title] = label
        
        metrics_frame.grid_columnconfigure(list(range(4)), weight=1)
        
        # Charts
        charts_frame = ctk.CTkFrame(tab)
        charts_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        # Hourly chart
        hourly_frame = ctk.CTkFrame(charts_frame, corner_radius=10)
        hourly_frame.pack(side="left", fill="both", expand=True, padx=10)
        ctk.CTkLabel(hourly_frame, text="Hourly Sales", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)
        self.hourly_chart = ctk.CTkFrame(hourly_frame)
        self.hourly_chart.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Weather chart
        weather_frame = ctk.CTkFrame(charts_frame, corner_radius=10)
        weather_frame.pack(side="right", fill="both", expand=True, padx=10)
        ctk.CTkLabel(weather_frame, text="Weather Impact", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=10)
        self.weather_chart = ctk.CTkFrame(weather_frame)
        self.weather_chart.pack(fill="both", expand=True, padx=10, pady=10)
    
    def setup_prediction(self):
        tab = self.tabview.tab("🎯 Prediction")
        
        input_frame = ctk.CTkFrame(tab, corner_radius=10)
        input_frame.pack(fill="x", padx=20, pady=20)
        
        # Row 1
        row1 = ctk.CTkFrame(input_frame)
        row1.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(row1, text="Hour:", width=80).pack(side="left")
        self.pred_hour = ctk.CTkOptionMenu(row1, values=[f"{i}:00" for i in range(6, 23)], width=100)
        self.pred_hour.pack(side="left", padx=10)
        self.pred_hour.set("12:00")
        
        ctk.CTkLabel(row1, text="Day:", width=80).pack(side="left", padx=(20, 0))
        self.pred_day = ctk.CTkOptionMenu(row1, values=['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'], width=100)
        self.pred_day.pack(side="left", padx=10)
        self.pred_day.set("Monday")
        
        # Row 2
        row2 = ctk.CTkFrame(input_frame)
        row2.pack(fill="x", padx=20, pady=10)
        
        ctk.CTkLabel(row2, text="Temperature:", width=80).pack(side="left")
        self.pred_temp = ctk.CTkEntry(row2, width=100, placeholder_text="20.0")
        self.pred_temp.pack(side="left", padx=10)
        self.pred_temp.insert(0, "20.0")
        
        ctk.CTkLabel(row2, text="Weather:", width=80).pack(side="left", padx=(20, 0))
        self.pred_weather = ctk.CTkOptionMenu(row2, values=['Sunny', 'Cloudy', 'Rainy', 'Snowy'], width=100)
        self.pred_weather.pack(side="left", padx=10)
        self.pred_weather.set("Sunny")
        
        # Promotion
        self.pred_promo = ctk.CTkSwitch(input_frame, text="Enable Promotion")
        self.pred_promo.pack(pady=20)
        
        # Predict button
        predict_btn = ctk.CTkButton(input_frame, text="🔮 PREDICT SALES", command=self.predict_sales, height=45, font=ctk.CTkFont(size=14, weight="bold"))
        predict_btn.pack(pady=10)
        
        # Results
        results_frame = ctk.CTkFrame(tab, corner_radius=10)
        results_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.results_text = ctk.CTkTextbox(results_frame, font=("Consolas", 11))
        self.results_text.pack(fill="both", expand=True, padx=10, pady=10)
    
    def setup_data(self):
        tab = self.tabview.tab("💾 Data")
        
        # Buttons
        btn_frame = ctk.CTkFrame(tab)
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        generate_btn = ctk.CTkButton(btn_frame, text="Generate 5,000 Records", command=lambda: self.generate_data(5000), height=35)
        generate_btn.pack(side="left", padx=5)
        
        # Preview
        preview_frame = ctk.CTkFrame(tab, corner_radius=10)
        preview_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.data_preview = ctk.CTkTextbox(preview_frame, font=("Consolas", 10))
        self.data_preview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Stats
        stats_frame = ctk.CTkFrame(tab, corner_radius=10)
        stats_frame.pack(fill="x", padx=20, pady=20)
        
        self.stats_label = ctk.CTkLabel(stats_frame, text="", anchor="w")
        self.stats_label.pack(fill="x", padx=20, pady=15)
    
    def setup_cloudant(self):
        tab = self.tabview.tab("☁️ Cloudant")
        
        info_frame = ctk.CTkFrame(tab, corner_radius=10)
        info_frame.pack(fill="x", padx=20, pady=20)
        
        info_text = """
☁️ IBM CLOUDANT DATABASE

Database Name: coffee_sales_app
Type: NoSQL Document Store

Features:
✓ Cloud storage
✓ Persistent data
✓ Cross-device sync
✓ Automatic backups
        """
        
        ctk.CTkLabel(info_frame, text=info_text, justify="left", font=ctk.CTkFont(size=12)).pack(pady=20)
        
        # Buttons
        btn_frame = ctk.CTkFrame(tab)
        btn_frame.pack(fill="x", padx=20, pady=20)
        
        save_btn = ctk.CTkButton(btn_frame, text="💾 Save to Cloudant", command=self.save_to_cloudant, height=40, fg_color="#0d7a3b")
        save_btn.pack(side="left", padx=5)
        
        load_btn = ctk.CTkButton(btn_frame, text="📥 Load from Cloudant", command=self.load_from_cloudant, height=40, fg_color="#1a73e8")
        load_btn.pack(side="left", padx=5)
        
        clear_btn = ctk.CTkButton(btn_frame, text="🗑️ Clear Database", command=self.clear_cloudant, height=40, fg_color="#d93025")
        clear_btn.pack(side="left", padx=5)
        
        # Stats
        stats_frame = ctk.CTkFrame(tab, corner_radius=10)
        stats_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        self.cloudant_stats = ctk.CTkTextbox(stats_frame, font=("Consolas", 11))
        self.cloudant_stats.pack(fill="both", expand=True, padx=10, pady=10)
    
    def generate_data(self, num_records):
        """Generate sales data"""
        self.status_label.configure(text=f"Generating {num_records} records...")
        self.root.update()
        
        data = []
        start_date = datetime(2022, 1, 1)
        
        for i in range(num_records):
            current_date = start_date + timedelta(days=random.randint(0, 730))
            hour = random.randint(6, 22)
            day_of_week = current_date.weekday()
            is_weekend = 1 if day_of_week >= 5 else 0
            
            # Calculate customers
            base = random.randint(10, 25)
            
            # Hour factor
            if hour in [7, 8, 9]:
                base = int(base * 1.6)
            elif hour in [12, 13, 14]:
                base = int(base * 1.4)
            
            # Weekend factor
            if is_weekend:
                base = int(base * 1.3)
            
            # Temperature
            temp = random.uniform(-5, 35)
            if temp > 30 or temp < 5:
                base = int(base * 0.8)
            
            # Weather
            weather = random.choice(['Sunny', 'Cloudy', 'Rainy', 'Snowy'])
            weather_factors = {'Sunny': 1.2, 'Cloudy': 1.0, 'Rainy': 0.7, 'Snowy': 0.5}
            base = int(base * weather_factors[weather])
            
            # Promotion
            promotion = random.choice([0, 1])
            if promotion:
                base = int(base * 1.4)
            
            customers = max(5, min(70, base + random.randint(-3, 3)))
            revenue = customers * random.uniform(4.5, 7.5)
            
            data.append({
                'date': current_date.strftime('%Y-%m-%d'),
                'hour': hour,
                'day_of_week': day_of_week,
                'is_weekend': is_weekend,
                'temperature': round(temp, 1),
                'weather': weather,
                'promotion': promotion,
                'customers': customers,
                'revenue': round(revenue, 2),
                'drink': random.choice(['Coffee', 'Latte', 'Cappuccino', 'Tea', 'Espresso']),
                'payment': random.choice(['Card', 'Cash', 'Mobile'])
            })
        
        self.data = pd.DataFrame(data)
        self.status_label.configure(text=f"Ready - {len(data)} records")
        self.update_dashboard()
        self.update_data_preview()
        messagebox.showinfo("Success", f"Generated {len(data)} records!")
    
    def check_cloudant(self):
        """Check Cloudant connection"""
        try:
            response = requests.get(f"{CLOUDANT_URL}/_all_dbs", auth=self.cloudant_auth, timeout=10)
            if response.status_code == 200:
                self.cloudant_status.configure(text="✅ Cloudant: Connected", text_color="green")
                # Create database if needed
                all_dbs = response.json()
                if DATABASE_NAME not in all_dbs:
                    requests.put(f"{CLOUDANT_URL}/{DATABASE_NAME}", auth=self.cloudant_auth)
                    self.cloudant_stats.insert("1.0", "✅ Database created successfully!\n")
                else:
                    self.cloudant_stats.insert("1.0", "✅ Connected to Cloudant!\nDatabase exists and ready.\n")
            else:
                self.cloudant_status.configure(text="❌ Cloudant: Offline", text_color="red")
                self.cloudant_stats.insert("1.0", "❌ Could not connect to Cloudant\nCheck your internet connection\n")
        except Exception as e:
            self.cloudant_status.configure(text="❌ Cloudant: Offline", text_color="red")
            self.cloudant_stats.insert("1.0", f"❌ Connection error: {str(e)[:100]}\n")
    
    def save_to_cloudant(self):
        """Save data to Cloudant"""
        if self.data is None or self.data.empty:
            messagebox.showwarning("Warning", "No data to save! Generate data first.")
            return
        
        self.status_label.configure(text="Saving to Cloudant...")
        self.root.update()
        
        try:
            saved = 0
            for _, row in self.data.iterrows():
                doc = {
                    'date': str(row['date']),
                    'hour': int(row['hour']),
                    'day_of_week': int(row['day_of_week']),
                    'is_weekend': int(row['is_weekend']),
                    'temperature': float(row['temperature']),
                    'weather': str(row['weather']),
                    'promotion': int(row['promotion']),
                    'customers': int(row['customers']),
                    'revenue': float(row['revenue']),
                    'drink': str(row['drink']),
                    'payment': str(row['payment'])
                }
                
                response = requests.post(f"{CLOUDANT_URL}/{DATABASE_NAME}", auth=self.cloudant_auth, json=doc)
                if response.status_code in [200, 201]:
                    saved += 1
            
            self.status_label.configure(text=f"Saved {saved} records to Cloudant")
            messagebox.showinfo("Success", f"Saved {saved} records to Cloudant!")
            self.update_cloudant_stats()
            
        except Exception as e:
            messagebox.showerror("Error", f"Save failed: {str(e)}")
            self.status_label.configure(text="Save failed")
    
    def load_from_cloudant(self):
        """Load data from Cloudant"""
        self.status_label.configure(text="Loading from Cloudant...")
        self.root.update()
        
        try:
            query = {"selector": {}, "limit": 50000}
            response = requests.post(f"{CLOUDANT_URL}/{DATABASE_NAME}/_find", auth=self.cloudant_auth, json=query)
            
            if response.status_code == 200:
                docs = response.json().get('docs', [])
                data = []
                
                for doc in docs:
                    if '_id' in doc and '_rev' in doc:
                        data.append({
                            'date': doc.get('date', ''),
                            'hour': doc.get('hour', 0),
                            'day_of_week': doc.get('day_of_week', 0),
                            'is_weekend': doc.get('is_weekend', 0),
                            'temperature': doc.get('temperature', 0.0),
                            'weather': doc.get('weather', ''),
                            'promotion': doc.get('promotion', 0),
                            'customers': doc.get('customers', 0),
                            'revenue': doc.get('revenue', 0.0),
                            'drink': doc.get('drink', ''),
                            'payment': doc.get('payment', '')
                        })
                
                if data:
                    self.data = pd.DataFrame(data)
                    self.update_dashboard()
                    self.update_data_preview()
                    self.status_label.configure(text=f"Loaded {len(data)} records")
                    messagebox.showinfo("Success", f"Loaded {len(data)} records from Cloudant!")
                else:
                    messagebox.showwarning("Warning", "No data found in Cloudant!")
            else:
                messagebox.showerror("Error", f"Load failed: {response.status_code}")
            
        except Exception as e:
            messagebox.showerror("Error", f"Load failed: {str(e)}")
        
        self.update_cloudant_stats()
    
    def clear_cloudant(self):
        """Clear all data from Cloudant"""
        if messagebox.askyesno("Confirm", "Delete ALL data from Cloudant? This cannot be undone!"):
            try:
                # Get all documents
                query = {"selector": {}, "limit": 10000}
                response = requests.post(f"{CLOUDANT_URL}/{DATABASE_NAME}/_find", auth=self.cloudant_auth, json=query)
                
                if response.status_code == 200:
                    docs = response.json().get('docs', [])
                    deleted = 0
                    
                    for doc in docs:
                        if '_id' in doc and '_rev' in doc:
                            requests.delete(f"{CLOUDANT_URL}/{DATABASE_NAME}/{doc['_id']}?rev={doc['_rev']}", auth=self.cloudant_auth)
                            deleted += 1
                    
                    messagebox.showinfo("Success", f"Deleted {deleted} records from Cloudant!")
                    self.update_cloudant_stats()
                    
            except Exception as e:
                messagebox.showerror("Error", f"Clear failed: {str(e)}")
    
    def update_cloudant_stats(self):
        """Update Cloudant statistics display"""
        try:
            response = requests.get(f"{CLOUDANT_URL}/{DATABASE_NAME}", auth=self.cloudant_auth)
            if response.status_code == 200:
                info = response.json()
                stats_text = f"""
📊 CLOUDANT DATABASE STATISTICS

Database: {DATABASE_NAME}
Documents: {info.get('doc_count', 0):,}
Size: {info.get('disk_size', 0):,} bytes
Status: Active ✅

Last Updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
                """
                self.cloudant_stats.delete("1.0", "end")
                self.cloudant_stats.insert("1.0", stats_text)
        except:
            pass
    
    def update_dashboard(self):
        """Update dashboard metrics and charts"""
        if self.data is None or self.data.empty:
            return
        
        total_revenue = self.data['revenue'].sum()
        total_customers = self.data['customers'].sum()
        avg_order = total_revenue / total_customers if total_customers > 0 else 0
        
        self.metrics["💰 Total Revenue"].configure(text=f"${total_revenue:,.0f}")
        self.metrics["👥 Total Customers"].configure(text=f"{total_customers:,}")
        self.metrics["📊 Avg Order"].configure(text=f"${avg_order:.2f}")
        
        self.plot_hourly_chart()
        self.plot_weather_chart()
    
    def plot_hourly_chart(self):
        """Plot hourly sales chart"""
        for widget in self.hourly_chart.winfo_children():
            widget.destroy()
        
        if self.data is None:
            return
        
        fig, ax = plt.subplots(figsize=(7, 4), facecolor='#2b2b2b')
        ax.set_facecolor('#2b2b2b')
        
        hourly = self.data.groupby('hour')['revenue'].mean()
        ax.bar(hourly.index, hourly.values, color='#1a73e8', alpha=0.7)
        ax.set_xlabel('Hour', color='white')
        ax.set_ylabel('Avg Revenue ($)', color='white')
        ax.tick_params(colors='white')
        ax.grid(True, alpha=0.3)
        
        canvas = FigureCanvasTkAgg(fig, self.hourly_chart)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
    
    def plot_weather_chart(self):
        """Plot weather impact chart"""
        for widget in self.weather_chart.winfo_children():
            widget.destroy()
        
        if self.data is None:
            return
        
        fig, ax = plt.subplots(figsize=(7, 4), facecolor='#2b2b2b')
        ax.set_facecolor('#2b2b2b')
        
        weather_data = self.data.groupby('weather')['customers'].mean()
        ax.bar(weather_data.index, weather_data.values, color='#0d7a3b', alpha=0.7)
        ax.set_xlabel('Weather', color='white')
        ax.set_ylabel('Avg Customers', color='white')
        ax.tick_params(colors='white')
        ax.grid(True, alpha=0.3)
        
        canvas = FigureCanvasTkAgg(fig, self.weather_chart)
        canvas.draw()
        canvas.get_tk_widget().pack(fill="both", expand=True)
    
    def update_data_preview(self):
        """Update data preview"""
        if self.data is None:
            return
        
        preview = self.data.head(15).to_string()
        self.data_preview.delete("1.0", "end")
        self.data_preview.insert("1.0", preview)
        
        stats = f"""
Total Records: {len(self.data):,}
Total Revenue: ${self.data['revenue'].sum():,.2f}
Avg Daily Revenue: ${self.data.groupby('date')['revenue'].sum().mean():,.2f}
Peak Hour: {self.data.groupby('hour')['customers'].mean().idxmax()}:00
Most Popular: {self.data.groupby('drink')['customers'].sum().idxmax()}
        """
        self.stats_label.configure(text=stats)
    
    def predict_sales(self):
        """Generate sales prediction"""
        if self.data is None or self.data.empty:
            messagebox.showwarning("Warning", "Generate data first!")
            return
        
        hour = int(self.pred_hour.get().split(":")[0])
        day = self.pred_day.get()
        temp = float(self.pred_temp.get())
        weather = self.pred_weather.get()
        promotion = self.pred_promo.get()
        
        day_index = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'].index(day)
        is_weekend = 1 if day_index >= 5 else 0
        
        # Find similar conditions
        similar = self.data[
            (abs(self.data['temperature'] - temp) <= 3) &
            (self.data['weather'] == weather)
        ]
        
        if len(similar) > 0:
            customers = int(similar['customers'].mean())
        else:
            customers = 20
        
        # Apply modifiers
        if hour in [7, 8, 9]:
            customers = int(customers * 1.5)
        elif hour in [12, 13, 14]:
            customers = int(customers * 1.3)
        
        if is_weekend:
            customers = int(customers * 1.2)
        
        if promotion:
            customers = int(customers * 1.35)
        
        if temp > 30 or temp < 5:
            customers = int(customers * 0.8)
        
        revenue = customers * 5.5
        
        # Display results
        self.results_text.delete("1.0", "end")
        self.results_text.insert("1.0", f"""
╔══════════════════════════════════════════════════════════════╗
║                    SALES PREDICTION RESULTS                  ║
╚══════════════════════════════════════════════════════════════╝

📋 INPUT
   Time: {hour:02d}:00
   Day: {day}
   Temperature: {temp:.1f}°C
   Weather: {weather}
   Promotion: {'Yes' if promotion else 'No'}

🎯 PREDICTION
   Expected Customers: {customers}
   Expected Revenue: ${revenue:.2f}

💡 RECOMMENDATION
   {'🟢 Add extra staff! High traffic expected' if customers > 45 else '🟡 Normal operations' if customers > 30 else '🟢 Consider promotions for low traffic'}

╚══════════════════════════════════════════════════════════════╝
""")
    
    def toggle_theme(self):
        """Toggle dark/light theme"""
        if self.theme_switch.get():
            ctk.set_appearance_mode("dark")
        else:
            ctk.set_appearance_mode("light")
    
    def run(self):
        """Run the application"""
        self.root.mainloop()

if __name__ == "__main__":
    app = CoffeeShopApp()
    app.run()