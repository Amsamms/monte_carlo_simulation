import streamlit as st
import numpy as np
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from plotly.subplots import make_subplots
import scipy.stats as stats
from scipy.optimize import minimize
import io
import base64

# Page configuration
st.set_page_config(
    page_title="Universal Monte Carlo Simulator",
    page_icon="🎲",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        color: #1f77b4;
        text-align: center;
        margin-bottom: 2rem;
    }
    .section-header {
        font-size: 1.5rem;
        color: #2e8b57;
        margin-top: 2rem;
        margin-bottom: 1rem;
    }
    .explanation-box {
        background-color: #f0f8ff;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #1f77b4;
        margin: 1rem 0;
    }
    .warning-box {
        background-color: #fff3cd;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #ffc107;
        margin: 1rem 0;
    }
    .success-box {
        background-color: #d4edda;
        padding: 1rem;
        border-radius: 10px;
        border-left: 5px solid #28a745;
        margin: 1rem 0;
    }
</style>
""", unsafe_allow_html=True)

def show_explanation(title, content):
    """Display an educational explanation box"""
    with st.expander(f"📚 {title}", expanded=False):
        st.markdown(f'<div class="explanation-box">{content}</div>', unsafe_allow_html=True)

def monte_carlo_simulation(func, params, num_simulations=10000):
    """
    Universal Monte Carlo simulation engine
    
    Args:
        func: Function to simulate
        params: Dictionary of parameter distributions
        num_simulations: Number of Monte Carlo iterations
    
    Returns:
        Dictionary containing simulation results
    """
    results = []
    param_samples = {}
    
    # Generate random samples for each parameter
    for param_name, param_config in params.items():
        if param_config['type'] == 'normal':
            samples = np.random.normal(
                param_config['mean'], 
                param_config['std'], 
                num_simulations
            )
        elif param_config['type'] == 'uniform':
            samples = np.random.uniform(
                param_config['min'], 
                param_config['max'], 
                num_simulations
            )
        elif param_config['type'] == 'triangular':
            samples = np.random.triangular(
                param_config['left'], 
                param_config['mode'], 
                param_config['right'], 
                num_simulations
            )
        elif param_config['type'] == 'lognormal':
            samples = np.random.lognormal(
                param_config['mean_log'], 
                param_config['std_log'], 
                num_simulations
            )
        else:
            samples = np.full(num_simulations, param_config['value'])
        
        param_samples[param_name] = samples
    
    # Run simulation
    for i in range(num_simulations):
        # Extract parameter values for this iteration
        iteration_params = {name: samples[i] for name, samples in param_samples.items()}
        
        # Calculate result using the provided function
        try:
            result = func(**iteration_params)
            results.append(result)
        except:
            results.append(np.nan)
    
    results = np.array(results)
    results = results[~np.isnan(results)]  # Remove NaN values
    
    return {
        'results': results,
        'param_samples': param_samples,
        'statistics': {
            'mean': np.mean(results),
            'std': np.std(results),
            'min': np.min(results),
            'max': np.max(results),
            'percentile_5': np.percentile(results, 5),
            'percentile_25': np.percentile(results, 25),
            'percentile_50': np.percentile(results, 50),
            'percentile_75': np.percentile(results, 75),
            'percentile_95': np.percentile(results, 95),
            'confidence_interval_95': (
                np.percentile(results, 2.5),
                np.percentile(results, 97.5)
            )
        }
    }

def create_distribution_plot(data, title, x_label):
    """Create a comprehensive distribution plot"""
    fig = make_subplots(
        rows=2, cols=2,
        subplot_titles=['Histogram', 'Box Plot', 'Cumulative Distribution', 'Q-Q Plot'],
        specs=[[{"secondary_y": False}, {"secondary_y": False}],
               [{"secondary_y": False}, {"secondary_y": False}]]
    )
    
    # Histogram
    fig.add_trace(
        go.Histogram(x=data, nbinsx=50, name='Distribution', opacity=0.7),
        row=1, col=1
    )
    
    # Box plot
    fig.add_trace(
        go.Box(y=data, name='Box Plot', boxpoints='outliers'),
        row=1, col=2
    )
    
    # Cumulative distribution
    sorted_data = np.sort(data)
    cumulative = np.arange(1, len(sorted_data) + 1) / len(sorted_data)
    fig.add_trace(
        go.Scatter(x=sorted_data, y=cumulative, mode='lines', name='Cumulative'),
        row=2, col=1
    )
    
    # Q-Q plot against normal distribution
    theoretical_quantiles = stats.norm.ppf(np.linspace(0.01, 0.99, len(data)))
    sample_quantiles = np.sort(data)
    fig.add_trace(
        go.Scatter(x=theoretical_quantiles, y=sample_quantiles, 
                  mode='markers', name='Q-Q Plot'),
        row=2, col=2
    )
    
    fig.update_layout(height=600, title_text=title, showlegend=False)
    fig.update_xaxes(title_text=x_label, row=1, col=1)
    fig.update_xaxes(title_text="Value", row=1, col=2)
    fig.update_xaxes(title_text=x_label, row=2, col=1)
    fig.update_xaxes(title_text="Theoretical Quantiles", row=2, col=2)
    fig.update_yaxes(title_text="Frequency", row=1, col=1)
    fig.update_yaxes(title_text="Value", row=1, col=2)
    fig.update_yaxes(title_text="Cumulative Probability", row=2, col=1)
    fig.update_yaxes(title_text="Sample Quantiles", row=2, col=2)
    
    return fig

# Main application
def main():
    st.markdown('<h1 class="main-header">🎲 Universal Monte Carlo Simulator</h1>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="explanation-box">
    <h3>Welcome to the Universal Monte Carlo Simulator!</h3>
    This tool helps you understand uncertainty in your data and calculations through Monte Carlo simulation - 
    a powerful statistical method that uses random sampling to solve problems that might be difficult to solve analytically.
    
    <strong>What you can do:</strong>
    <ul>
    <li>🔢 Analyze uncertainty in mathematical formulas</li>
    <li>📊 Understand risk in financial models</li>
    <li>🔬 Study error propagation in scientific calculations</li>
    <li>📈 Perform sensitivity analysis on your models</li>
    </ul>
    
    <strong>No statistics knowledge required!</strong> We'll guide you through every step.
    </div>
    """, unsafe_allow_html=True)
    
    # Sidebar navigation
    st.sidebar.title("🧭 Navigation")
    app_mode = st.sidebar.selectbox(
        "Choose your simulation type:",
        ["📚 Learn About Monte Carlo", "🧮 Custom Formula Simulation", "📊 Data Analysis", "💰 Financial Risk Analysis", "🔬 Scientific Uncertainty"]
    )
    
    if app_mode == "📚 Learn About Monte Carlo":
        show_monte_carlo_education()
    elif app_mode == "🧮 Custom Formula Simulation":
        custom_formula_simulation()
    elif app_mode == "📊 Data Analysis":
        data_analysis_simulation()
    elif app_mode == "💰 Financial Risk Analysis":
        financial_risk_simulation()
    elif app_mode == "🔬 Scientific Uncertainty":
        scientific_uncertainty_simulation()

