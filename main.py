#!/usr/bin/env python3
"""
Flight Scheduling Analysis System
Main Application Entry Point

An AI-powered flight scheduling optimization system for busy airports
"""

import uvicorn
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
import dash
from dash import dcc, html, Input, Output, callback, State
import dash_bootstrap_components as dbc
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import json
import os
import logging
from typing import Dict, List, Optional

# Import our custom modules
from backend.data_processor import FlightDataProcessor
from backend.ml_engine import FlightSchedulerML
from backend.nlp_interface import NLPQueryProcessor

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI app
app = FastAPI(
    title="Flight Scheduling Analysis System",
    description="AI-powered flight scheduling optimization for busy airports",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize components
data_processor = FlightDataProcessor()
ml_engine = FlightSchedulerML("models/")
nlp_processor = NLPQueryProcessor()

# Helper function for JSON serialization
def make_json_serializable(obj):
    """Convert objects to JSON serializable format"""
    if isinstance(obj, pd.DataFrame):
        return obj.to_dict('records')
    elif isinstance(obj, pd.Series):
        return obj.to_dict()
    elif isinstance(obj, (datetime, pd.Timestamp)):
        return obj.isoformat()
    elif isinstance(obj, np.integer):
        return int(obj)
    elif isinstance(obj, np.floating):
        return float(obj)
    elif isinstance(obj, np.ndarray):
        return obj.tolist()
    elif isinstance(obj, dict):
        return {k: make_json_serializable(v) for k, v in obj.items()}
    elif isinstance(obj, list):
        return [make_json_serializable(item) for item in obj]
    else:
        return obj

# Load or generate flight data
flight_df = data_processor.load_flight_data()

# Train ML model if data is available
if 'delay_minutes' in flight_df.columns:
    try:
        training_results = ml_engine.train_delay_predictor(flight_df)
        logger.info(f"ML model trained successfully: {training_results['best_model']}")
    except Exception as e:
        logger.warning(f"Could not train ML model: {e}")

# Create Dash app for the dashboard
dash_app = dash.Dash(
    __name__,
    external_stylesheets=[dbc.themes.BOOTSTRAP],
    routes_pathname_prefix='/dashboard/',
    requests_pathname_prefix='/dashboard/'
)

# Enhanced dashboard layout
dash_app.layout = dbc.Container([
    # Header
    dbc.Row([
        dbc.Col([
            html.H1("✈️ Flight Scheduling Analysis Dashboard", 
                    className="text-center text-primary mb-4"),
            html.P("AI-powered insights for optimal flight scheduling at busy airports", 
                   className="text-center text-muted mb-4"),
            html.Hr()
        ])
    ]),
    
    # Key Metrics Cards
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("📊 Flight Overview", className="card-title"),
                    html.P(f"Total Flights: {len(flight_df):,}", className="card-text h5"),
                    html.P(f"Date Range: {flight_df['date'].min()} to {flight_df['date'].max()}", 
                           className="card-text text-muted"),
                    html.P(f"Airports: {', '.join(flight_df['origin'].unique())}", 
                           className="card-text text-muted")
                ])
            ], className="mb-4 h-100")
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("⏰ Delay Analysis", className="card-title"),
                    html.P(f"On-time Rate: {(flight_df['delay_minutes'] == 0).mean()*100:.1f}%", 
                           className="card-text h5 text-success"),
                    html.P(f"Average Delay: {flight_df['delay_minutes'].mean():.1f} min", 
                           className="card-text"),
                    html.P(f"Max Delay: {flight_df['delay_minutes'].max():.0f} min", 
                           className="card-text text-danger")
                ])
            ], className="mb-4 h-100")
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("🛫 Peak Hours", className="card-title"),
                    html.Div(id='peak-hours-summary', className="card-text")
                ])
            ], className="mb-4 h-100")
        ], width=3),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("🎯 ML Model Status", className="card-title"),
                    html.Div(id='ml-status', className="card-text")
                ])
            ], className="mb-4 h-100")
        ], width=3)
    ]),
    
    # Charts Row 1
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("📈 Peak Hours Analysis", className="card-title"),
                    dcc.Graph(id='peak-hours-chart', style={'height': '300px'})
                ])
            ], className="mb-4")
        ], width=6),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("📊 Delay Distribution", className="card-title"),
                    dcc.Graph(id='delay-patterns-chart', style={'height': '300px'})
                ])
            ], className="mb-4")
        ], width=6)
    ]),
    
    # Charts Row 2
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("🛬 Runway Utilization", className="card-title"),
                    dcc.Graph(id='runway-utilization-chart', style={'height': '300px'})
                ])
            ], className="mb-4")
        ], width=6),
        
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("🔄 Cascading Effects", className="card-title"),
                    dcc.Graph(id='cascading-effects-chart', style={'height': '300px'})
                ])
            ], className="mb-4")
        ], width=6)
    ]),
    
    # NLP Query Interface
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("🤖 AI Query Interface", className="card-title"),
                    html.P("Ask questions about your flight data in natural language:", 
                           className="text-muted mb-3"),
                    
                    # Query input
                    dbc.InputGroup([
                        dbc.Input(
                            id='nlp-query', 
                            placeholder="e.g., 'What are the busiest hours?' or 'Which runway performs best?'", 
                            type="text"
                        ),
                        dbc.Button("Ask AI", id='submit-query', color="primary")
                    ], className="mb-3"),
                    
                    # Response area
                    html.Div(id='nlp-response', className="mt-3"),
                    
                    # Example queries
                    html.Div([
                        html.H6("Example Queries:", className="mt-3 mb-2"),
                        html.Ul([
                            html.Li("What are the busiest hours?"),
                            html.Li("How many flights are delayed?"),
                            html.Li("Which runway performs best?"),
                            html.Li("What are the optimal scheduling times?"),
                            html.Li("Are there cascading delays?"),
                            html.Li("Which airline has the best performance?")
                        ], className="text-muted small")
                    ])
                ])
            ])
        ])
    ], className="mt-4"),
    
    # Schedule Optimization
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("🚀 Schedule Optimization", className="card-title"),
                    html.P("Optimize flight schedules to reduce delays:", className="text-muted mb-3"),
                    
                    # Flight input form
                    dbc.Row([
                        dbc.Col([
                            dbc.Label("Flight ID"),
                            dbc.Input(id='opt-flight-id', placeholder="e.g., AI123", type="text")
                        ], width=3),
                        dbc.Col([
                            dbc.Label("Origin"),
                            dbc.Select(
                                id='opt-origin',
                                options=[{'label': code, 'value': code} for code in flight_df['origin'].unique()],
                                value=flight_df['origin'].iloc[0]
                            )
                        ], width=3),
                        dbc.Col([
                            dbc.Label("Destination"),
                            dbc.Select(
                                id='opt-destination',
                                options=[{'label': code, 'value': code} for code in flight_df['destination'].unique()],
                                value=flight_df['destination'].iloc[0]
                            )
                        ], width=3),
                        dbc.Col([
                            dbc.Label("Scheduled Time"),
                            dbc.Input(id='opt-scheduled-time', type="time", value="10:00")
                        ], width=3)
                    ], className="mb-3"),
                    
                    dbc.Button("Optimize Schedule", id='optimize-schedule-btn', 
                              color="success", className="mb-3"),
                    
                    html.Div(id='optimization-result', className="mt-3")
                ])
            ])
        ])
    ], className="mt-4"),
    
    # Data Export
    dbc.Row([
        dbc.Col([
            dbc.Card([
                dbc.CardBody([
                    html.H4("📤 Export Analysis", className="card-title"),
                    html.P("Download comprehensive analysis reports:", className="text-muted mb-3"),
                    dbc.Button("Export Excel Report", id='export-report-btn', 
                              color="info", className="me-2"),
                    dbc.Button("Export JSON Data", id='export-json-btn', 
                              color="secondary")
                ])
            ])
        ])
    ], className="mt-4 mb-4")
    
], fluid=True)

