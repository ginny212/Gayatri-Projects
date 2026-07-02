import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')  # Use non-GUI backend
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
from folium import plugins
import json
import os

class MumbaiRoommateVisualizations:
    def __init__(self):
        # Mumbai coordinates and area mapping
        self.mumbai_coords = {
            'Andheri': [19.1136, 72.8697],
            'Bandra': [19.0544, 72.8406],
            'Borivali': [19.2307, 72.8567],
            'Chembur': [19.0622, 72.8947],
            'Colaba': [18.9067, 72.8147],
            'Dadar': [19.0178, 72.8478],
            'Ghatkopar': [19.0864, 72.9081],
            'Lower Parel': [19.0135, 72.8302],
            'Powai': [19.1197, 72.9058],
            'Thane': [19.2183, 72.9781],
            'Vikhroli': [19.1075, 72.9197],
            'Wadala': [19.0176, 72.8561]
        }
        
        # Color schemes for different visualizations
        self.color_schemes = {
            'compatibility': ['#ff4444', '#ff8800', '#ffcc00', '#88cc00', '#44cc44'],
            'budget': ['#e8f4f8', '#b8dce8', '#88c4d8', '#58acc8', '#2894b8'],
            'lifestyle': ['#ffeaa7', '#fdcb6e', '#e17055', '#d63031', '#74b9ff']
        }
    
    def create_geospatial_compatibility_map(self, data, output_path='static/compatibility_map.html'):
        """Create an interactive map showing compatibility scores across Mumbai locations"""
        try:
            # Create base map centered on Mumbai
            mumbai_map = folium.Map(
                location=[19.0760, 72.8777],
                zoom_start=11,
                tiles='OpenStreetMap'
            )
            
            # Add custom tile layers
            folium.TileLayer(
                tiles='https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}',
                attr='Esri',
                name='Satellite',
                overlay=False,
                control=True
            ).add_to(mumbai_map)
            
            # Process data for visualization
            location_stats = self._process_location_data(data)
            
            # Add markers for each location
            for location, stats in location_stats.items():
                if location in self.mumbai_coords:
                    lat, lon = self.mumbai_coords[location]
                    
                    # Determine marker color based on average compatibility
                    avg_compatibility = stats['avg_compatibility']
                    color = self._get_compatibility_color(avg_compatibility)
                    
                    # Create popup content
                    popup_content = f"""
                    <div style="width: 200px;">
                        <h4>{location}</h4>
                        <p><b>Avg Compatibility:</b> {avg_compatibility:.1%}</p>
                        <p><b>Total Matches:</b> {stats['total_matches']}</p>
                        <p><b>Avg Rent:</b> ₹{stats['avg_rent']:,.0f}</p>
                        <p><b>Lifestyle Score:</b> {stats['avg_lifestyle']:.1f}/10</p>
                    </div>
                    """
                    
                    # Add circle marker
                    folium.CircleMarker(
                        location=[lat, lon],
                        radius=max(5, min(20, stats['total_matches'])),
                        popup=folium.Popup(popup_content, max_width=250),
                        color='white',
                        weight=2,
                        fillColor=color,
                        fillOpacity=0.7,
                        tooltip=f"{location}: {avg_compatibility:.1%} compatibility"
                    ).add_to(mumbai_map)
            
            # Add heatmap layer
            if len(location_stats) > 0:
                heat_data = []
                for location, stats in location_stats.items():
                    if location in self.mumbai_coords:
                        lat, lon = self.mumbai_coords[location]
                        heat_data.append([lat, lon, stats['avg_compatibility']])
                
                if heat_data:
                    plugins.HeatMap(heat_data, radius=25, blur=15, gradient={
                        0.2: 'blue', 0.4: 'cyan', 0.6: 'lime', 0.8: 'yellow', 1.0: 'red'
                    }).add_to(mumbai_map)
            
            # Add legend
            legend_html = self._create_map_legend()
            mumbai_map.get_root().html.add_child(folium.Element(legend_html))
            
            # Add layer control
            folium.LayerControl().add_to(mumbai_map)
            
            # Save map
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            mumbai_map.save(output_path)
            
            return output_path
            
        except Exception as e:
            print(f"Error creating geospatial map: {str(e)}")
            return None
    
    def create_correlation_heatmap(self, data, output_path='static/correlation_heatmap.png'):
        """Create correlation heatmap for roommate features"""
        try:
            # Prepare numerical data for correlation
            numerical_data = self._prepare_numerical_data(data)
            
            if numerical_data.empty:
                return None
            
            # Calculate correlation matrix
            correlation_matrix = numerical_data.corr()
            
            # Create the heatmap
            plt.figure(figsize=(14, 10))
            
            # Create mask for upper triangle
            mask = np.triu(np.ones_like(correlation_matrix, dtype=bool))
            
            # Generate heatmap
            sns.heatmap(
                correlation_matrix,
                mask=mask,
                annot=True,
                cmap='RdYlBu_r',
                center=0,
                square=True,
                fmt='.2f',
                cbar_kws={"shrink": .8},
                linewidths=0.5
            )
            
            plt.title('Feature Correlation Heatmap\nMumbai Roommate Compatibility Factors', 
                     fontsize=16, fontweight='bold', pad=20)
            plt.xlabel('Features', fontsize=12)
            plt.ylabel('Features', fontsize=12)
            plt.xticks(rotation=45, ha='right')
            plt.yticks(rotation=0)
            plt.tight_layout()
            
            # Save plot
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            plt.savefig(output_path, dpi=300, bbox_inches='tight')
            plt.close()
            
            return output_path
            
        except Exception as e:
            print(f"Error creating correlation heatmap: {str(e)}")
            return None
    
    def create_interactive_compatibility_dashboard(self, data, output_path='static/dashboard.html'):
        """Create comprehensive interactive dashboard"""
        try:
            # Create subplots
            fig = make_subplots(
                rows=2, cols=2,
                subplot_titles=('Compatibility by Location', 'Budget Distribution', 
                               'Lifestyle Scores', 'Feature Importance'),
                specs=[[{"type": "bar"}, {"type": "histogram"}],
                       [{"type": "scatter"}, {"type": "bar"}]]
            )
            
            # Process data
            location_stats = self._process_location_data(data)
            
            # 1. Compatibility by Location
            locations = list(location_stats.keys())
            compatibilities = [stats['avg_compatibility'] for stats in location_stats.values()]
            
            fig.add_trace(
                go.Bar(
                    x=locations,
                    y=compatibilities,
                    name='Avg Compatibility',
                    marker_color='lightblue'
                ),
                row=1, col=1
            )
            
            # 2. Budget Distribution
            if 'rent_budget_numeric' in data.columns:
                fig.add_trace(
                    go.Histogram(
                        x=data['rent_budget_numeric'],
                        name='Budget Distribution',
                        marker_color='lightgreen',
                        nbinsx=20
                    ),
                    row=1, col=2
                )
            
            # 3. Lifestyle Scores Scatter
            if 'lifestyle_score' in data.columns and 'compatibility_score' in data.columns:
                fig.add_trace(
                    go.Scatter(
                        x=data['lifestyle_score'],
                        y=data['compatibility_score'],
                        mode='markers',
                        name='Lifestyle vs Compatibility',
                        marker=dict(
                            size=8,
                            color=data['compatibility_score'],
                            colorscale='Viridis',
                            showscale=True
                        )
                    ),
                    row=2, col=1
                )
            
            # 4. Feature Importance (mock data for demonstration)
            features = ['Location Match', 'Budget Compatibility', 'Lifestyle Alignment', 
                       'Sleep Schedule', 'Social Preferences']
            importance = [0.25, 0.22, 0.20, 0.18, 0.15]
            
            fig.add_trace(
                go.Bar(
                    x=importance,
                    y=features,
                    orientation='h',
                    name='Feature Importance',
                    marker_color='coral'
                ),
                row=2, col=2
            )
            
            # Update layout
            fig.update_layout(
                title_text="Mumbai Roommate Compatibility Dashboard",
                title_x=0.5,
                height=800,
                showlegend=False
            )
            
            # Update axes labels
            fig.update_xaxes(title_text="Location", row=1, col=1)
            fig.update_yaxes(title_text="Compatibility %", row=1, col=1)
            fig.update_xaxes(title_text="Budget (₹)", row=1, col=2)
            fig.update_yaxes(title_text="Count", row=1, col=2)
            fig.update_xaxes(title_text="Lifestyle Score", row=2, col=1)
            fig.update_yaxes(title_text="Compatibility Score", row=2, col=1)
            fig.update_xaxes(title_text="Importance", row=2, col=2)
            
            # Save dashboard
            os.makedirs(os.path.dirname(output_path), exist_ok=True)
            fig.write_html(output_path)
            
            return output_path
            
        except Exception as e:
            print(f"Error creating dashboard: {str(e)}")
            return None
    
    def _process_location_data(self, data):
        """Process data to get location-based statistics"""
        location_stats = {}
        
        if 'preferred_location' not in data.columns:
            return location_stats
        
        for location in data['preferred_location'].unique():
            if pd.isna(location):
                continue
                
            location_data = data[data['preferred_location'] == location]
            
            # Calculate statistics
            stats = {
                'total_matches': len(location_data),
                'avg_compatibility': location_data.get('compatibility_score', pd.Series([0.5])).mean(),
                'avg_rent': self._extract_rent_value(location_data.get('rent_budget', pd.Series(['₹15,000']))).mean(),
                'avg_lifestyle': location_data.get('lifestyle_score', pd.Series([7.0])).mean()
            }
            
            location_stats[location] = stats
        
        return location_stats
    
    def _prepare_numerical_data(self, data):
        """Prepare numerical data for correlation analysis"""
        numerical_cols = []
        processed_data = data.copy()
        
        # Convert categorical to numerical
        categorical_mappings = {
            'bedtime': {'Before 10 PM': 1, '10 PM – 12 AM': 2, 'After 12 AM': 3},
            'sleep_type': {'Early riser': 1, 'Night owl': 2},
            'cleaning_freq': {'Daily': 3, 'Weekly': 2, 'Occasionally': 1},
            'tidiness': {'Very tidy': 3, 'Somewhat tidy': 2, 'Not very tidy': 1},
            'living_env': {'Quiet': 1, 'Lively': 3, 'Depends on mood': 2},
            'guests': {'Rarely/Never': 1, 'Occasionally': 2, 'Frequently': 3},
            'intro_extro': {'Introvert': 1, 'Ambivert': 2, 'Extrovert': 3},
            'social_activity': {'Rarely': 1, 'Few times a week': 2, 'Daily': 3},
            'routine_pref': {'Structured': 1, 'Flexible': 2, 'Spontaneous': 3},
            'working_status': {'No': 0, 'Yes': 1}
        }
        
        for col, mapping in categorical_mappings.items():
            if col in processed_data.columns:
                processed_data[f'{col}_numeric'] = processed_data[col].map(mapping)
                numerical_cols.append(f'{col}_numeric')
        
        # Add rent budget as numerical
        if 'rent_budget' in processed_data.columns:
            processed_data['rent_budget_numeric'] = self._extract_rent_value(processed_data['rent_budget'])
            numerical_cols.append('rent_budget_numeric')
        
        # Add existing numerical columns
        existing_numerical = ['compatibility_score', 'lifestyle_score', 'similarity_score']
        numerical_cols += [col for col in existing_numerical if col in processed_data.columns]
        
        return processed_data[numerical_cols].dropna()
    
    def _extract_rent_value(self, rent_series):
        """Extract numerical values from rent budget strings"""
        def extract_value(rent_str):
            if pd.isna(rent_str):
                return 15000
            
            rent_mapping = {
                '< ₹5,000': 2500,
                '₹5,000–₹10,000': 7500,
                '₹10,000–₹15,000': 12500,
                '₹15,000–₹20,000': 17500,
                '₹20,000–₹30,000': 25000,
                '₹20,000+': 25000,
                '> ₹30,000': 35000
            }
            return rent_mapping.get(rent_str, 15000)
        
        return rent_series.apply(extract_value)
    
    def _get_compatibility_color(self, compatibility):
        """Get color based on compatibility score"""
        if compatibility >= 0.8:
            return '#44cc44'  # Green
        elif compatibility >= 0.6:
            return '#88cc00'  # Light green
        elif compatibility >= 0.4:
            return '#ffcc00'  # Yellow
        elif compatibility >= 0.2:
            return '#ff8800'  # Orange
        else:
            return '#ff4444'  # Red
    
    def _create_map_legend(self):
        """Create HTML legend for the map"""
        return """
        <div style='position: fixed; 
                    bottom: 50px; left: 50px; width: 200px; height: 120px; 
                    background-color: white; border:2px solid grey; z-index:9999; 
                    font-size:14px; padding: 10px'>
        <h4>Compatibility Legend</h4>
        <p><i class="fa fa-circle" style="color:#44cc44"></i> 80-100% (Excellent)</p>
        <p><i class="fa fa-circle" style="color:#88cc00"></i> 60-80% (Good)</p>
        <p><i class="fa fa-circle" style="color:#ffcc00"></i> 40-60% (Average)</p>
        <p><i class="fa fa-circle" style="color:#ff8800"></i> 20-40% (Poor)</p>
        <p><i class="fa fa-circle" style="color:#ff4444"></i> 0-20% (Very Poor)</p>
        </div>
        """

