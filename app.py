import streamlit as st
from geopy.geocoders import Nominatim
import numpy as np

st.set_page_config(page_title="General Travel Time", page_icon="⏱️", layout="centered")

def get_coordinates(address):
    geolocator = Nominatim(user_agent="travel_time_app")
    try:
        location = geolocator.geocode(address)
        if location:
            return location.latitude, location.longitude
        return None, None
    except:
        return None, None

def haversine_distance(lat1, lon1, lat2, lon2):
    R = 6371  
    lat1, lon1, lat2, lon2 = map(np.radians, [lat1, lon1, lat2, lon2])
    dlat = lat2 - lat1
    dlon = lon2 - lon1
    a = np.sin(dlat/2)**2 + np.cos(lat1) * np.cos(lat2) * np.sin(dlon/2)**2
    c = 2 * np.arcsin(np.sqrt(a))
    return R * c

st.title("⏱️ General Travel Time Estimator")
st.markdown("Simply enter your starting and ending points. We calculate the straight-line aerial distance and use an assumed driving speed to give you the general travel time.")

st.divider()

store_address = st.text_input("Starting Location (From)", "Mumbai, India")
drop_address = st.text_input("Destination (To)", "Pune, India")

st.divider()

average_speed_kmh = 40  # Default assumed average driving speed

if st.button("Calculate Travel Time", use_container_width=True):
    with st.spinner("Finding coordinates and estimating time..."):
        store_lat, store_lon = get_coordinates(store_address)
        drop_lat, drop_lon = get_coordinates(drop_address)
        
        if not store_lat or not drop_lat:
            st.error("Could not find coordinates for one or both addresses. Please be more specific.")
        else:
            distance = haversine_distance(store_lat, store_lon, drop_lat, drop_lon)
            
            # Add a 20% multiplier to aerial distance to roughly estimate driving distance
            driving_distance = distance * 1.2 
            
            # Time components in hours
            processing_hours = 4
            dispatch_hours = 6
            transit_hours = driving_distance / 50.0  # Assumed 50 km/h average transit speed for trucks
            out_for_delivery_hours = 4
            
            total_time_hours = processing_hours + dispatch_hours + transit_hours + out_for_delivery_hours
            
            total_days = int(total_time_hours // 24)
            remaining_hours = int(total_time_hours % 24)
            
            if total_days > 0:
                st.success(f"### 📦 Expected Delivery Time: **{total_days} Days and {remaining_hours} Hours**")
            else:
                st.success(f"### 📦 Expected Delivery Time: **{remaining_hours} Hours**")
                
            st.markdown("---")
            st.markdown("#### 📜 Timeline Breakdown")
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.info(f"**📦 Processing & Packing**\n\nTakes ~{processing_hours} hours.")
            with col2:
                st.info(f"**🏭 Dispatch & Sorting**\n\nTakes ~{dispatch_hours} hours.")
            with col3:
                # Format transit time nicely
                t_days = int(transit_hours // 24)
                t_hrs = int(transit_hours % 24)
                t_str = f"{t_days}d {t_hrs}h" if t_days > 0 else f"{int(transit_hours)} hours"
                st.warning(f"**🚚 In Transit**\n\nDistance: {int(driving_distance)} km\n\nTime: ~{t_str}")
            with col4:
                st.success(f"**🏠 Out for Delivery**\n\nTakes ~{out_for_delivery_hours} hours.")