# Callbacks for interactive charts
@dash_app.callback(
    Output('peak-hours-summary', 'children'),
    Input('peak-hours-chart', 'clickData')
)
def update_peak_hours_summary(click_data):
    """Update peak hours summary"""
    peak_hours_data = data_processor.find_peak_hours()
    if peak_hours_data['peak_hours']:
        top_hour = peak_hours_data['peak_hours'][0]
        return [
            html.P(f"Busiest: {top_hour['hour']:02d}:00", className="h6"),
            html.P(f"({top_hour['total_flights']} flights)", className="text-muted")
        ]
    return "No data available"

@dash_app.callback(
    Output('ml-status', 'children'),
    Input('peak-hours-chart', 'clickData')
)
def update_ml_status(click_data):
    """Update ML model status"""
    status = ml_engine.get_model_performance()
    if status['status'] == 'Model trained and ready':
        return [
            html.P("✅ Model Ready", className="h6 text-success"),
            html.P(f"Type: {status['model_type']}", className="text-muted small")
        ]
    else:
        return [
            html.P("❌ Model Not Ready", className="h6 text-danger"),
            html.P("Training required", className="text-muted small")
        ]

@dash_app.callback(
    Output('peak-hours-chart', 'figure'),
    Input('peak-hours-chart', 'clickData')
)
def update_peak_hours_chart(click_data):
    """Update peak hours chart"""
    hourly_flights = flight_df.groupby('hour')['flight_id'].count()
    
    fig = px.bar(
        x=hourly_flights.index,
        y=hourly_flights.values,
        title="Flights per Hour",
        labels={'x': 'Hour of Day', 'y': 'Number of Flights'},
        color=hourly_flights.values,
        color_continuous_scale='viridis'
    )
    
    fig.update_layout(
        showlegend=False,
        xaxis_title="Hour of Day (24-hour format)",
        yaxis_title="Number of Flights",
        title_x=0.5
    )
    
    return fig

