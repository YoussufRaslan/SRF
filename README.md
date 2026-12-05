# EcoFuel Pro — SRF Production Analysis Suite

**EcoFuel Pro** is a Streamlit web application built by the **Sustainability Squad** team to evaluate **Solid Recovered Fuel (SRF)** production from municipal, industrial, commercial, and mixed solid waste streams.

Live App: https://srf-app.streamlit.app/

## Features

- **Waste Stream & Composition Modeling:** Enter custom component fractions, load typical presets per waste type (`Municipal`, `Industrial`, `Commercial`, `Mixed`), or normalize components to 100%.
- **Process Configuration:** Dynamic process flow (Presorting, Primary Shredding, Mechanical Separation, Drying, and optional Secondary Shredding) with support for 20–85% moisture drying pathways (`Mechanical Press`, `Biodrying`, `Rotary Drum`, `Belt Dryer`, `Solar Tunnel`).
- **Energy & CO₂ Impact:** Computes final SRF mass, effective moisture, Higher Heating Value (HHV), total recovered energy, coal/oil equivalents, and avoided CO₂ emissions.
- **Standardized Quality Classification:** Classifies Net Calorific Value (NCV), Chlorine, and Mercury (median & 80th percentile) according to **EN ISO 21640 (formerly EN 15359 / CEN/TS 15359)**.
- **In-Memory PDF Reports:** Generates and downloads formatted PDF analysis reports without writing temporary files to disk.

## Local Setup

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
streamlit run Home.py
```

## Team Members

1. Abdulmoniem Tareq  
2. Fatma Ezz-Eldin  
3. Hager Hosny  
4. Mennatullah Wageh  
5. Youssef Osama  
6. Youssef Raslan

## License & Copyright

Copyright (c) 2025 Youssef Raslan (GitHub: @YoussufRaslan).  
All rights reserved.

This software is proprietary and confidential.  
No part of this code may be copied, modified, distributed, or used  
without express written permission from the copyright holder.