def show_monte_carlo_education():
    """Educational section about Monte Carlo methods"""
    st.markdown('<h2 class="section-header">📚 Understanding Monte Carlo Simulation</h2>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="explanation-box">
    <h3>What is Monte Carlo Simulation?</h3>
    
    Imagine you're trying to estimate the area of an irregular shape. Instead of using complex mathematics, 
    you could throw thousands of tiny darts randomly at it and count how many land inside vs outside. 
    The more darts you throw, the more accurate your estimate becomes. That's the essence of Monte Carlo simulation!
    
    <h4>🎯 Key Concepts:</h4>
    <ul>
    <li><strong>Random Sampling:</strong> We use randomness to explore all possible outcomes</li>
    <li><strong>Large Numbers:</strong> More simulations = more accurate results</li>
    <li><strong>Uncertainty Quantification:</strong> We don't just get an answer, we get a range of possibilities</li>
    <li><strong>Risk Assessment:</strong> Understand what could go wrong and how likely it is</li>
    </ul>
    </div>
    """, unsafe_allow_html=True)
    
    # Interactive demonstration
    st.markdown('<h3 class="section-header">🎯 Interactive Demonstration</h3>', unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Let's estimate π using Monte Carlo!**")
        n_points = st.slider("Number of random points:", 100, 10000, 1000)
        
        if st.button("Run π Estimation"):
            # Generate random points
            x = np.random.uniform(-1, 1, n_points)
            y = np.random.uniform(-1, 1, n_points)
            
            # Check if points are inside unit circle
            inside_circle = (x**2 + y**2) <= 1
            pi_estimate = 4 * np.sum(inside_circle) / n_points
            
            st.success(f"Estimated π = {pi_estimate:.4f} (True π = {np.pi:.4f})")
            st.info(f"Error: {abs(pi_estimate - np.pi):.4f}")
    
    with col2:
        st.markdown("**Visualization of π estimation:**")
        fig = go.Figure()
        
        # Create sample data for visualization
        x_sample = np.random.uniform(-1, 1, 1000)
        y_sample = np.random.uniform(-1, 1, 1000)
        inside = (x_sample**2 + y_sample**2) <= 1
        
        fig.add_trace(go.Scatter(
            x=x_sample[inside], y=y_sample[inside],
            mode='markers', name='Inside Circle',
            marker=dict(color='red', size=3)
        ))
        fig.add_trace(go.Scatter(
            x=x_sample[~inside], y=y_sample[~inside],
            mode='markers', name='Outside Circle',
            marker=dict(color='blue', size=3)
        ))
        
        # Add circle
        theta = np.linspace(0, 2*np.pi, 100)
        fig.add_trace(go.Scatter(
            x=np.cos(theta), y=np.sin(theta),
            mode='lines', name='Unit Circle',
            line=dict(color='black', width=2)
        ))
        
        fig.update_layout(
            title="Monte Carlo π Estimation",
            xaxis_title="X", yaxis_title="Y",
            height=400, width=400,
            showlegend=True
        )
        st.plotly_chart(fig, use_container_width=True)
    
    show_explanation(
        "Why Does This Work?",
        """
        <strong>The Math Behind π Estimation:</strong><br>
        • The area of a unit circle is π<br>
        • The area of the square containing it is 4<br>
        • The ratio of points inside the circle to total points ≈ π/4<br>
        • Therefore: π ≈ 4 × (points inside / total points)<br><br>
        
        <strong>Key Learning:</strong> Monte Carlo uses randomness to solve deterministic problems!
        """
    )

def custom_formula_simulation():
    """Custom formula simulation interface"""
    st.markdown('<h2 class="section-header">🧮 Custom Formula Simulation</h2>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="explanation-box">
    <h3>Create Your Own Simulation</h3>
    Define a mathematical formula and specify the uncertainty in each variable. 
    We'll run thousands of calculations with random values to show you the full range of possible outcomes!
    </div>
    """, unsafe_allow_html=True)
    
    # Step 1: Define formula
    st.markdown("### Step 1: Define Your Formula")
    formula_examples = {
        "Simple Addition": "a + b",
        "Area of Circle": "3.14159 * r**2",
        "Volume of Sphere": "(4/3) * 3.14159 * r**3",
        "Compound Interest": "principal * (1 + rate)**years",
        "Quadratic Formula": "(-b + (b**2 - 4*a*c)**0.5) / (2*a)",
        "Custom": "Write your own"
    }
    
    selected_example = st.selectbox("Choose an example or create custom:", list(formula_examples.keys()))
    
    if selected_example == "Custom":
        formula = st.text_input("Enter your formula (use Python syntax):", 
                               placeholder="e.g., x * y + z**2")
    else:
        formula = formula_examples[selected_example]
        st.code(f"Formula: {formula}")
    
    show_explanation(
        "How to Write Formulas",
        """
        <strong>Supported Operations:</strong><br>
        • Basic math: +, -, *, /<br>
        • Powers: x**2 (x squared), x**0.5 (square root)<br>
        • Functions: sin(x), cos(x), log(x), exp(x)<br>
        • Constants: Use numbers directly (3.14159 for π)<br><br>
        
        <strong>Variable Names:</strong><br>
        Use any letters like a, b, x, y, radius, price, etc.
        """
    )
    
    if formula:
        # Step 2: Define variables and their distributions
        st.markdown("### Step 2: Define Your Variables")
        
        # Extract variables from formula
        import re
        variables = re.findall(r'[a-zA-Z_][a-zA-Z0-9_]*', formula)
        variables = list(set(variables))  # Remove duplicates
        
        # Remove Python functions and constants
        python_functions = ['sin', 'cos', 'tan', 'log', 'exp', 'sqrt', 'abs']
        variables = [var for var in variables if var not in python_functions]
        
        if not variables:
            st.warning("No variables found in your formula. Please check your formula.")
            return
        
        st.info(f"Variables found: {', '.join(variables)}")
        
        params = {}
        
        for var in variables:
            st.markdown(f"#### Variable: {var}")
            col1, col2 = st.columns(2)
            
            with col1:
                dist_type = st.selectbox(
                    f"Distribution type for {var}:",
                    ["normal", "uniform", "triangular", "constant"],
                    key=f"dist_{var}"
                )
            
            with col2:
                if dist_type == "normal":
                    mean = st.number_input(f"Mean of {var}:", value=0.0, key=f"mean_{var}")
                    std = st.number_input(f"Standard deviation of {var}:", value=1.0, min_value=0.001, key=f"std_{var}")
                    params[var] = {"type": "normal", "mean": mean, "std": std}
                
                elif dist_type == "uniform":
                    min_val = st.number_input(f"Minimum value of {var}:", value=0.0, key=f"min_{var}")
                    max_val = st.number_input(f"Maximum value of {var}:", value=1.0, key=f"max_{var}")
                    params[var] = {"type": "uniform", "min": min_val, "max": max_val}
                
                elif dist_type == "triangular":
                    left = st.number_input(f"Minimum value of {var}:", value=0.0, key=f"left_{var}")
                    mode = st.number_input(f"Most likely value of {var}:", value=0.5, key=f"mode_{var}")
                    right = st.number_input(f"Maximum value of {var}:", value=1.0, key=f"right_{var}")
                    params[var] = {"type": "triangular", "left": left, "mode": mode, "right": right}
                
                elif dist_type == "constant":
                    value = st.number_input(f"Constant value of {var}:", value=1.0, key=f"const_{var}")
                    params[var] = {"type": "constant", "value": value}
        
        show_explanation(
            "Distribution Types Explained",
            """
            <strong>Normal Distribution:</strong> Bell curve - most values near the mean<br>
            <strong>Uniform Distribution:</strong> All values equally likely between min and max<br>
            <strong>Triangular Distribution:</strong> Most likely value in the middle, linearly decreasing probability toward edges<br>
            <strong>Constant:</strong> Always the same value (no uncertainty)
            """
        )
        
        # Step 3: Run simulation
        st.markdown("### Step 3: Run Simulation")
        
        col1, col2 = st.columns(2)
        with col1:
            num_simulations = st.slider("Number of simulations:", 1000, 100000, 10000)
        with col2:
            confidence_level = st.selectbox("Confidence level:", [90, 95, 99], index=1)
        
        if st.button("🎲 Run Monte Carlo Simulation", type="primary"):
            try:
                # Create function from formula
                def user_function(**kwargs):
                    # Add math functions to the namespace
                    import math
                    namespace = kwargs.copy()
                    namespace.update({
                        'sin': math.sin, 'cos': math.cos, 'tan': math.tan,
                        'log': math.log, 'exp': math.exp, 'sqrt': math.sqrt,
                        'abs': abs, 'pi': math.pi, 'e': math.e
                    })
                    return eval(formula, {"__builtins__": {}}, namespace)
                
                # Run simulation
                with st.spinner("Running simulation..."):
                    results = monte_carlo_simulation(user_function, params, num_simulations)
                
                # Display results
                st.markdown("### 📊 Simulation Results")
                
                # Summary statistics
                stats_data = results['statistics']
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Mean", f"{stats_data['mean']:.4f}")
                    st.metric("Std Dev", f"{stats_data['std']:.4f}")
                with col2:
                    st.metric("Minimum", f"{stats_data['min']:.4f}")
                    st.metric("Maximum", f"{stats_data['max']:.4f}")
                with col3:
                    st.metric("Median", f"{stats_data['percentile_50']:.4f}")
                    st.metric(f"{confidence_level}% Confidence", 
                             f"[{stats_data['confidence_interval_95'][0]:.4f}, {stats_data['confidence_interval_95'][1]:.4f}]")
                with col4:
                    st.metric("5th Percentile", f"{stats_data['percentile_5']:.4f}")
                    st.metric("95th Percentile", f"{stats_data['percentile_95']:.4f}")
                
                # Visualization
                fig = create_distribution_plot(results['results'], 
                                             f"Monte Carlo Results for: {formula}", 
                                             "Result Value")
                st.plotly_chart(fig, use_container_width=True)
                
                # Interpretation
                st.markdown("""
                <div class="success-box">
                <h4>🎯 What Do These Results Mean?</h4>
                <ul>
                <li><strong>Mean:</strong> The average outcome across all simulations</li>
                <li><strong>Standard Deviation:</strong> How spread out the results are (higher = more uncertainty)</li>
                <li><strong>Confidence Interval:</strong> We can be 95% confident the true value falls in this range</li>
                <li><strong>Percentiles:</strong> Help understand the distribution of outcomes</li>
                </ul>
                </div>
                """, unsafe_allow_html=True)
                
                # Sensitivity analysis
                if len(variables) > 1:
                    st.markdown("### 🔍 Sensitivity Analysis")
                    st.info("This shows how much each variable affects the final result.")
                    
                    correlations = {}
                    for var in variables:
                        if var in results['param_samples']:
                            corr = np.corrcoef(results['param_samples'][var], results['results'])[0, 1]
                            correlations[var] = abs(corr)
                    
                    # Sort by correlation
                    sorted_corr = sorted(correlations.items(), key=lambda x: x[1], reverse=True)
                    
                    for var, corr in sorted_corr:
                        st.write(f"**{var}:** {corr:.3f} correlation")
                        st.progress(corr)
                    
                    show_explanation(
                        "Understanding Sensitivity",
                        """
                        <strong>Correlation values near 1.0:</strong> This variable strongly affects the result<br>
                        <strong>Correlation values near 0.0:</strong> This variable has little effect on the result<br><br>
                        
                        <strong>Why is this useful?</strong><br>
                        Focus your efforts on measuring/controlling the most influential variables!
                        """
                    )
                
            except Exception as e:
                st.error(f"Error in simulation: {str(e)}")
                st.info("Check your formula syntax and variable definitions.")