@dash_app.callback(
    Output('delay-patterns-chart', 'figure'),
    Input('delay-patterns-chart', 'clickData')
)
def update_delay_patterns_chart(click_data):
    """Update delay patterns chart"""
    # Create delay distribution with categories
    delay_categories = flight_df['delay_category'].value_counts()
    
    fig = px.pie(
        values=delay_categories.values,
        names=delay_categories.index,
        title="Delay Distribution by Category",
        color_discrete_sequence=px.colors.qualitative.Set3
    )
    
    fig.update_layout(title_x=0.5)
    return fig

@dash_app.callback(
    Output('runway-utilization-chart', 'figure'),
    Input('runway-utilization-chart', 'clickData')
)
def update_runway_utilization_chart(click_data):
    """Update runway utilization chart"""
    runway_stats = flight_df.groupby('runway').agg({
        'flight_id': 'count',
        'delay_minutes': 'mean'
    }).reset_index()
    
    fig = px.bar(
        runway_stats,
        x='runway',
        y='flight_id',
        color='delay_minutes',
        title="Runway Utilization and Performance",
        labels={'flight_id': 'Number of Flights', 'delay_minutes': 'Average Delay (min)'},
        color_continuous_scale='RdYlGn_r'
    )
    
    fig.update_layout(title_x=0.5)
    return fig

@dash_app.callback(
    Output('cascading-effects-chart', 'figure'),
    Input('cascading-effects-chart', 'clickData')
)
def update_cascading_effects_chart(click_data):
    """Update cascading effects chart"""
    # Analyze delay clusters by hour
    delay_clusters = flight_df[flight_df['delay_minutes'] > 0].groupby(['date', 'hour']).agg({
        'flight_id': 'count',
        'delay_minutes': 'sum'
    }).reset_index()
    
    if len(delay_clusters) == 0:
        # Create empty chart if no delays
        fig = go.Figure()
        fig.add_annotation(
            text="No delays found in data",
            xref="paper", yref="paper",
            x=0.5, y=0.5, showarrow=False
        )
        fig.update_layout(title="Cascading Effects Analysis")
        return fig
    
    # Find hours with multiple delays
    cascading_hours = delay_clusters[delay_clusters['flight_id'] > 2]
    
    if len(cascading_hours) > 0:
        fig = px.scatter(
            cascading_hours,
            x='hour',
            y='flight_id',
            size='delay_minutes',
            color='delay_minutes',
            title="Delay Clusters by Hour (Size = Total Delay)",
            labels={'flight_id': 'Number of Delayed Flights', 'hour': 'Hour of Day'}
        )
    else:
        fig = px.scatter(
            delay_clusters,
            x='hour',
            y='flight_id',
            title="Delays by Hour",
            labels={'flight_id': 'Number of Delayed Flights', 'hour': 'Hour of Day'}
        )
    
    fig.update_layout(title_x=0.5)
    return fig

