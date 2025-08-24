#!/usr/bin/env python3
"""
Sample Flight Data Generator
Creates realistic flight data files for testing and demonstration
"""

import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_sample_flight_data(output_file: str = "sample_flight_data.xlsx"):
    """
    Generate realistic sample flight data and save to Excel file
    
    Args:
        output_file: Output file path
    """
    print("🛫 Generating sample flight data...")
    
    # Set random seed for reproducible results
    np.random.seed(42)
    
    # Generate 7 days of data
    base_date = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
    dates = [base_date + timedelta(days=i) for i in range(7)]
    
    flights = []
    
    # Major Indian airports
    airports = ['BOM', 'DEL', 'BLR', 'HYD', 'MAA', 'CCU', 'COK', 'GOI']
    
    # Major Indian airlines
    airlines = ['Air India', 'IndiGo', 'SpiceJet', 'Vistara', 'GoAir', 'AirAsia India']
    
    # Aircraft types
    aircraft_types = ['A320', 'A321', 'B737', 'B787', 'A350', 'ATR72']
    
    # Realistic flight patterns for Indian airports
    for date in dates:
        print(f"Generating data for {date.strftime('%Y-%m-%d')}...")
        
        # Generate flights for each day (24 hours)
        for hour in range(24):
            # Peak hours: 6-9 AM, 6-9 PM (more flights)
            if hour in [6, 7, 8, 18, 19, 20]:
                num_flights = np.random.poisson(12)  # Peak: ~12 flights/hour
            elif hour in [0, 1, 2, 3, 4, 5]:
                num_flights = np.random.poisson(2)   # Night: ~2 flights/hour
            else:
                num_flights = np.random.poisson(6)   # Normal: ~6 flights/hour
            
            for _ in range(num_flights):
                minute = np.random.randint(0, 60)
                scheduled_time = date + timedelta(hours=hour, minutes=minute)
                
                # Realistic delay patterns
                # 30% chance of delay, with longer delays during peak hours
                if np.random.random() < 0.3:
                    if hour in [6, 7, 8, 18, 19, 20]:  # Peak hours
                        delay = np.random.exponential(25)  # Higher delays during peak
                    else:
                        delay = np.random.exponential(15)
                else:
                    delay = 0
                
                actual_time = scheduled_time + timedelta(minutes=int(delay))
                
                # Origin and destination (avoid same airport)
                origin = np.random.choice(airports)
                destination = np.random.choice([a for a in airports if a != origin])
                
                # Flight duration based on distance (simplified)
                if origin in ['BOM', 'DEL'] and destination in ['BOM', 'DEL']:
                    duration = timedelta(hours=2, minutes=30)  # BOM-DEL route
                else:
                    duration = timedelta(hours=1, minutes=30)  # Domestic routes
                
                # Runway assignment (BOM has 2 runways, DEL has 3)
                if origin == 'BOM':
                    runway = f"R{np.random.randint(1, 3)}"
                elif origin == 'DEL':
                    runway = f"R{np.random.randint(1, 4)}"
                else:
                    runway = f"R{np.random.randint(1, 3)}"
                
                # Gate assignment
                gate = f"G{np.random.randint(1, 25)}"
                
                # Aircraft type
                aircraft = np.random.choice(aircraft_types)
                
                # Passenger capacity (simplified)
                if aircraft in ['A320', 'A321', 'B737']:
                    capacity = np.random.randint(150, 220)
                elif aircraft in ['B787', 'A350']:
                    capacity = np.random.randint(250, 350)
                else:
                    capacity = np.random.randint(70, 100)
                
                # Load factor (percentage of seats filled)
                load_factor = np.random.uniform(0.6, 0.95)
                passengers = int(capacity * load_factor)
                
                flights.append({
                    'flight_id': f"{np.random.choice(['AI', '6E', 'SG', 'UK', 'G8'])}{np.random.randint(100, 999)}",
                    'origin': origin,
                    'destination': destination,
                    'airline': np.random.choice(airlines),
                    'aircraft_type': aircraft,
                    'scheduled_departure': scheduled_time,
                    'actual_departure': actual_time,
                    'scheduled_arrival': scheduled_time + duration,
                    'actual_arrival': actual_time + duration,
                    'delay_minutes': int(delay),
                    'runway': runway,
                    'gate': gate,
                    'date': date.date(),
                    'hour': hour,
                    'is_delayed': delay > 0,
                    'delay_category': categorize_delay(delay),
                    'capacity': capacity,
                    'passengers': passengers,
                    'load_factor': round(load_factor * 100, 1),
                    'day_of_week': date.strftime('%A'),
                    'is_peak_hour': hour in [6, 7, 8, 18, 19, 20],
                    'is_night': hour in [0, 1, 2, 3, 4, 5]
                })
    
    # Create DataFrame
    df = pd.DataFrame(flights)
    
    # Add derived columns
    df['delay_hours'] = df['delay_minutes'] / 60
    df['flight_duration'] = (df['scheduled_arrival'] - df['scheduled_departure']).dt.total_seconds() / 3600
    
    # Save to Excel with multiple sheets
    print(f"💾 Saving data to {output_file}...")
    
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        # Main flight data
        df.to_excel(writer, sheet_name='Flight_Data', index=False)
        
        # Summary statistics
        summary_stats = create_summary_statistics(df)
        summary_stats.to_excel(writer, sheet_name='Summary_Statistics', index=False)
        
        # Delay analysis
        delay_analysis = create_delay_analysis(df)
        delay_analysis.to_excel(writer, sheet_name='Delay_Analysis', index=False)
        
        # Peak hours analysis
        peak_hours = create_peak_hours_analysis(df)
        peak_hours.to_excel(writer, sheet_name='Peak_Hours', index=False)
        
        # Runway analysis
        runway_analysis = create_runway_analysis(df)
        runway_analysis.to_excel(writer, sheet_name='Runway_Analysis', index=False)
    
    print(f"✅ Sample flight data generated successfully!")
    print(f"📊 Total flights: {len(df):,}")
    print(f"📅 Date range: {df['date'].min()} to {df['date'].max()}")
    print(f"🏢 Airports: {', '.join(df['origin'].unique())}")
    print(f"✈️ Airlines: {', '.join(df['airline'].unique())}")
    
    return df

