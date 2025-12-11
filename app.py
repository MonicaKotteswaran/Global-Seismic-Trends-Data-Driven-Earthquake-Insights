import streamlit as st
import pandas as pd
import sqlalchemy
import plotly.express as px

# MySQL connection
engine = sqlalchemy.create_engine("mysql+pymysql://root:root@127.0.0.1/USGS")

# Streamlit Page Settings
st.set_page_config(
    page_title="🌍 Global Seismic Trends: Data-Driven Earthquake Insights",
    layout="wide"
)

# Sidebar Navigation
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Project Introduction", "SQL Queries","Insights", "Creator Info"])


base="light"
primaryColor="slateBlue"
backgroundColor="mintCream"
secondaryBackgroundColor="darkSeaGreen"
baseRadius="full"


backgroundColor="aliceBlue"
secondaryBackgroundColor="skyBlue"
baseRadius="none"

# -------------------------------- PAGE 1 --------------------------------
if page == "Project Introduction":
    st.title("🌍 Global Seismic Trends: Data-Driven Earthquake Insights")

    st.image("DashboardImage.png", use_container_width=False, width=700)

    st.subheader("📊 A Streamlit App for Exploring Earthquake Data (Past 5 Years)")
    st.write("""
        This project analyzes **Earthquake** data from the **USGS** covering the past five years, 
        focusing on seismic trends such as strongest quakes, shallow events, and regional activity. 
        By combining insights from **Geoscience** and **Seismology**, the study highlights how earthquakes 
        shape our planet and communities. The findings also emphasize the importance of disaster management,
        where scientific understanding supports preparedness and resilience against seismic hazards

        **Features:**
        - Interactive SQL queries  
        - Dynamic visual insights  
        - Depth & magnitude analytics  

        **Database Used:** `usgs_db`
    """)


