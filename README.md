# 🎲 Universal Monte Carlo Simulator

A comprehensive, educational web application for Monte Carlo simulation that makes statistical analysis accessible to everyone - no statistics knowledge required!

## 🌟 Features

### 📚 Educational Approach
- **Step-by-step guidance** with explanations for every action
- **Interactive tutorials** teaching Monte Carlo concepts
- **Rich tooltips** explaining statistical terms
- **Visual explanations** of complex concepts
- **Real-world examples** across multiple domains

### 🧮 Universal Simulation Engine
- **Custom formula simulation** - Enter any mathematical formula
- **Automatic uncertainty propagation** - See how input uncertainties affect results
- **Multiple distribution types**: Normal, Uniform, Triangular, Log-normal
- **Sensitivity analysis** - Understand which variables matter most

### 📊 Data Analysis Tools
- **Bootstrap confidence intervals** for any statistic
- **Correlation analysis with uncertainty**
- **Regression analysis with prediction intervals**
- **File upload support** (CSV, Excel)
- **Manual data entry** option

### 💰 Financial Risk Analysis
- **Portfolio Value at Risk (VaR)** calculations
- **Monte Carlo option pricing** (Black-Scholes)
- **Mortgage default risk** modeling
- **Business cash flow** projections

### 🔬 Scientific Applications
- **Chemical reaction yield** analysis with measurement uncertainty
- **Heat transfer calculations** with error propagation
- **Concentration calculations** with analytical uncertainty
- **Microscopy measurement** analysis

### 📈 Advanced Visualizations
- **Interactive plots** with Plotly
- **Distribution analysis** (histograms, box plots, Q-Q plots)
- **Sensitivity charts** showing variable importance
- **Confidence interval** visualizations
- **Risk assessment** dashboards

## 🚀 Quick Start

### Installation

1. **Clone or download** this repository
2. **Create a virtual environment**:
   ```bash
   python -m venv monte_carlo_env
   source monte_carlo_env/bin/activate  # On Windows: monte_carlo_env\Scripts\activate
   ```
3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

### Running the Application

```bash
# Activate virtual environment (if not already active)
source monte_carlo_env/bin/activate

# Run the Streamlit app
streamlit run monte_carlo_app.py
```

The application will open in your web browser at `http://localhost:8501`

## 📖 How to Use

### 🎯 For Beginners
1. Start with **"📚 Learn About Monte Carlo"** to understand the concepts
2. Try the **interactive π estimation** to see Monte Carlo in action
3. Move to **"🧮 Custom Formula Simulation"** with simple examples
4. Gradually explore more advanced features

### 🔬 For Scientists/Engineers
1. Use **"🔬 Scientific Uncertainty"** for error propagation
2. Upload your data in **"📊 Data Analysis"** for bootstrap analysis
3. Create custom formulas for your specific calculations
4. Analyze sensitivity to understand which measurements need more precision

### 💼 For Finance Professionals
1. Start with **"💰 Financial Risk Analysis"**
2. Use **Portfolio Risk Analysis** for VaR calculations
3. Model **option pricing** with uncertainty in parameters
4. Analyze **cash flow projections** with uncertain inputs

### 📊 For Data Analysts
1. Upload datasets in **"📊 Data Analysis"**
2. Use **bootstrap methods** for confidence intervals
3. Perform **correlation analysis** with uncertainty
4. Create **regression models** with prediction intervals

## 🎓 Educational Content

### What You'll Learn
- **Monte Carlo fundamentals** - Why randomness solves deterministic problems
- **Uncertainty quantification** - How to measure and interpret uncertainty
- **Risk assessment** - Understanding probabilities and confidence intervals
- **Error propagation** - How measurement errors affect final results
- **Statistical distributions** - When to use different probability distributions
- **Sensitivity analysis** - Identifying the most important variables

### Interactive Examples
- **π Estimation** - Classic Monte Carlo demonstration
- **Investment Portfolio** - Risk analysis with real financial data
- **Chemical Reactions** - Scientific uncertainty propagation
- **Survey Data** - Bootstrap confidence intervals

## 📋 Technical Requirements

### Python Version
- Python 3.7 or higher

