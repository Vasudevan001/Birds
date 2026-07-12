import streamlit as st
import pandas as pd
import plotly.express as px

# ------------------------------------------------------------
# Load data
# ------------------------------------------------------------
df = pd.read_csv('cleandata_birds.csv')

st.set_page_config(page_title="Bird Observation Dashboard", page_icon="🐦", layout="wide")
st.title('🐦 Bird Observation Dashboard')

# ------------------------------------------------------------
# Sidebar filters
# ------------------------------------------------------------
st.sidebar.header('Filters')

habitat = st.sidebar.multiselect(
    'Select Habitat',
    df['Habitat'].unique(),
    default=list(df['Habitat'].unique())
)

season = st.sidebar.multiselect(
    'Select Season',
    df['season'].dropna().unique(),
    default=list(df['season'].dropna().unique())
)

year = st.sidebar.multiselect(
    'Select Year',
    sorted(df['Year'].dropna().unique()),
    default=sorted(df['Year'].dropna().unique())
)

bird_list = ['All Birds'] + sorted(df['Common_Name'].dropna().unique().tolist())
bird_choice = st.sidebar.selectbox('Select Bird Name', bird_list)

filtered_df = df[
    df['Habitat'].isin(habitat) &
    df['season'].isin(season) &
    df['Year'].isin(year)
]

# Bird name dropdown — filters to exactly one species when chosen
if bird_choice != 'All Birds':
    filtered_df = filtered_df[filtered_df['Common_Name'] == bird_choice]

COLORS = {'Forest': 'green', 'Grassland': 'orange'}

# ============================================================
# TOTAL OVERVIEW
# ============================================================
st.header('📊 Total Overview')

col1, col2, col3, col4 = st.columns(4)
col1.metric('Total Observations', f"{len(filtered_df):,}")
col2.metric('Unique Species', f"{filtered_df['Common_Name'].nunique():,}")
col3.metric('Plots Surveyed', f"{filtered_df['Plot_Name'].nunique():,}")
col4.metric('Observers', f"{filtered_df['Observer'].nunique():,}")

if bird_choice != 'All Birds':
    st.subheader(f'Full Details for "{bird_choice}"')
    if filtered_df.empty:
        st.warning('No observations found for this bird with the current filters.')
    else:
        st.write(f"Total observations: **{len(filtered_df):,}**")

        # Quick summary counts by habitat
        st.dataframe(
            filtered_df.groupby(['Common_Name', 'Habitat']).size().reset_index(name='Count')
        )

        # Full raw data — every column, every matching row
        st.write("**All matching records (full data):**")
        st.dataframe(filtered_df)

        # Let the user download just this bird's data
        csv_data = filtered_df.to_csv(index=False).encode('utf-8')
        st.download_button(
            label=f"Download all '{bird_choice}' records as CSV",
            data=csv_data,
            file_name=f"{bird_choice.replace(' ', '_')}_observations.csv",
            mime='text/csv'
        )

st.markdown('---')

# ============================================================
# 1. TEMPORAL ANALYSIS
# ============================================================
st.header('📅 Temporal Analysis')

st.subheader('Observations by Season')
season_count = filtered_df.groupby(['season', 'Habitat']).size().reset_index(name='Count')
fig = px.bar(season_count, x='season', y='Count', color='Habitat', color_discrete_map=COLORS)
st.plotly_chart(fig)

st.subheader('Observations by Year')
year_count = filtered_df.groupby(['Year', 'Habitat']).size().reset_index(name='Count')
fig = px.bar(year_count, x='Year', y='Count', color='Habitat', color_discrete_map=COLORS)
st.plotly_chart(fig)

st.subheader('Observations by Year and Month')
heatmap_data = filtered_df.groupby(['Year', 'Month']).size().reset_index(name='Count')
fig = px.density_heatmap(heatmap_data, x='Month', y='Year', z='Count', color_continuous_scale='YlOrRd')
st.plotly_chart(fig)

# ============================================================
# 2. SPATIAL ANALYSIS
# ============================================================
st.header('🗺️ Spatial Analysis')

st.subheader('Unique Species by Location Type')
location_species = filtered_df.groupby('Location_Type')['Common_Name'].nunique().reset_index(name='Unique_Species')
fig = px.bar(location_species, x='Location_Type', y='Unique_Species', color='Unique_Species', color_continuous_scale='Greens')
st.plotly_chart(fig)