# -------------------------------- PAGE 2 --------------------------------
elif page == "SQL Queries":
    st.title("📋 SQL Query Results")

    # SQL Query Options
    options = {
        "1. Top 10 strongest earthquakes": """
            SELECT * FROM earthquakes 
            WHERE type='earthquake'
            ORDER BY mag DESC LIMIT 10;
        """,

        "2. Top 10 deepest earthquakes": """
            SELECT * FROM earthquakes
            WHERE type='earthquake'
            ORDER BY depth_km DESC LIMIT 10;
        """,

        "3. Shallow earthquakes (<50 km) with mag > 7.5": """
            SELECT * FROM earthquakes
            WHERE depth_km < 50 AND mag > 7.5 AND type='earthquake';
        """,

        "4. Average depth by Continent/Country": """
            SELECT country, AVG(depth_km) AS avg_depth
            FROM earthquakes
            GROUP BY country
            ORDER BY avg_depth DESC;
        """,

        "5. Average magnitude per magnitude type": """
            SELECT magType, AVG(mag) AS avg_mag
            FROM earthquakes
            GROUP BY magType;
        """,

        "6. Year with most earthquakes": """
            SELECT year, COUNT(*) AS count
            FROM earthquakes
            WHERE type='earthquake'
            GROUP BY year
            ORDER BY count DESC LIMIT 1;
        """,

        "7. Month with most earthquakes": """
            SELECT MONTHNAME(time) AS month_name, COUNT(*) AS count
            FROM earthquakes
            WHERE type='earthquake'
            GROUP BY month_name
            ORDER BY count DESC LIMIT 1;
        """,

        "8. Day of week with most earthquakes": """
            SELECT day_of_week, COUNT(*) AS count
            FROM earthquakes
            WHERE type='earthquake'
            GROUP BY day_of_week
            ORDER BY count DESC LIMIT 1;
        """,

        "9. Earthquake count per hour of day": """
            SELECT HOUR(time) AS hour, COUNT(*) AS count
            FROM earthquakes
            GROUP BY hour
            ORDER BY hour;
        """,

        "10. Most active reporting network": """
            SELECT net, COUNT(*) AS count
            FROM earthquakes
            GROUP BY net
            ORDER BY count DESC LIMIT 1;
        """,

        "11. Top 5 places with highest casualities reports": """
            SELECT place, felt, time, country
            FROM earthquakes
            ORDER BY felt DESC LIMIT 5;
        """,

        "14. Reviewed vs automatic earthquakes": """
            SELECT status, COUNT(*) AS count
            FROM earthquakes
            WHERE type='earthquake'
            GROUP BY status;
        """,

        "15. Count by earthquake type": """
            SELECT type, COUNT(*) AS count
            FROM earthquakes
            GROUP BY type;
        """,

        "16. Number of earthquakes by data type": """
            SELECT types, COUNT(*) AS count
            FROM earthquakes
            GROUP BY types;
        """,

        "17. Average RMS & gap per country": """
            SELECT country, AVG(rms) AS avg_rms, AVG(gap) AS avg_gap
            FROM earthquakes
            GROUP BY country;
        """,

        "18. Events with high station coverage (nst > 100)": """
            SELECT *
            FROM earthquakes
            WHERE nst > 100;
        """,

        "19. Number of tsunamis triggered per year": """
            SELECT year, COUNT(*) AS tsunami_count
            FROM earthquakes
            WHERE tsunami = 1
            GROUP BY year
            ORDER BY year;
        """,

        "20. Count by alert levels": """
            SELECT alert, COUNT(*) AS count
            FROM earthquakes
            WHERE alert IS NOT NULL AND type='earthquake'
            GROUP BY alert
            ORDER BY count DESC;
        """,

        "21. Top 5 countries with highest avg magnitude": """
            SELECT country, AVG(mag) AS avg_mag
            FROM earthquakes
            WHERE year >= YEAR(CURDATE()) - 10
            GROUP BY country
            ORDER BY avg_mag DESC LIMIT 5;
        """,

        "22. Countries with shallow & deep quakes in same month": """
            SELECT country, year,
                MAX(month = 1) AS Jan, MAX(month = 2) AS Feb, MAX(month = 3) AS Mar,
                MAX(month = 4) AS Apr, MAX(month = 5) AS May, MAX(month = 6) AS Jun,
                MAX(month = 7) AS Jul, MAX(month = 8) AS Aug, MAX(month = 9) AS Sep,
                MAX(month = 10) AS Oct, MAX(month = 11) AS Nov, MAX(month = 12) AS `Dec`
            FROM (
                SELECT DISTINCT e1.country, e1.year, e1.month
                FROM earthquakes e1
                JOIN earthquakes e2
                    ON e1.country = e2.country
                    AND e1.year = e2.year
                    AND e1.month = e2.month
                WHERE e1.depth_flag='Shallow'
                AND e2.depth_flag='Deep'
            ) AS t
            GROUP BY country, year
            ORDER BY country, year;
        """,

        "23. Year-over-year global growth rate": """
            SELECT year,
                   COUNT(*) AS total_quakes,
                   LAG(COUNT(*)) OVER (ORDER BY year) AS prev_year,
                   ROUND(
                        (COUNT(*) - LAG(COUNT(*)) OVER (ORDER BY year)) /
                        LAG(COUNT(*)) OVER (ORDER BY year) * 100, 2
                   ) AS growth_rate
            FROM earthquakes
            GROUP BY year
            ORDER BY year;
        """,

        "24. Top 3 most seismically active regions": """
            SELECT country,
                   COUNT(*) AS quake_count,
                   AVG(mag) AS avg_mag,
                   (COUNT(*) * AVG(mag)) AS activity_score
            FROM earthquakes
            GROUP BY country
            ORDER BY activity_score DESC LIMIT 3;
        """,

        "25. Avg depth of quakes within ±5° latitude": """
            SELECT country, AVG(depth_km) AS avg_depth
            FROM earthquakes
            WHERE latitude BETWEEN -5 AND 5
            GROUP BY country
            ORDER BY avg_depth DESC;
        """,

        "26. Countries with highest shallow-to-deep ratio": """
            SELECT country,
                SUM(depth_flag='Shallow') AS shallow_count,
                SUM(depth_flag='Deep') AS deep_count,
                ROUND(
                    SUM(depth_flag='Shallow') /
                    NULLIF(SUM(depth_flag='Deep'), 0), 2
                ) AS ratio
            FROM earthquakes
            GROUP BY country
            ORDER BY ratio DESC;
        """,

        "27. Avg magnitude difference (tsunami vs non-tsunami)": """
            SELECT 
                AVG(CASE WHEN tsunami = 1 THEN mag END) -
                AVG(CASE WHEN tsunami = 0 THEN mag END) AS diff
            FROM earthquakes;
        """,

        "28. Events with highest error score": """
            SELECT id, place, country, gap, rms,
                   (COALESCE(gap, 0) + COALESCE(rms, 0)) AS error_score
            FROM earthquakes
            ORDER BY error_score DESC LIMIT 10;
        """,

        "30. Top countries with most deep-focus quakes (>300 km)": """
            SELECT country, COUNT(*) AS deep_count
            FROM earthquakes
            WHERE depth_km > 300
            GROUP BY country
            ORDER BY deep_count DESC LIMIT 10;
        """
    }

    choice = st.selectbox("Select a question:", list(options.keys()))
    query = options[choice]

    df = pd.read_sql(query, engine)
    st.subheader(choice)
    st.dataframe(df, use_container_width=True)