def categorize_delay(delay_minutes: float) -> str:
    """Categorize delays for analysis"""
    if delay_minutes == 0:
        return 'On Time'
    elif delay_minutes <= 15:
        return 'Minor Delay'
    elif delay_minutes <= 60:
        return 'Moderate Delay'
    elif delay_minutes <= 120:
        return 'Major Delay'
    else:
        return 'Severe Delay'

def create_summary_statistics(df: pd.DataFrame) -> pd.DataFrame:
    """Create summary statistics sheet"""
    stats = []
    
    # Overall statistics
    stats.append({
        'Metric': 'Total Flights',
        'Value': len(df),
        'Description': 'Total number of flights in the dataset'
    })
    
    stats.append({
        'Metric': 'Date Range',
        'Value': f"{df['date'].min()} to {df['date'].max()}",
        'Description': 'Coverage period of the data'
    })
    
    stats.append({
        'Metric': 'Airports',
        'Value': len(df['origin'].unique()),
        'Description': 'Number of unique airports'
    })
    
    stats.append({
        'Metric': 'Airlines',
        'Value': len(df['airline'].unique()),
        'Description': 'Number of unique airlines'
    })
    
    # Delay statistics
    if 'delay_minutes' in df.columns:
        delayed_flights = len(df[df['delay_minutes'] > 0])
        on_time_rate = ((len(df) - delayed_flights) / len(df)) * 100
        
        stats.append({
            'Metric': 'On-time Rate',
            'Value': f"{on_time_rate:.1f}%",
            'Description': 'Percentage of flights departing on time'
        })
        
        stats.append({
            'Metric': 'Average Delay',
            'Value': f"{df['delay_minutes'].mean():.1f} minutes",
            'Description': 'Average delay across all flights'
        })
        
        stats.append({
            'Metric': 'Max Delay',
            'Value': f"{df['delay_minutes'].max():.0f} minutes",
            'Description': 'Maximum delay recorded'
        })
    
    return pd.DataFrame(stats)