def generate_sample_data():
    """Generate sample data for testing visualizations"""
    np.random.seed(42)
    
    locations = ['Andheri', 'Bandra', 'Borivali', 'Chembur', 'Colaba', 'Dadar', 
                'Ghatkopar', 'Lower Parel', 'Powai', 'Thane', 'Vikhroli', 'Wadala']
    
    rent_budgets = ['< ₹5,000', '₹5,000–₹10,000', '₹10,000–₹15,000', 
                   '₹15,000–₹20,000', '₹20,000–₹30,000', '> ₹30,000']
    
    bedtimes = ['Before 10 PM', '10 PM – 12 AM', 'After 12 AM']
    sleep_types = ['Early riser', 'Night owl']
    
    n_samples = 500
    
    data = {
        'preferred_location': np.random.choice(locations, n_samples),
        'rent_budget': np.random.choice(rent_budgets, n_samples),
        'bedtime': np.random.choice(bedtimes, n_samples),
        'sleep_type': np.random.choice(sleep_types, n_samples),
        'compatibility_score': np.random.beta(2, 2, n_samples),
        'lifestyle_score': np.random.normal(7, 1.5, n_samples).clip(1, 10),
        'similarity_score': np.random.beta(3, 2, n_samples)
    }
    
    return pd.DataFrame(data)

if __name__ == "__main__":
    # Test the visualizations
    viz = MumbaiRoommateVisualizations()
    sample_data = generate_sample_data()
    
    print("Generating visualizations...")
    
    # Create geospatial map
    map_path = viz.create_geospatial_compatibility_map(sample_data)
    if map_path:
        print(f"Geospatial map created: {map_path}")
    
    # Create correlation heatmap
    heatmap_path = viz.create_correlation_heatmap(sample_data)
    if heatmap_path:
        print(f"Correlation heatmap created: {heatmap_path}")
    
    # Create interactive dashboard
    dashboard_path = viz.create_interactive_compatibility_dashboard(sample_data)
    if dashboard_path:
        print(f"Interactive dashboard created: {dashboard_path}")
    
    print("All visualizations generated successfully!")