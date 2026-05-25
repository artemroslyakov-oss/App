import streamlit as st
import pandas as pd

# --- INITIAL DATA & LOCALIZATION ---
# Base data for European Agro-Climatic Zones
ZONES = {
    "Atlantic (e.g., FR, UK, DE, BE)": {"yield_mod": 1.1, "pest_pressure": "High"},
    "Continental (e.g., PL, CZ, RO, HU)": {"yield_mod": 0.9, "pest_pressure": "Medium"},
    "Mediterranean (e.g., ES, IT, GR)": {"yield_mod": 0.7, "pest_pressure": "Low (Drought Risk)"},
    "Boreal (e.g., SE, FI, EE)": {"yield_mod": 0.65, "pest_pressure": "Low"}
}

CROPS = {
    "Winter Wheat": {"base_yield": 8.0, "base_price": 210, "seed_cost": 90, "n_req": 190},
    "Grain Maize": {"base_yield": 10.5, "base_price": 195, "seed_cost": 180, "n_req": 220},
    "Winter Rapeseed": {"base_yield": 3.5, "base_price": 470, "seed_cost": 110, "n_req": 170},
    "Sunflower": {"base_yield": 2.5, "base_price": 420, "seed_cost": 100, "n_req": 60},
    "Barley": {"base_yield": 7.0, "base_price": 185, "seed_cost": 80, "n_req": 150}
}

st.set_page_config(page_title="EuroAgri Profit Optimizer", layout="wide")

st.title("🇪🇺 EuroAgri: Broadacre Technology Optimizer")
st.markdown("Calculate the most profitable farming strategy localized to your European agro-climatic zone.")

# --- SIDEBAR: GLOBAL SETTINGS ---
st.sidebar.header("1. Localize Environment")
selected_zone = st.sidebar.selectbox("Agro-Climatic Zone", list(ZONES.keys()))
selected_crop = st.sidebar.selectbox("Main Crop", list(CROPS.keys()))

st.sidebar.header("2. Market Prices (€)")
crop_price = st.sidebar.number_input(f"Crop Sale Price (€/t)", value=CROPS[selected_crop]["base_price"])
n_price = st.sidebar.number_input("Nitrogen Price (€/kg N)", value=1.2, help="Price per pure kg of Nitrogen")
diesel_price = st.sidebar.number_input("Diesel Price (€/L)", value=1.4)

# --- MAIN SECTION: TECHNOLOGY ADJUSTMENTS ---
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader(f"Strategy Comparison for {selected_crop} in {selected_zone}")
    
    # Technology parameters based on agronomic research
    # Integrated is the 'Best Practice' target
    tech_data = {
        "Conventional (High Intensity)": {"yield_pct": 1.0, "n_pct": 1.1, "chem_cost": 250, "ops_cost": 300},
        "Integrated (IPM/Best Practice)": {"yield_pct": 0.96, "n_pct": 0.85, "chem_cost": 160, "ops_cost": 280},
        "Low-Input (Extensive)": {"yield_pct": 0.75, "n_pct": 0.50, "chem_cost": 70, "ops_cost": 220}
    }
    
    results = []
    base_potential = CROPS[selected_crop]["base_yield"] * ZONES[selected_zone]["yield_mod"]
    
    for name, params in tech_data.items():
        # Calculations
        actual_yield = base_potential * params["yield_pct"]
        revenue = actual_yield * crop_price
        
        # Costs
        seed = CROPS[selected_crop]["seed_cost"]
        fert = CROPS[selected_crop]["n_req"] * params["n_pct"] * n_price
        pesticides = params["chem_cost"]
        machinery = params["ops_cost"]
        fixed_costs = 200 # Average European overhead
        
        total_costs = seed + fert + pesticides + machinery + fixed_costs
        profit = revenue - total_costs
        
        results.append({
            "Technology": name,
            "Yield (t/ha)": round(actual_yield, 2),
            "Revenue (€/ha)": round(revenue, 2),
            "Variable Costs (€/ha)": round(total_costs - fixed_costs, 2),
            "Net Margin (€/ha)": round(profit, 2),
            "Efficiency (kg Yield/kg N)": round(actual_yield / (CROPS[selected_crop]["n_req"] * params["n_pct"]), 3)
        })

    df = pd.DataFrame(results)
    
    # Highlighting the winner
    best_tech = df.loc[df['Net Margin (€/ha)'].idxmax()]
    
    st.dataframe(df.style.highlight_max(subset=['Net Margin (€/ha)'], color='lightgreen'))

with col2:
    st.info(f"**Agronomic Recommendation:**")
    if best_tech['Technology'] == "Integrated (IPM/Best Practice)":
        st.success("The 'Best Practice' technology is currently the most profitable. This confirms that reducing inputs via precision timing and IPM provides higher margins than chasing top yields.")
    elif best_tech['Technology'] == "Conventional (High Intensity)":
        st.warning("High intensity is currently winning due to high crop prices or low input costs. Watch for soil degradation and regulatory 'Green Deal' penalties.")
    else:
        st.error("Market conditions favor a Low-Input strategy. Consider cutting costs further or checking soil quality.")

    st.metric("Max Profit", f"€{best_tech['Net Margin (€/ha)']}/ha")
    st.metric("Optimal Yield", f"{best_tech['Yield (t/ha)']} t/ha")

# --- CUSTOMIZATION TABLE ---
st.divider()
st.subheader("3. Fine-Tune Inputs & Dosages")
st.write("Correct the data below to match your specific farm situation:")

# Allow user to edit the table directly
edited_df = st.data_editor(df, num_rows="fixed")

st.markdown("""
### How to use this for Profitability:
1. **Localization:** The zone affects the 'Yield Potential'. For example, Atlantic zones have high humidity (fungicide costs increase) but high yields.
2. **Integrated Technology:** This assumes you use **Soil Testing** and **Threshold-based spraying**. It is agronomically superior as it prevents over-fertilization and pesticide resistance.
3. **Price Correction:** If Urea or Ammonium Nitrate prices spike, the 'Integrated' or 'Low-Input' strategies will quickly outperform 'Conventional'.
""")