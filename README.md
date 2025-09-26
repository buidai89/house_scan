# Auckland Public Houses Checker

This tool extracts **government-owned houses in Auckland** from the LINZ ArcGIS REST API and checks if any of them are currently listed for sale on **TradeMe**.

## Features
- Fetches latest Auckland public house data from LINZ (ArcGIS service).
- Extracts property addresses.
- Searches TradeMe for listings matching those addresses.
- Outputs a CSV file with a `listed_for_sale` flag.

## Requirements
- Python 3.9+
- Dependencies in `requirements.txt`

Install dependencies:
```bash
pip install -r requirements.txt
