import requests
import pandas as pd

FEATURESERVER_URL = "https://services.arcgis.com/xdsHIIxuCWByZiCB/arcgis/rest/services/CRoSL_Layer_N/FeatureServer/0/query"

def fetch_auckland_properties():
    all_rows = []
    batch_size = 2000
    result_offset = 0

    while True:
        params = {
            "where": "Region='Auckland' AND Managed_By='Housing New Zealand'",
            "outFields": "*",
            "f": "json",
            "returnGeometry": "false",
            "resultRecordCount": batch_size,
            "resultOffset": result_offset
        }

        response = requests.get(FEATURESERVER_URL, params=params)
        data = response.json()

        if "features" not in data or not data["features"]:
            break

        rows = [f["attributes"] for f in data["features"]]
        all_rows.extend(rows)

        # Stop if less than batch size (last batch)
        if len(rows) < batch_size:
            break

        result_offset += batch_size

    df = pd.DataFrame(all_rows)
    df["listed_for_sale"] = False
    return df

def main():
    df = fetch_auckland_properties()
    df.to_csv("auckland_gov_properties.csv", index=False)
    print(f"Saved {len(df)} Auckland properties to CSV.")

if __name__ == "__main__":
    main()