def create_delay_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Create delay analysis sheet"""
    if 'delay_minutes' not in df.columns:
        return pd.DataFrame({'Error': ['No delay data available']})
    
    # Delay by category
    delay_categories = df['delay_category'].value_counts().reset_index()
    delay_categories.columns = ['Delay Category', 'Number of Flights']
    
    # Delay by airline
    airline_delays = df.groupby('airline').agg({
        'delay_minutes': ['mean', 'max', 'count']
    }).round(2)
    airline_delays.columns = ['Average Delay (min)', 'Max Delay (min)', 'Total Flights']
    airline_delays = airline_delays.reset_index()
    
    # Delay by hour
    hourly_delays = df.groupby('hour').agg({
        'delay_minutes': 'mean',
        'flight_id': 'count'
    }).round(2)
    hourly_delays.columns = ['Average Delay (min)', 'Number of Flights']
    hourly_delays = hourly_delays.reset_index()
    
    # Combine all analyses
    return pd.concat([
        delay_categories,
        pd.DataFrame({'---': [''] * 3}),  # Separator
        airline_delays,
        pd.DataFrame({'---': [''] * 3}),  # Separator
        hourly_delays
    ], ignore_index=True)

def create_peak_hours_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Create peak hours analysis sheet"""
    # Flights per hour
    hourly_flights = df.groupby('hour').agg({
        'flight_id': 'count',
        'delay_minutes': 'mean',
        'is_delayed': 'sum'
    }).round(2)
    
    hourly_flights.columns = ['Total Flights', 'Average Delay (min)', 'Delayed Flights']
    hourly_flights = hourly_flights.reset_index()
    
    # Identify peak hours
    peak_hours = hourly_flights.nlargest(5, 'Total Flights')
    peak_hours['Peak Rank'] = range(1, len(peak_hours) + 1)
    
    # Identify best hours (lowest delay)
    best_hours = hourly_flights.nsmallest(5, 'Average Delay (min)')
    best_hours['Best Rank'] = range(1, len(best_hours) + 1)
    
    return pd.concat([
        peak_hours,
        pd.DataFrame({'---': [''] * 3}),  # Separator
        best_hours
    ], ignore_index=True)

def create_runway_analysis(df: pd.DataFrame) -> pd.DataFrame:
    """Create runway analysis sheet"""
    if 'runway' not in df.columns:
        return pd.DataFrame({'Error': ['No runway data available']})
    
    # Runway statistics
    runway_stats = df.groupby('runway').agg({
        'flight_id': 'count',
        'delay_minutes': 'mean',
        'is_delayed': 'sum'
    }).round(2)
    
    runway_stats.columns = ['Total Flights', 'Average Delay (min)', 'Delayed Flights']
    runway_stats = runway_stats.reset_index()
    
    # Calculate efficiency score
    runway_stats['Efficiency Score'] = (100 - runway_stats['Average Delay (min)']).clip(0, 100)
    runway_stats = runway_stats.sort_values('Efficiency Score', ascending=False)
    
    return runway_stats

if __name__ == "__main__":
    # Generate sample data
    df = generate_sample_flight_data()
    
    print("\n📋 Data Overview:")
    print(f"   - Columns: {list(df.columns)}")
    print(f"   - Memory usage: {df.memory_usage(deep=True).sum() / 1024 / 1024:.2f} MB")
    
    print("\n🎯 Next Steps:")
    print("   1. Run 'python main.py' to start the application")
    print("   2. Access dashboard at: http://localhost:8000/dashboard/")
    print("   3. Use the sample data for testing and demonstration")