# -------------------------------- PAGE 3 --------------------------------
elif page == "Insights":
    st.title("🌍 Global Seismic Activity Dashboard")

    df = """
        SELECT type, mag,depth_km,tsunami
        FROM earthquakes
        WHERE type='earthquake';
    """
    df = pd.read_sql(df, engine)
    # Top KPIs    
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("**Total Earthquakes**", len(df[df['type']=='earthquake']))
    col2.metric("**Avg Magnitude**", round(df['mag'].mean(), 2))
    col3.metric("**Avg Depth (km)**", round(df['depth_km'].mean(), 2))
    col4.metric("**Tsunami Count**", df[df['tsunami'] == 1].shape[0])


    st.subheader(" Earthquake Count per Year")
    query1 = """
        SELECT year, COUNT(*) AS count
        FROM earthquakes
        WHERE type='earthquake'
        GROUP BY year
        ORDER BY year;
    """
    df_year = pd.read_sql(query1, engine)
    st.line_chart(df_year, x="year", y="count",use_container_width=True)

    st.subheader("Average Magnitude per Country (Top 10)")
    query2 = """
        SELECT country, AVG(mag) AS avg_mag
        FROM earthquakes
        WHERE mag IS NOT NULL
        GROUP BY country
        ORDER BY avg_mag DESC
        LIMIT 10;
    """
    df_mag = pd.read_sql(query2, engine)
    fig = px.bar(df_mag, x="avg_mag", y="country", orientation="h",color_continuous_scale='RdYlBu_r')
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("🌍 Top 10 Strongest Earthquakes - Map View")

    query_strong = """
        SELECT place, mag, latitude, longitude
        FROM earthquakes
        WHERE type='earthquake'
        ORDER BY mag DESC
        LIMIT 10;
    """

    df_strong = pd.read_sql(query_strong, engine)

# Streamlit map works only if the column names are "lat" and "lon"
    df_map = df_strong.rename(columns={"latitude": "lat", "longitude": "lon"})

    st.write("### Strongest Earthquakes (Top 10)")
    st.dataframe(df_strong)

# Display map
    st.map(df_map)

# Display all Earthquake for year 2025
    year2025 = """
    SELECT * FROM earthquakes where type="earthquake" and year=2025 ORDER BY mag DESC LIMIT 1000;
    """
    df_2025=pd.read_sql(year2025, engine)

    fig = px.scatter_geo(
    df_2025,
    lat='latitude',
    lon='longitude',
    color='mag',
    color_continuous_scale='RdYlBu_r',  # Red to Blue reversed
    size='mag',
    size_max=5,
    projection='natural earth',
    hover_name='place',
    hover_data={'mag': True}
)

    fig.update_layout(
    geo=dict(showland=True, landcolor='rgb(217, 217, 217)'),
    coloraxis_colorbar=dict(title='Magnitude')
)
    st.write("### Global Earthquake for year 2025")
    st.plotly_chart(fig, use_container_width=True)


    # BUSINESS INSIGHTS
    st.subheader("💡 Business Insights & Recommendations")
    st.write("""
        **Key Findings:**
        - Seismic activity has increased in the last few years, particularly along the Pacific Ring of Fire.
        - Countries with the highest average magnitude include deep-ocean regions and subduction zones.
        - Shallow earthquakes (<50 km) contribute to most surface-level damage.

        **Business / Government Recommendations:**
        - Increase early-warning detection systems in high-risk countries.
        - Improve building codes in earthquake-prone cities to minimize damage.
        - Insurance providers should re-evaluate premium models based on rising seismic trends.
        - Governments should prioritize monitoring around subduction zones to reduce casualties.

        **Data Impact:**
        These insights help global agencies, engineers, and policymakers plan disaster-preparedness strategies and allocate emergency resources more effectively.
    """)


# -------------------------------- PAGE 4 --------------------------------
elif page == "Creator Info":
    st.title("👩‍💻 Creator of this Project")
    st.write("""
        **Developed by:** Monica Kotteswaran  
        **Skills:** Python, SQL, Data Analysis, Streamlit, Pandas  
    """)

