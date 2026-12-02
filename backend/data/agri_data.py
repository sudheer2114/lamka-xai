"""
Simulated Agriculture Data for LAMKA-XAI.
Contains Mandi prices and Crop Advisory information.
"""

from datetime import date

# Mandi Prices (Simulated for Demo)
# Format: { State -> { District -> { Market -> { Commodity -> Price_per_Quintal } } } }
MANDI_PRICES = {
    "Telangana": {
        "Warangal": {
            "Warangal Market": {
                "Cotton": 6800,
                "Chilli (Red)": 18500,
                "Turmeric": 7200,
                "Paddy (Common)": 2200
            },
            "Enumamula": {
                "Cotton": 6850,
                "Maize": 2100
            }
        },
        "Hyderabad": {
            "Bowenpally": {
                "Tomato": 1200,  # Rs 12/kg -> 1200/quintal
                "Onion": 2500,
                "Potato": 1800,
                "Green Chilli": 3500
            },
            "Gudimalkapur": {
                "Rose": 8000,
                "Marigold": 4000
            }
        },
        "Nizamabad": {
            "Nizamabad Market": {
                "Turmeric": 7500,
                "Soybean": 4800,
                "Maize": 2150
            }
        },
        "Karimnagar": {
            "Jammikunta": {
                "Cotton": 6700,
                "Paddy": 2180
            }
        }
    },
    "Andhra Pradesh": {
        "Guntur": {
            "Guntur Market": {
                "Chilli (Teja)": 21000,
                "Cotton": 6900
            }
        },
        "Kurnool": {
            "Adoni": {
                "Cotton": 6750,
                "Groundnut": 5800
            }
        }
    }
}

# Crop Advisory Data
CROP_ADVISORY = {
    "cotton": {
        "sowing_time": "June - July (Kharif)",
        "soil": "Black cotton soil (Regur soil) with good drainage.",
        "fertilizer": "NPK ratio 120:60:60 kg/ha. Apply Zinc Sulphate 50kg/ha.",
        "pests": ["Pink Bollworm", "Whitefly", "Aphids"],
        "disease_management": "For Pink Bollworm, use pheromone traps (5/acre). Spray Profenofos if infestation is high."
    },
    "paddy": {
        "sowing_time": "June-July (Kharif), Nov-Dec (Rabi)",
        "soil": "Clayey or clay-loam soil with good water retention.",
        "fertilizer": "Urea, DAP, MOP. Nitrogen needs to be split into 3 doses.",
        "pests": ["Stem Borer", "Brown Plant Hopper", "Leaf Folder"],
        "disease_management": "For Blast disease, spray Tricyclazole 0.6g/liter of water."
    },
    "chilli": {
        "sowing_time": "July - August",
        "soil": "Well-drained black or red loamy soil.",
        "fertilizer": "NPK 120:60:60. High potassium requirement.",
        "pests": ["Thrips", "Mites", "Fruit Borer"],
        "disease_management": "For Die-back/Fruit rot, spray Copper Oxychloride 3g/liter."
    },
    "tomato": {
        "sowing_time": "June-July (Kharif), Oct-Nov (Rabi)",
        "soil": "Sandy loam to clay loam, pH 6.0-7.0.",
        "fertilizer": "FYM 25t/ha, NPK 100:60:60.",
        "pests": ["Fruit Borer", "Whitefly"],
        "disease_management": "For Early Blight, spray Mancozeb 2g/liter."
    },
    "turmeric": {
        "sowing_time": "May - June",
        "soil": "Red loamy or sandy loam soils.",
        "fertilizer": "Apply heavy organic manure. NPK 60:50:120.",
        "pests": ["Rhizome Scale", "Shoot Borer"],
        "disease_management": "For Rhizome Rot, treat seed rhizomes with Ridomil."
    }
}