def data_analysis_simulation():
    """Data analysis with Monte Carlo simulation"""
    st.markdown('<h2 class="section-header">📊 Data Analysis with Monte Carlo</h2>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="explanation-box">
    <h3>Analyze Your Data with Uncertainty</h3>
    Upload your data or use sample datasets to perform Monte Carlo analysis. 
    Perfect for understanding measurement errors, sampling uncertainty, and confidence intervals.
    </div>
    """, unsafe_allow_html=True)
    
    # Data input options
    data_source = st.radio(
        "Choose your data source:",
        ["📁 Upload CSV/Excel file", "📝 Enter data manually", "🎯 Use sample dataset"]
    )
    
    df = None
    
    if data_source == "📁 Upload CSV/Excel file":
        uploaded_file = st.file_uploader("Choose a file", type=['csv', 'xlsx', 'xls'])
        if uploaded_file is not None:
            try:
                if uploaded_file.name.endswith('.csv'):
                    df = pd.read_csv(uploaded_file)
                else:
                    df = pd.read_excel(uploaded_file)
                st.success(f"Loaded {len(df)} rows and {len(df.columns)} columns")
            except Exception as e:
                st.error(f"Error loading file: {str(e)}")
    
    elif data_source == "📝 Enter data manually":
        st.info("Enter your data in CSV format (comma-separated values)")
        data_text = st.text_area(
            "Paste your data here:",
            placeholder="x,y\n1,2\n3,4\n5,6",
            height=200
        )
        if data_text:
            try:
                df = pd.read_csv(io.StringIO(data_text))
                st.success(f"Loaded {len(df)} rows and {len(df.columns)} columns")
            except Exception as e:
                st.error(f"Error parsing data: {str(e)}")
    
    elif data_source == "🎯 Use sample dataset":
        sample_datasets = {
            "Linear Relationship": pd.DataFrame({
                'x': np.random.normal(10, 2, 100),
                'y': lambda df: 2 * df['x'] + np.random.normal(0, 1, 100)
            }),
            "Exponential Growth": pd.DataFrame({
                'time': np.arange(0, 10, 0.1),
                'value': lambda df: np.exp(0.5 * df['time']) + np.random.normal(0, 0.5, len(df))
            }),
            "Measurement Data": pd.DataFrame({
                'measurement': np.random.normal(100, 5, 50),
                'error': np.random.uniform(0.1, 2.0, 50)
            })
        }
        
        # Fix lambda issue in sample datasets
        sample_datasets = {
            "Linear Relationship": pd.DataFrame({
                'x': np.random.normal(10, 2, 100)
            }),
            "Exponential Growth": pd.DataFrame({
                'time': np.arange(0, 10, 0.1)
            }),
            "Measurement Data": pd.DataFrame({
                'measurement': np.random.normal(100, 5, 50),
                'error': np.random.uniform(0.1, 2.0, 50)
            })
        }
        
        # Add computed columns
        sample_datasets["Linear Relationship"]['y'] = 2 * sample_datasets["Linear Relationship"]['x'] + np.random.normal(0, 1, 100)
        sample_datasets["Exponential Growth"]['value'] = np.exp(0.5 * sample_datasets["Exponential Growth"]['time']) + np.random.normal(0, 0.5, len(sample_datasets["Exponential Growth"]))
        
        dataset_choice = st.selectbox("Choose a sample dataset:", list(sample_datasets.keys()))
        df = sample_datasets[dataset_choice]
        st.success(f"Loaded sample dataset: {dataset_choice}")
    
    if df is not None:
        # Display data preview
        st.markdown("### Data Preview")
        st.dataframe(df.head())
        
        # Basic statistics
        st.markdown("### Basic Statistics")
        st.dataframe(df.describe())
        
        # Choose analysis type
        st.markdown("### Choose Analysis Type")
        analysis_types = [
            "📈 Bootstrap Confidence Intervals",
            "🔍 Correlation Analysis with Uncertainty", 
            "📊 Mean and Variance Estimation",
            "🎯 Regression with Uncertainty"
        ]
        
        analysis_choice = st.selectbox("Select analysis:", analysis_types)
        
        if analysis_choice == "📈 Bootstrap Confidence Intervals":
            bootstrap_analysis(df)
        elif analysis_choice == "🔍 Correlation Analysis with Uncertainty":
            correlation_analysis(df)
        elif analysis_choice == "📊 Mean and Variance Estimation":
            mean_variance_analysis(df)
        elif analysis_choice == "🎯 Regression with Uncertainty":
            regression_analysis(df)

def bootstrap_analysis(df):
    """Bootstrap confidence interval analysis"""
    st.markdown("#### Bootstrap Confidence Intervals")
    
    show_explanation(
        "What is Bootstrap?",
        """
        Bootstrap is a Monte Carlo method that estimates uncertainty by repeatedly sampling from your data.
        It's like asking: "If I collected this data many times, what range of results would I get?"
        """
    )
    
    # Choose column for analysis
    numeric_cols = df.select_dtypes(include=[np.number]).columns.tolist()
    if not numeric_cols:
        st.error("No numeric columns found in your data.")
        return
    
    column = st.selectbox("Choose column to analyze:", numeric_cols)
    statistic = st.selectbox("Choose statistic:", ["Mean", "Median", "Standard Deviation", "90th Percentile"])
    
    n_bootstrap = st.slider("Number of bootstrap samples:", 1000, 10000, 5000)
    confidence_level = st.selectbox("Confidence level:", [90, 95, 99], index=1)
    
    if st.button("Run Bootstrap Analysis"):
        data = df[column].dropna()
        
        # Bootstrap sampling
        bootstrap_results = []
        for _ in range(n_bootstrap):
            sample = np.random.choice(data, size=len(data), replace=True)
            
            if statistic == "Mean":
                stat_value = np.mean(sample)
            elif statistic == "Median":
                stat_value = np.median(sample)
            elif statistic == "Standard Deviation":
                stat_value = np.std(sample)
            elif statistic == "90th Percentile":
                stat_value = np.percentile(sample, 90)
            
            bootstrap_results.append(stat_value)
        
        bootstrap_results = np.array(bootstrap_results)
        
        # Calculate confidence interval
        alpha = (100 - confidence_level) / 2
        ci_lower = np.percentile(bootstrap_results, alpha)
        ci_upper = np.percentile(bootstrap_results, 100 - alpha)
        
        # Original statistic
        if statistic == "Mean":
            original_stat = np.mean(data)
        elif statistic == "Median":
            original_stat = np.median(data)
        elif statistic == "Standard Deviation":
            original_stat = np.std(data)
        elif statistic == "90th Percentile":
            original_stat = np.percentile(data, 90)
        
        # Results
        col1, col2, col3 = st.columns(3)
        with col1:
            st.metric("Original Statistic", f"{original_stat:.4f}")
        with col2:
            st.metric(f"{confidence_level}% CI Lower", f"{ci_lower:.4f}")
        with col3:
            st.metric(f"{confidence_level}% CI Upper", f"{ci_upper:.4f}")
        
        # Visualization
        fig = create_distribution_plot(bootstrap_results, 
                                     f"Bootstrap Distribution of {statistic}", 
                                     f"{statistic} Value")
        st.plotly_chart(fig, use_container_width=True)
        
        st.markdown(f"""
        <div class="success-box">
        <h4>📊 Interpretation</h4>
        <p>We can be <strong>{confidence_level}% confident</strong> that the true {statistic.lower()} 
        of your population is between <strong>{ci_lower:.4f}</strong> and <strong>{ci_upper:.4f}</strong>.</p>
        
        <p>The original sample {statistic.lower()} was <strong>{original_stat:.4f}</strong>.</p>
        </div>
        """, unsafe_allow_html=True)

def financial_risk_simulation():
    """Financial risk analysis with Monte Carlo"""
    st.markdown('<h2 class="section-header">💰 Financial Risk Analysis</h2>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="explanation-box">
    <h3>Understand Financial Risk with Monte Carlo</h3>
    Analyze investment portfolios, loan defaults, option pricing, and other financial scenarios 
    where uncertainty plays a crucial role.
    </div>
    """, unsafe_allow_html=True)
    
    # Choose financial model
    financial_models = [
        "📈 Portfolio Risk Analysis",
        "🏠 Mortgage Default Risk",
        "📊 Option Pricing (Black-Scholes)",
        "💼 Business Cash Flow Projection"
    ]
    
    model_choice = st.selectbox("Choose financial model:", financial_models)
    
    if model_choice == "📈 Portfolio Risk Analysis":
        portfolio_risk_analysis()
    elif model_choice == "🏠 Mortgage Default Risk":
        mortgage_default_analysis()
    elif model_choice == "📊 Option Pricing (Black-Scholes)":
        option_pricing_analysis()
    elif model_choice == "💼 Business Cash Flow Projection":
        cash_flow_analysis()