st.subheader('Top 10 Plots by Species Richness')
plot_species = filtered_df.groupby('Plot_Name')['Common_Name'].nunique().sort_values(ascending=False).head(10).reset_index(name='Unique_Species')
fig = px.bar(plot_species, x='Plot_Name', y='Unique_Species', color='Unique_Species', color_continuous_scale='Teal')
st.plotly_chart(fig)

# ============================================================
# 3. SPECIES ANALYSIS
# ============================================================
st.header('🦉 Species Analysis')

st.subheader('Top 10 Species by Habitat')
species_count = filtered_df.groupby(['Common_Name', 'Habitat']).size().reset_index(name='Count')
top_species = species_count.groupby('Common_Name')['Count'].sum().sort_values(ascending=False).head(10).index
fig = px.bar(species_count[species_count['Common_Name'].isin(top_species)], x='Common_Name', y='Count', color='Habitat', color_discrete_map=COLORS)
st.plotly_chart(fig)

st.subheader('Sex Distribution by Habitat')
sex_count = filtered_df.groupby(['Sex', 'Habitat']).size().reset_index(name='Count')
fig = px.bar(sex_count, x='Sex', y='Count', color='Habitat', color_discrete_map=COLORS)
st.plotly_chart(fig)

st.subheader('Identification Method by Habitat')
id_count = filtered_df.groupby(['ID_Method', 'Habitat']).size().reset_index(name='Count')
fig = px.bar(id_count, x='ID_Method', y='Count', color='Habitat', color_discrete_map=COLORS)
st.plotly_chart(fig)

# ============================================================
# 4. ENVIRONMENTAL CONDITIONS
# ============================================================
st.header('🌤️ Environmental Conditions')

st.subheader('Observations by Temperature')
fig = px.histogram(filtered_df, x='Temperature', color='Habitat', color_discrete_map=COLORS, nbins=20, barmode='overlay', opacity=0.7)
st.plotly_chart(fig)

st.subheader('Observations by Humidity')
fig = px.histogram(filtered_df, x='Humidity', color='Habitat', color_discrete_map=COLORS, nbins=20, barmode='overlay', opacity=0.7)
st.plotly_chart(fig)

st.subheader('Observations by Sky Condition')
sky_count = filtered_df.groupby(['Sky', 'Habitat']).size().reset_index(name='Count')
fig = px.bar(sky_count, x='Sky', y='Count', color='Habitat', color_discrete_map=COLORS)
st.plotly_chart(fig)

st.subheader('Observations by Wind Condition')
wind_count = filtered_df.groupby(['Wind', 'Habitat']).size().reset_index(name='Count')
fig = px.bar(wind_count, x='Wind', y='Count', color='Habitat', color_discrete_map=COLORS)
st.plotly_chart(fig)

# ============================================================
# 5. DISTANCE AND BEHAVIOR
# ============================================================
st.header('📏 Distance and Behavior')

st.subheader('Observations by Distance')
distance_count = filtered_df.groupby(['Distance', 'Habitat']).size().reset_index(name='Count')
fig = px.bar(distance_count, x='Distance', y='Count', color='Habitat', color_discrete_map=COLORS)
st.plotly_chart(fig)

st.subheader('Flyover Observed by Habitat')
flyover_count = filtered_df.groupby(['Flyover_Observed', 'Habitat']).size().reset_index(name='Count')
fig = px.bar(flyover_count, x='Flyover_Observed', y='Count', color='Habitat', color_discrete_map=COLORS)
st.plotly_chart(fig)

# ============================================================
# 6. OBSERVER TRENDS
# ============================================================
st.header('👀 Observer Trends')

st.subheader('Observations per Observer')
observer_count = filtered_df.groupby(['Observer', 'Habitat']).size().reset_index(name='Count')
fig = px.bar(observer_count, x='Observer', y='Count', color='Habitat', color_discrete_map=COLORS)
st.plotly_chart(fig)

# ============================================================
# 7. CONSERVATION INSIGHTS
# ============================================================
st.header('🛡️ Conservation Insights')

st.subheader('PIF Watchlist Status by Habitat')
watchlist_count = filtered_df.groupby(['PIF_Watchlist_Status', 'Habitat']).size().reset_index(name='Count')
fig = px.bar(watchlist_count, x='PIF_Watchlist_Status', y='Count', color='Habitat', color_discrete_map=COLORS)
st.plotly_chart(fig)

st.subheader('Top 10 At-Risk Species')
at_risk = filtered_df