### Key Dependencies
- **Streamlit** - Web application framework
- **NumPy** - Numerical computing
- **Pandas** - Data manipulation
- **SciPy** - Statistical functions
- **Plotly** - Interactive visualizations
- **Matplotlib/Seaborn** - Additional plotting capabilities

### Browser Compatibility
- Modern web browsers (Chrome, Firefox, Safari, Edge)
- JavaScript enabled
- Minimum screen resolution: 1024x768

## 🌐 Deployment Options

### Local Development
```bash
streamlit run monte_carlo_app.py
```

### Streamlit Cloud (Free)
1. Push code to GitHub
2. Connect to [share.streamlit.io](https://share.streamlit.io)
3. Deploy with one click

### Heroku Deployment
1. Add `setup.sh` and `Procfile` (see deployment folder)
2. Deploy to Heroku
3. Access via custom URL

### Docker Deployment
```dockerfile
FROM python:3.9-slim
COPY . /app
WORKDIR /app
RUN pip install -r requirements.txt
CMD ["streamlit", "run", "monte_carlo_app.py", "--server.port=8501"]
```

## 🛠️ Customization

### Adding New Simulation Types
1. Create a new function in the appropriate section
2. Add it to the selection menu
3. Follow the existing pattern for parameter input and visualization

### Custom Distributions
Extend the `monte_carlo_simulation` function to support additional probability distributions:

```python
elif param_config['type'] == 'beta':
    samples = np.random.beta(
        param_config['alpha'], 
        param_config['beta'], 
        num_simulations
    )
```

### New Analysis Types
Add new analysis functions following the pattern:

```python
def your_custom_analysis(df):
    st.markdown("#### Your Custom Analysis")
    # Your analysis code here
    # Use show_explanation() for educational content
    # Use create_distribution_plot() for visualizations
```

## 📚 Examples and Tutorials

### Example 1: Simple Addition with Uncertainty
```
Formula: x + y
x: Normal distribution (mean=10, std=1)
y: Normal distribution (mean=5, std=0.5)
Result: Distribution of sum with propagated uncertainty
```

### Example 2: Investment Portfolio
```
Initial Value: $100,000
Expected Return: 8% annually
Volatility: 15% annually
Time Horizon: 1 year
Result: Distribution of portfolio values and VaR calculation
```

### Example 3: Chemical Reaction
```
Reaction: A + B → C
Measured masses with ±0.01g uncertainty
Molecular weights with ±0.01 g/mol uncertainty
Result: Reaction yield distribution with confidence intervals
```

## 🤝 Contributing

We welcome contributions! Areas where help is needed:

### New Features
- Additional probability distributions
- More scientific applications
- Advanced financial models
- Machine learning integration

### Improvements
- Better mobile responsiveness
- Performance optimization
- Additional languages
- More tutorial content

### Bug Reports
- Use GitHub issues
- Include screenshots
- Provide detailed steps to reproduce

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🙏 Acknowledgments

- **Streamlit team** - For the amazing web app framework
- **NumPy/SciPy community** - For robust scientific computing tools
- **Plotly** - For interactive visualization capabilities
- **Educational inspiration** - From university statistics courses worldwide

## 📞 Support

### Getting Help
1. Check the **📚 Learn About Monte Carlo** section in the app
2. Review the examples and tutorials
3. Search existing GitHub issues
4. Create a new issue with detailed description

### Common Issues
- **Import errors**: Ensure all dependencies are installed
- **Performance**: Reduce number of simulations for complex calculations
- **Memory issues**: Use smaller datasets or fewer simulations

## 🔮 Future Plans

### Version 2.0 Features
- **Machine Learning integration** - Monte Carlo for ML uncertainty
- **Time series analysis** - Monte Carlo forecasting
- **Optimization under uncertainty** - Robust optimization
- **Bayesian analysis** - MCMC sampling
- **Real-time data** - Live market data integration

### Educational Enhancements
- **Video tutorials** - Step-by-step video guides
- **Interactive courses** - Structured learning paths
- **Certification** - Knowledge testing and certificates
- **Multilingual support** - Spanish, French, German translations

---

**Happy Simulating!** 🎲✨

*Making Monte Carlo simulation accessible to everyone, one random sample at a time.*