def portfolio_risk_analysis():
    """Portfolio risk analysis using Monte Carlo"""
    st.markdown("#### Portfolio Risk Analysis")
    
    show_explanation(
        "Portfolio Risk Basics",
        """
        <strong>Value at Risk (VaR):</strong> Maximum expected loss over a specific time period at a given confidence level<br>
        <strong>Monte Carlo approach:</strong> Simulate thousands of possible market scenarios to estimate potential losses<br>
        <strong>Why it's useful:</strong> Helps investors understand downside risk and make informed decisions
        """
    )
    
    # Portfolio parameters
    st.markdown("##### Portfolio Configuration")
    
    col1, col2 = st.columns(2)
    with col1:
        initial_value = st.number_input("Initial Portfolio Value ($):", value=100000, min_value=1000)
        time_horizon = st.selectbox("Time Horizon:", ["1 Day", "1 Week", "1 Month", "1 Year"])
    with col2:
        expected_return = st.number_input("Expected Annual Return (%):", value=8.0) / 100
        volatility = st.number_input("Annual Volatility (%):", value=15.0) / 100
    
    # Convert time horizon to fraction of year
    time_map = {"1 Day": 1/252, "1 Week": 1/52, "1 Month": 1/12, "1 Year": 1.0}
    dt = time_map[time_horizon]
    
    # Simulation parameters
    n_simulations = st.slider("Number of simulations:", 1000, 50000, 10000)
    confidence_levels = st.multiselect("Confidence levels for VaR:", [90, 95, 99], default=[95, 99])
    
    if st.button("Run Portfolio Risk Analysis"):
        # Monte Carlo simulation for portfolio returns
        returns = []
        
        for _ in range(n_simulations):
            # Generate random return using geometric Brownian motion
            random_shock = np.random.normal(0, 1)
            period_return = expected_return * dt + volatility * np.sqrt(dt) * random_shock
            returns.append(period_return)
        
        returns = np.array(returns)
        portfolio_values = initial_value * (1 + returns)
        losses = initial_value - portfolio_values
        
        # Calculate VaR and other risk metrics
        st.markdown("#### Risk Metrics")
        
        metrics_cols = st.columns(len(confidence_levels) + 2)
        
        with metrics_cols[0]:
            st.metric("Expected Return", f"${np.mean(portfolio_values) - initial_value:.2f}")
            st.metric("Volatility", f"${np.std(portfolio_values):.2f}")
        
        with metrics_cols[1]:
            st.metric("Maximum Loss", f"${np.max(losses):.2f}")
            st.metric("Expected Loss", f"${np.mean(losses):.2f}")
        
        for i, conf_level in enumerate(confidence_levels):
            var_value = np.percentile(losses, conf_level)
            with metrics_cols[i + 2]:
                st.metric(f"VaR ({conf_level}%)", f"${var_value:.2f}")
                st.metric(f"CVaR ({conf_level}%)", f"${np.mean(losses[losses >= var_value]):.2f}")
        
        # Visualization
        fig = make_subplots(
            rows=2, cols=2,
            subplot_titles=['Portfolio Value Distribution', 'Loss Distribution', 
                           'Return Distribution', 'VaR Illustration'],
        )
        
        # Portfolio values histogram
        fig.add_trace(
            go.Histogram(x=portfolio_values, nbinsx=50, name='Portfolio Values'),
            row=1, col=1
        )
        
        # Loss distribution
        fig.add_trace(
            go.Histogram(x=losses, nbinsx=50, name='Losses'),
            row=1, col=2
        )
        
        # Return distribution
        fig.add_trace(
            go.Histogram(x=returns*100, nbinsx=50, name='Returns (%)'),
            row=2, col=1
        )
        
        # VaR illustration
        sorted_losses = np.sort(losses)
        probs = np.arange(len(sorted_losses)) / len(sorted_losses) * 100
        fig.add_trace(
            go.Scatter(x=probs, y=sorted_losses, mode='lines', name='Loss CDF'),
            row=2, col=2
        )
        
        # Add VaR lines
        for conf_level in confidence_levels:
            var_value = np.percentile(losses, conf_level)
            fig.add_hline(y=var_value, line_dash="dash", 
                         annotation_text=f"VaR {conf_level}%: ${var_value:.0f}",
                         row=2, col=2)
        
        fig.update_layout(height=600, showlegend=False, title="Portfolio Risk Analysis Results")
        st.plotly_chart(fig, use_container_width=True)
        
        # Risk interpretation
        st.markdown(f"""
        <div class="warning-box">
        <h4>⚠️ Risk Assessment for {time_horizon}</h4>
        <ul>
        <li><strong>Expected portfolio value:</strong> ${np.mean(portfolio_values):,.2f}</li>
        <li><strong>Standard deviation:</strong> ${np.std(portfolio_values):,.2f}</li>
        <li><strong>Probability of loss:</strong> {np.sum(losses > 0) / len(losses) * 100:.1f}%</li>
        <li><strong>Worst case scenario:</strong> Loss of ${np.max(losses):,.2f}</li>
        </ul>
        </div>
        """, unsafe_allow_html=True)

