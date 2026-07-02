import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import os

def create_categorical_mappings_visualization():
    """Create visualizations for categorical feature mappings"""
    
    # Define categorical mappings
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
    
    # Create subplots for categorical mappings
    fig, axes = plt.subplots(2, 5, figsize=(20, 10))
    fig.suptitle('Categorical Feature Mappings for Roommate Compatibility', fontsize=16, fontweight='bold')
    
    axes = axes.flatten()
    
    for i, (feature, mapping) in enumerate(categorical_mappings.items()):
        categories = list(mapping.keys())
        values = list(mapping.values())
        
        # Create bar plot
        bars = axes[i].bar(categories, values, color=plt.cm.Set3(i))
        axes[i].set_title(feature.replace('_', ' ').title(), fontweight='bold')
        axes[i].set_ylabel('Encoded Value')
        axes[i].tick_params(axis='x', rotation=45)
        
        # Add value labels on bars
        for bar, value in zip(bars, values):
            axes[i].text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.05,
                        str(value), ha='center', va='bottom', fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('categorical_mappings.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    return 'categorical_mappings.png'

def create_interactive_compatibility_dashboard():
    """Create enhanced interactive compatibility dashboard"""
    
    # Generate sample data
    np.random.seed(42)
    locations = ['Andheri', 'Bandra', 'Powai', 'Chembur', 'Lower Parel', 'Borivali', 'Thane']
    budgets = ['₹10,000–₹15,000', '₹15,000–₹20,000', '₹20,000–₹30,000']
    
    n_samples = 200
    data = {
        'location': np.random.choice(locations, n_samples),
        'budget': np.random.choice(budgets, n_samples),
        'compatibility': np.random.beta(2, 2, n_samples),
        'lifestyle_score': np.random.normal(7, 1.5, n_samples).clip(1, 10),
        'age': np.random.randint(22, 35, n_samples),
        'bedtime_score': np.random.randint(1, 4, n_samples),
        'social_score': np.random.randint(1, 4, n_samples)
    }
    
    df = pd.DataFrame(data)
    
    # Create comprehensive dashboard
    fig = make_subplots(
        rows=3, cols=2,
        subplot_titles=(
            'Compatibility by Location', 
            'Budget vs Compatibility',
            'Age Distribution by Location',
            'Lifestyle Score Distribution', 
            'Bedtime vs Social Preferences',
            'Overall Compatibility Metrics'
        ),
        specs=[
            [{"type": "bar"}, {"type": "scatter"}],
            [{"type": "box"}, {"type": "histogram"}],
            [{"type": "scatter"}, {"type": "indicator"}]
        ]
    )
    
    # 1. Compatibility by Location
    location_avg = df.groupby('location')['compatibility'].mean().sort_values(ascending=False)
    fig.add_trace(
        go.Bar(
            x=location_avg.index,
            y=location_avg.values,
            name='Avg Compatibility',
            marker_color='lightblue',
            text=[f'{val:.1%}' for val in location_avg.values],
            textposition='auto'
        ),
        row=1, col=1
    )
    
    # 2. Budget vs Compatibility Scatter
    budget_colors = {'₹10,000–₹15,000': 'red', '₹15,000–₹20,000': 'blue', '₹20,000–₹30,000': 'green'}
    for budget in budgets:
        budget_data = df[df['budget'] == budget]
        fig.add_trace(
            go.Scatter(
                x=budget_data['lifestyle_score'],
                y=budget_data['compatibility'],
                mode='markers',
                name=budget,
                marker=dict(color=budget_colors[budget], size=8, opacity=0.6)
            ),
            row=1, col=2
        )
    
    # 3. Age Distribution by Location
    fig.add_trace(
        go.Box(
            x=df['location'],
            y=df['age'],
            name='Age Distribution',
            marker_color='lightgreen'
        ),
        row=2, col=1
    )
    
    # 4. Lifestyle Score Histogram
    fig.add_trace(
        go.Histogram(
            x=df['lifestyle_score'],
            name='Lifestyle Scores',
            marker_color='orange',
            nbinsx=15
        ),
        row=2, col=2
    )
    
    # 5. Bedtime vs Social Scatter
    fig.add_trace(
        go.Scatter(
            x=df['bedtime_score'],
            y=df['social_score'],
            mode='markers',
            name='Sleep vs Social',
            marker=dict(
                size=df['compatibility'] * 20,
                color=df['compatibility'],
                colorscale='Viridis',
                showscale=True,
                colorbar=dict(title="Compatibility")
            )
        ),
        row=3, col=1
    )
    
    # 6. Overall Metrics Indicator
    avg_compatibility = df['compatibility'].mean()
    fig.add_trace(
        go.Indicator(
            mode="gauge+number+delta",
            value=avg_compatibility * 100,
            domain={'x': [0, 1], 'y': [0, 1]},
            title={'text': "Overall Compatibility %"},
            delta={'reference': 70},
            gauge={
                'axis': {'range': [None, 100]},
                'bar': {'color': "darkblue"},
                'steps': [
                    {'range': [0, 50], 'color': "lightgray"},
                    {'range': [50, 80], 'color': "gray"}
                ],
                'threshold': {
                    'line': {'color': "red", 'width': 4},
                    'thickness': 0.75,
                    'value': 90
                }
            }
        ),
        row=3, col=2
    )
    
    # Update layout
    fig.update_layout(
        title_text="Mumbai Roommate Compatibility Dashboard",
        title_x=0.5,
        height=1200,
        showlegend=True
    )
    
    # Update axes
    fig.update_xaxes(title_text="Location", row=1, col=1)
    fig.update_yaxes(title_text="Compatibility %", row=1, col=1)
    fig.update_xaxes(title_text="Lifestyle Score", row=1, col=2)
    fig.update_yaxes(title_text="Compatibility", row=1, col=2)
    fig.update_xaxes(title_text="Location", row=2, col=1)
    fig.update_yaxes(title_text="Age", row=2, col=1)
    fig.update_xaxes(title_text="Lifestyle Score", row=2, col=2)
    fig.update_yaxes(title_text="Count", row=2, col=2)
    fig.update_xaxes(title_text="Bedtime Score", row=3, col=1)
    fig.update_yaxes(title_text="Social Score", row=3, col=1)
    
    # Save dashboard
    fig.write_html('static/enhanced_dashboard.html')
    return 'static/enhanced_dashboard.html'

def create_feature_distribution_charts():
    """Create distribution charts for all features"""
    
    # Sample data for features
    np.random.seed(42)
    n_samples = 300
    
    features_data = {
        'bedtime': np.random.choice(['Before 10 PM', '10 PM – 12 AM', 'After 12 AM'], n_samples),
        'sleep_type': np.random.choice(['Early riser', 'Night owl'], n_samples),
        'cleaning_freq': np.random.choice(['Daily', 'Weekly', 'Occasionally'], n_samples),
        'tidiness': np.random.choice(['Very tidy', 'Somewhat tidy', 'Not very tidy'], n_samples),
        'living_env': np.random.choice(['Quiet', 'Lively', 'Depends on mood'], n_samples),
        'guests': np.random.choice(['Rarely/Never', 'Occasionally', 'Frequently'], n_samples),
        'intro_extro': np.random.choice(['Introvert', 'Ambivert', 'Extrovert'], n_samples),
        'social_activity': np.random.choice(['Rarely', 'Few times a week', 'Daily'], n_samples)
    }
    
    df = pd.DataFrame(features_data)
    
    # Create distribution plots
    fig, axes = plt.subplots(2, 4, figsize=(20, 10))
    fig.suptitle('Feature Distribution Analysis', fontsize=16, fontweight='bold')
    
    axes = axes.flatten()
    colors = plt.cm.Set3(np.linspace(0, 1, len(features_data)))
    
    for i, (feature, data) in enumerate(features_data.items()):
        value_counts = pd.Series(data).value_counts()
        
        # Create pie chart
        axes[i].pie(value_counts.values, labels=value_counts.index, autopct='%1.1f%%',
                   colors=[colors[i % len(colors)]] * len(value_counts))
        axes[i].set_title(feature.replace('_', ' ').title(), fontweight='bold')
    
    plt.tight_layout()
    plt.savefig('feature_distributions.png', dpi=300, bbox_inches='tight')
    plt.close()
    
    return 'feature_distributions.png'

if __name__ == "__main__":
    print("Creating categorical mappings visualization...")
    mappings_file = create_categorical_mappings_visualization()
    print(f"Categorical mappings saved: {mappings_file}")
    
    print("Creating enhanced interactive dashboard...")
    dashboard_file = create_interactive_compatibility_dashboard()
    print(f"Enhanced dashboard saved: {dashboard_file}")
    
    print("Creating feature distribution charts...")
    distributions_file = create_feature_distribution_charts()
    print(f"Feature distributions saved: {distributions_file}")
    
    print("All visualizations created successfully!")