@dash_app.callback(
    Output('nlp-response', 'children'),
    Input('submit-query', 'n_clicks'),
    State('nlp-query', 'value')
)
def process_nlp_query(n_clicks, query):
    """Process NLP query"""
    if not query or n_clicks is None:
        return ""
    
    try:
        response = nlp_processor.process_query(query, flight_df)
        return dbc.Alert(response, color="success", className="mt-3")
    except Exception as e:
        return dbc.Alert(f"Error processing query: {str(e)}", color="danger", className="mt-3")

@dash_app.callback(
    Output('optimization-result', 'children'),
    Input('optimize-schedule-btn', 'n_clicks'),
    [State('opt-flight-id', 'value'),
     State('opt-origin', 'value'),
     State('opt-destination', 'value'),
     State('opt-scheduled-time', 'value')]
)
def optimize_schedule(n_clicks, flight_id, origin, destination, scheduled_time):
    """Optimize flight schedule"""
    if not all([flight_id, origin, destination, scheduled_time]) or n_clicks is None:
        return ""
    
    try:
        # Create flight request
        scheduled_datetime = datetime.strptime(scheduled_time, "%H:%M")
        scheduled_datetime = scheduled_datetime.replace(year=datetime.now().year, month=datetime.now().month, day=datetime.now().day)
        
        flight_request = {
            'flight_id': flight_id,
            'origin': origin,
            'destination': destination,
            'scheduled_departure': scheduled_datetime,
            'airline': 'Test Airline',
            'runway': 'R1',
            'gate': 'G1'
        }
        
        # Optimize schedule
        result = ml_engine.optimize_schedule(flight_request)
        
        # Create result display
        return dbc.Card([
            dbc.CardBody([
                html.H5("Optimization Results", className="card-title"),
                html.P(f"Original delay prediction: {result['optimized_schedule']['original_predicted_delay']:.1f} minutes"),
                html.P(f"Optimized delay prediction: {result['optimized_schedule']['predicted_delay']:.1f} minutes"),
                html.P(f"Improvement: {result['optimized_schedule']['improvement_percentage']:.1f}%"),
                html.P(f"Recommended time: {result['optimized_schedule']['scheduled_departure'].strftime('%H:%M')}"),
                html.P(result['recommendation'], className="text-success fw-bold")
            ])
        ], className="mt-3")
        
    except Exception as e:
        return dbc.Alert(f"Error optimizing schedule: {str(e)}", color="danger", className="mt-3")

# FastAPI routes
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "Flight Scheduling Analysis System",
        "version": "1.0.0",
        "endpoints": {
            "dashboard": "/dashboard/",
            "api": "/docs",
            "health": "/health",
            "data": "/api/flights",
            "analysis": "/api/analysis",
            "optimize": "/api/optimize-schedule"
        }
    }

@app.get("/dashboard/", response_class=HTMLResponse)
async def dashboard():
    """Serve the comprehensive dashboard"""
    try:
        with open("dashboard.html", "r", encoding="utf-8") as f:
            html_content = f.read()
        return HTMLResponse(content=html_content, status_code=200)
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Dashboard not found</h1>", status_code=404)

@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy", 
        "timestamp": datetime.now().isoformat(),
        "data_loaded": len(flight_df) if flight_df is not None else 0,
        "ml_model_ready": ml_engine.is_trained
    }