def scientific_uncertainty_simulation():
    """Scientific uncertainty analysis"""
    st.markdown('<h2 class="section-header">🔬 Scientific Uncertainty Analysis</h2>', unsafe_allow_html=True)
    
    st.markdown("""
    <div class="explanation-box">
    <h3>Uncertainty Propagation in Scientific Calculations</h3>
    When you measure quantities with some uncertainty, how does that uncertainty affect your final results?
    Monte Carlo simulation is perfect for this kind of error propagation analysis.
    </div>
    """, unsafe_allow_html=True)
    
    # Choose scientific application
    scientific_apps = [
        "🧪 Chemical Reaction Yield",
        "🌡️ Heat Transfer Calculation", 
        "⚗️ Concentration Calculation",
        "🔬 Microscopy Measurement Analysis"
    ]
    
    app_choice = st.selectbox("Choose scientific application:", scientific_apps)
    
    if app_choice == "🧪 Chemical Reaction Yield":
        chemical_reaction_analysis()
    elif app_choice == "🌡️ Heat Transfer Calculation":
        heat_transfer_analysis()
    elif app_choice == "⚗️ Concentration Calculation":
        concentration_analysis()
    elif app_choice == "🔬 Microscopy Measurement Analysis":
        microscopy_analysis()

def chemical_reaction_analysis():
    """Chemical reaction yield analysis"""
    st.markdown("#### Chemical Reaction Yield Analysis")
    
    show_explanation(
        "Error Propagation in Chemistry",
        """
        <strong>The Problem:</strong> Every measurement has uncertainty. When we combine measurements 
        in calculations, how does this uncertainty propagate?<br><br>
        
        <strong>Example:</strong> If you measure reactant masses with ±0.01g uncertainty, 
        what's the uncertainty in your calculated yield?<br><br>
        
        <strong>Monte Carlo Solution:</strong> Simulate the calculation thousands of times 
        with random values within the measurement uncertainty ranges.
        """
    )
    
    st.markdown("##### Reaction: A + B → C")
    st.markdown("Calculate theoretical and actual yield with measurement uncertainties")
    
    # Reaction parameters
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown("**Molecular Weights (g/mol)**")
        mw_a = st.number_input("MW of A:", value=58.44, format="%.2f")
        mw_b = st.number_input("MW of B:", value=40.00, format="%.2f") 
        mw_c = st.number_input("MW of C:", value=74.55, format="%.2f")
        
        st.markdown("**Measured Masses (g)**")
        mass_a = st.number_input("Mass of A used:", value=5.00, format="%.3f")
        mass_b = st.number_input("Mass of B used:", value=3.00, format="%.3f")
        mass_c_actual = st.number_input("Mass of C obtained:", value=4.50, format="%.3f")
    
    with col2:
        st.markdown("**Measurement Uncertainties**")
        unc_mw = st.number_input("MW uncertainty (g/mol):", value=0.01, format="%.3f")
        unc_mass = st.number_input("Mass uncertainty (g):", value=0.01, format="%.3f")
        
        st.markdown("**Stoichiometry**")
        stoich_a = st.number_input("Stoichiometric coefficient of A:", value=1)
        stoich_b = st.number_input("Stoichiometric coefficient of B:", value=1)
        stoich_c = st.number_input("Stoichiometric coefficient of C:", value=1)
    
    if st.button("Calculate Yield with Uncertainty"):
        # Define the yield calculation function
        def calculate_yield(mw_a_val, mw_b_val, mw_c_val, mass_a_val, mass_b_val, mass_c_actual_val):
            # Calculate moles of reactants
            moles_a = mass_a_val / mw_a_val
            moles_b = mass_b_val / mw_b_val
            
            # Find limiting reagent
            moles_a_needed = moles_b * (stoich_a / stoich_b)
            moles_b_needed = moles_a * (stoich_b / stoich_a)
            
            if moles_a < moles_a_needed:
                # A is limiting
                theoretical_moles_c = moles_a * (stoich_c / stoich_a)
            else:
                # B is limiting  
                theoretical_moles_c = moles_b * (stoich_c / stoich_b)
            
            # Theoretical mass of C
            theoretical_mass_c = theoretical_moles_c * mw_c_val
            
            # Percent yield
            percent_yield = (mass_c_actual_val / theoretical_mass_c) * 100
            
            return percent_yield
        
        # Set up Monte Carlo parameters
        params = {
            'mw_a_val': {'type': 'normal', 'mean': mw_a, 'std': unc_mw},
            'mw_b_val': {'type': 'normal', 'mean': mw_b, 'std': unc_mw},
            'mw_c_val': {'type': 'normal', 'mean': mw_c, 'std': unc_mw},
            'mass_a_val': {'type': 'normal', 'mean': mass_a, 'std': unc_mass},
            'mass_b_val': {'type': 'normal', 'mean': mass_b, 'std': unc_mass},
            'mass_c_actual_val': {'type': 'normal', 'mean': mass_c_actual, 'std': unc_mass}
        }
        
        # Run Monte Carlo simulation
        results = monte_carlo_simulation(calculate_yield, params, 10000)
        
        # Calculate nominal yield (without uncertainty)
        nominal_yield = calculate_yield(mw_a, mw_b, mw_c, mass_a, mass_b, mass_c_actual)
        
        # Display results
        st.markdown("#### Results")
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Nominal Yield", f"{nominal_yield:.2f}%")
        with col2:
            st.metric("Mean Yield", f"{results['statistics']['mean']:.2f}%")
        with col3:
            st.metric("Std Uncertainty", f"±{results['statistics']['std']:.2f}%")
        with col4:
            ci = results['statistics']['confidence_interval_95']
            st.metric("95% CI", f"[{ci[0]:.2f}, {ci[1]:.2f}]%")
        
        # Visualization
        fig = create_distribution_plot(results['results'], 
                                     "Chemical Reaction Yield Distribution", 
                                     "Yield (%)")
        st.plotly_chart(fig, use_container_width=True)
        
        # Analysis
        st.markdown(f"""
        <div class="success-box">
        <h4>🧪 Analysis</h4>
        <p><strong>Your reaction yield:</strong> {results['statistics']['mean']:.2f} ± {results['statistics']['std']:.2f}%</p>
        <p><strong>Uncertainty range (95% confidence):</strong> {ci[0]:.2f}% to {ci[1]:.2f}%</p>
        <p><strong>Relative uncertainty:</strong> {(results['statistics']['std']/results['statistics']['mean'])*100:.1f}%</p>
        </div>
        """, unsafe_allow_html=True)

# Additional helper functions for other analysis types would go here...
def correlation_analysis(df):
    """Placeholder for correlation analysis"""
    st.info("Correlation analysis implementation would go here...")

def mean_variance_analysis(df):
    """Placeholder for mean/variance analysis"""
    st.info("Mean/variance analysis implementation would go here...")

def regression_analysis(df):
    """Placeholder for regression analysis"""
    st.info("Regression analysis implementation would go here...")

def mortgage_default_analysis():
    """Placeholder for mortgage analysis"""
    st.info("Mortgage default analysis implementation would go here...")

def option_pricing_analysis():
    """Placeholder for option pricing"""
    st.info("Option pricing analysis implementation would go here...")

def cash_flow_analysis():
    """Placeholder for cash flow analysis"""
    st.info("Cash flow analysis implementation would go here...")

def heat_transfer_analysis():
    """Placeholder for heat transfer analysis"""
    st.info("Heat transfer analysis implementation would go here...")

def concentration_analysis():
    """Placeholder for concentration analysis"""
    st.info("Concentration analysis implementation would go here...")

def microscopy_analysis():
    """Placeholder for microscopy analysis"""
    st.info("Microscopy analysis implementation would go here...")

if __name__ == "__main__":
    main()