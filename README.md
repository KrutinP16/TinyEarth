# Tiny Earth Explorer

A comprehensive interactive web application for analyzing and visualizing microbial soil sample data collected as part of the Tiny Earth research initiative. This application provides multiple visualization tools to explore bacterial isolates, environmental factors, and antibiotic-producing organisms across different geographic regions.

## Overview

The Tiny Earth Explorer is built using Python Shiny and provides an intuitive interface for researchers and students to:

- Analyze microbial diversity across different ZIP codes and regions
- Visualize relationships between environmental factors and bacterial characteristics
- Explore isolate profiles with detailed biochemical test results
- Study antibiotic-producing organisms and their distribution patterns

## Features

### 1. **Isolate Profile Dashboard**

- Interactive bar charts showing frequency counts of different bacterial characteristics
- Regional filtering (Downtown, Central, North, West, East, South, UTSA Main Campus)
- ZIP code-specific analysis
- Statistical summaries including average temperature, CFUs/g, and sample counts

### 2. **Dynamic Histograms**

- Distribution analysis of numerical and categorical variables
- Statistical overlays showing mean and median values
- Region-based filtering capabilities

### 3. **Static Scatterplots**

- Correlation analysis between variables
- Regression line fitting for numerical data
- Color-coded by ZIP code for geographic insights
- Statistical correlation coefficients

### 4. **Interactive Scatterplots**

- Hover functionality revealing detailed information about each data point
- Environmental factors and isolate characteristics display
- Jitter effects for better point visibility
- Custom styling and enhanced user experience

### 5. **Pathogen Data Integration**

- Embedded pathogen mapping interface
- External pathogen data analysis page
- Seamless navigation between different data views

## Data Structure

The application analyzes a comprehensive dataset containing:

### Environmental Factors

- **Geographic Information**: ZIP codes, sampling locations
- **Climate Data**: Temperature, weather conditions
- **Vegetation Details**: Plant species, vegetation descriptions
- **Site Characteristics**: Sampling site descriptions, soil conditions

### Microbial Characteristics

- **Colony Counts**: CFUs/g measurements
- **Biochemical Tests**:
  - Gram staining results (Positive/Negative)
  - Metabolic tests (Lactose Fermenter, Motile Organisms, etc.)
  - Enzyme tests (Gelatinase, Indole, Citrate)
  - Specialized tests (MR Positive, VP Positive, Esculin Hydrolysis)
- **Antibiotic Activity**: Identification of antibiotic-producing isolates
- **ESKAPE Pathogens**: Analysis of clinically relevant bacterial strains

### Sample Information

- **Collection Details**: Date, month, sampling methodology
- **Student Data**: Collector names and observations
- **Quality Metrics**: Fun ratings and additional observations

## Technical Stack

- **Backend**: Python with Shiny framework
- **Data Processing**: Pandas for data manipulation
- **Visualizations**:
  - Matplotlib and Seaborn for static plots
  - Plotly for interactive visualizations
- **Statistical Analysis**: NumPy for numerical computations
- **Web Interface**: HTML/CSS with responsive design

## Requirements

```
pandas
matplotlib
seaborn
shiny
plotly
numpy
```

## Installation & Setup

1. **Clone the repository:**

   ```bash
   git clone <repository-url>
   cd App
   ```

2. **Install dependencies:**

   ```bash
   pip install pandas matplotlib seaborn shiny plotly numpy
   ```

3. **Verify data files:**
   Ensure the following files are present:

   ```
   data/
   ├── tiny_earth.csv          # Main dataset
   ├── tiny_earth_2024.csv     # Additional dataset
   www/
   └── pathogen_map.html       # Pathogen visualization page
   ```

4. **Run the application:**

   ```bash
   python run.py
   ```

5. **Access the application:**
   Open your browser and navigate to the local server address (typically `http://localhost:8000`)

## Usage Guide

### Regional Analysis

1. **Select Region**: Use the dropdown menus to filter data by:

   - Geographic regions (Downtown, Central, North, West, East, South)
   - UTSA Main Campus
   - Specific ZIP codes

2. **Interpret Results**:
   - Bar heights indicate frequency of bacterial characteristics
   - Statistical summaries provide context for sample size and environmental conditions
   - Color coding helps distinguish between different categories

### Variable Exploration

1. **Choose Variables**: Select from numerical variables (Temperature, CFUs/g, biochemical test results) or categorical variables (ZIP codes)
2. **Compare Distributions**: Use histograms to understand data spread and central tendencies
3. **Correlation Analysis**: Explore relationships between variables using scatterplots

### Interactive Features

1. **Hover for Details**: Move your cursor over data points in interactive plots to see comprehensive information
2. **Filter and Compare**: Use multiple filter combinations to compare different regions or conditions
3. **Statistical Insights**: Observe correlation coefficients and trend lines for data relationships

## Geographic Coverage

The dataset includes samples from San Antonio, Texas area ZIP codes:

- **Downtown**: 78201-78208, 78212, 78215
- **Central**: 78209, 78213, 78216, 78218, 78231, 78236
- **North**: 78217, 78229-78234, 78240, 78247-78249, 78258-78260
- **West**: 78227-78228, 78237-78238, 78242, 78245, 78250-78257
- **East**: 78219-78223, 78235, 78239, 78243, 78263
- **South**: 78210-78211, 78214, 78224-78226, 78241, 78244, 78246, 78264
- **UTSA Main Campus**: 78249

## Research Applications

This application supports various research objectives:

1. **Biodiversity Studies**: Analyze microbial diversity patterns across different environments
2. **Antibiotic Discovery**: Identify and map antibiotic-producing organisms
3. **Environmental Microbiology**: Correlate environmental factors with microbial characteristics
4. **Educational Tools**: Provide hands-on experience with real scientific data
5. **Geographic Microbiology**: Study spatial distribution of bacterial communities

## Data Insights

The current dataset contains information from **175 soil samples** with:

- Multiple bacterial isolates per sample
- Comprehensive biochemical characterization
- Geographic distribution across San Antonio
- Seasonal collection data
- Student researcher observations and experiences

## Contributing

This project is part of the Tiny Earth initiative. To contribute:

1. Follow standard scientific data collection protocols
2. Ensure data quality and completeness
3. Include proper geographic and environmental metadata
4. Document any new variables or measurement techniques

## License

This project is part of the Tiny Earth educational and research initiative. Please refer to Tiny Earth guidelines for data usage and publication policies.

## Support

For technical issues or questions about the application:

- Check the console output for error messages
- Verify data file integrity and format
- Ensure all required Python packages are installed

For questions about the Tiny Earth project or data interpretation:

- Consult with your course instructor or research supervisor
- Reference Tiny Earth protocol documentation
- Connect with the broader Tiny Earth community

## Updates and Maintenance

- The application automatically loads the most recent data from `data/tiny_earth.csv`
- New samples can be added by updating the CSV file with the same column structure
- Regional mappings can be modified in the `manual_region_map` dictionary within `run.py`