@app.get("/api/flights")
async def get_flights():
    """Get all flight data"""
    if flight_df is None:
        raise HTTPException(status_code=404, detail="No flight data available")
    
    return {
        "total_flights": len(flight_df),
        "flights": flight_df.head(100).to_dict('records'),  # Limit to first 100 for API
        "columns": list(flight_df.columns)
    }

@app.get("/api/analysis")
async def get_analysis():
    """Get comprehensive analysis"""
    if flight_df is None:
        raise HTTPException(status_code=404, detail="No flight data available")
    
    try:
        analysis = data_processor.get_data_summary()
        
        # Ensure all data is JSON serializable
        serializable_analysis = make_json_serializable(analysis)
        return serializable_analysis
        
    except Exception as e:
        logger.error(f"Analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Analysis error: {str(e)}")

@app.get("/api/delays")
async def get_delay_analysis():
    """Get delay analysis"""
    if flight_df is None:
        raise HTTPException(status_code=404, detail="No flight data available")
    
    try:
        delays = data_processor.analyze_delays()
        
        # Ensure JSON serializable
        serializable_delays = make_json_serializable(delays)
        return serializable_delays
        
    except Exception as e:
        logger.error(f"Delay analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Delay analysis error: {str(e)}")

@app.get("/api/peak-hours")
async def get_peak_hours():
    """Get peak hours analysis"""
    if flight_df is None:
        raise HTTPException(status_code=404, detail="No flight data available")
    
    try:
        peak_hours = data_processor.find_peak_hours()
        
        # Ensure JSON serializable
        serializable_peak_hours = make_json_serializable(peak_hours)
        return serializable_peak_hours
        
    except Exception as e:
        logger.error(f"Peak hours analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Peak hours analysis error: {str(e)}")

@app.get("/api/runway-analysis")
async def get_runway_analysis():
    """Get runway utilization analysis"""
    if flight_df is None:
        raise HTTPException(status_code=404, detail="No flight data available")
    
    try:
        runway_analysis = data_processor.analyze_runway_utilization()
        
        # Ensure JSON serializable
        serializable_runway_analysis = make_json_serializable(runway_analysis)
        return serializable_runway_analysis
        
    except Exception as e:
        logger.error(f"Runway analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Runway analysis error: {str(e)}")

@app.get("/api/cascading-effects")
async def get_cascading_effects():
    """Get cascading delay effects analysis"""
    if flight_df is None:
        raise HTTPException(status_code=404, detail="No flight data available")
    
    try:
        cascading_effects = data_processor.analyze_cascading_delays()
        
        # Ensure JSON serializable
        serializable_cascading_effects = make_json_serializable(cascading_effects)
        return serializable_cascading_effects
        
    except Exception as e:
        logger.error(f"Cascading effects analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Cascading effects analysis error: {str(e)}")

@app.get("/api/optimal-scheduling")
async def get_optimal_scheduling():
    """Get optimal scheduling windows"""
    if flight_df is None:
        raise HTTPException(status_code=404, detail="No flight data available")
    
    try:
        optimal_scheduling = data_processor.get_optimal_scheduling_windows()
        
        # Ensure JSON serializable
        serializable_optimal_scheduling = make_json_serializable(optimal_scheduling)
        return serializable_optimal_scheduling
        
    except Exception as e:
        logger.error(f"Optimal scheduling analysis error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Optimal scheduling analysis error: {str(e)}")

@app.get("/api/optimize-schedule")
async def get_optimize_schedule_info():
    """Get information about the schedule optimization endpoint"""
    return {
        "message": "POST to this endpoint to optimize schedule",
        "method": "POST",
        "content_type": "application/json",
        "required_fields": {
            "scheduled_departure": "string - ISO format datetime (e.g., '2024-01-15T14:30:00')"
        },
        "optional_fields": {
            "flight_number": "string",
            "origin": "string", 
            "destination": "string",
            "aircraft_type": "string",
            "airline": "string"
        },
        "example": {
            "scheduled_departure": "2024-01-15T14:30:00",
            "flight_number": "AI101", 
            "origin": "DEL",
            "destination": "BOM"
        }
    }

@app.post("/api/optimize-schedule")
async def optimize_schedule(flight_request: dict):
    """Optimize flight schedule using ML model"""
    try:
        # Validate required fields
        required_fields = ['scheduled_departure']
        for field in required_fields:
            if field not in flight_request:
                raise HTTPException(status_code=400, detail=f"Missing required field: {field}")
        
        # Convert string datetime if needed
        if isinstance(flight_request['scheduled_departure'], str):
            try:
                # Handle different datetime formats
                datetime_str = flight_request['scheduled_departure']
                if 'T' in datetime_str:
                    # ISO format
                    flight_request['scheduled_departure'] = datetime.fromisoformat(
                        datetime_str.replace('Z', '+00:00')
                    )
                else:
                    # Simple time format (HH:MM)
                    hour, minute = map(int, datetime_str.split(':'))
                    flight_request['scheduled_departure'] = datetime.now().replace(
                        hour=hour, minute=minute, second=0, microsecond=0
                    )
            except ValueError as e:
                raise HTTPException(status_code=400, detail=f"Invalid datetime format: {str(e)}")
        
        # Add default values for missing fields
        if 'flight_id' not in flight_request:
            flight_request['flight_id'] = 'TEST001'
        if 'origin' not in flight_request:
            flight_request['origin'] = 'BOM'
        if 'destination' not in flight_request:
            flight_request['destination'] = 'DEL'
        if 'airline' not in flight_request:
            flight_request['airline'] = 'Test Airline'
        if 'runway' not in flight_request:
            flight_request['runway'] = 'R1'
        if 'gate' not in flight_request:
            flight_request['gate'] = 'G1'
        
        # Optimize schedule
        optimized_schedule = ml_engine.optimize_schedule(flight_request)
        
        # Ensure the response is JSON serializable
        serializable_response = make_json_serializable({
            "original_schedule": flight_request,
            "optimized_schedule": optimized_schedule,
            "expected_delay_reduction": f"{optimized_schedule['optimized_schedule']['improvement_percentage']:.1f}%"
        })
        
        return serializable_response
        
    except Exception as e:
        logger.error(f"Schedule optimization error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Schedule optimization error: {str(e)}")

@app.post("/api/upload-data")
async def upload_flight_data(file: UploadFile = File(...)):
    """Upload new flight data file"""
    try:
        # Save uploaded file
        file_path = f"uploads/{file.filename}"
        os.makedirs("uploads", exist_ok=True)
        
        with open(file_path, "wb") as buffer:
            content = await file.read()
            buffer.write(content)
        
        # Process the uploaded data
        global flight_df
        flight_df = data_processor.load_flight_data(file_path)
        
        # Retrain ML model with new data
        if 'delay_minutes' in flight_df.columns:
            training_results = ml_engine.train_delay_predictor(flight_df)
            logger.info(f"ML model retrained with new data: {training_results['best_model']}")
        
        return {
            "message": "Data uploaded and processed successfully",
            "filename": file.filename,
            "total_flights": len(flight_df),
            "ml_model_retrained": ml_engine.is_trained
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Upload error: {str(e)}")

@app.get("/api/export-report")
async def export_analysis_report():
    """Export comprehensive analysis report"""
    try:
        if flight_df is None:
            raise HTTPException(status_code=404, detail="No flight data available")
        
        report_path = data_processor.export_analysis_report()
        
        return {
            "message": "Analysis report exported successfully",
            "file_path": report_path,
            "download_url": f"/download/{os.path.basename(report_path)}"
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Export error: {str(e)}")

if __name__ == "__main__":
    print("🚀 Starting Flight Scheduling Analysis System...")
    print("📊 Dashboard available at: http://localhost:8000/dashboard/")
    print("🔌 API documentation at: http://localhost:8000/docs")
    print("📈 Health check at: http://localhost:8000/health")
    print("🤖 ML Model Status:", "Ready" if ml_engine.is_trained else "Training Required")
    
    # Create models directory if it doesn't exist
    os.makedirs("models", exist_ok=True)
    
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
