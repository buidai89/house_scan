import requests
import pandas as pd

FEATURESERVER_URL = "https://services.arcgis.com/xdsHIIxuCWByZiCB/arcgis/rest/services/CRoSL_Layer_N/FeatureServer/0/query"


def fetch_auckland_properties():
    """
    Fetch Auckland properties from CRoSL FeatureServer
    """
    params = {
        "where": "Region='Auckland' AND Managed_By='Housing New Zealand'",  # Filter for Auckland
        "outFields": "*",  # All available fields
        "f": "json",
        "returnGeometry": "false",
        "resultRecordCount": 2000  # Batch limit, can loop for more
    }

    response = requests.get(FEATURESERVER_URL, params=params)
    data = response.json()

    if "features" not in data:
        raise ValueError("No features found. Check query or server response.")

    rows = [f["attributes"] for f in data["features"]]
    df = pd.DataFrame(rows)
    df["listed_for_sale"] = False  # Placeholder column
    return df


def main():
    df = fetch_auckland_properties()

    # Placeholder: implement TradeMe check function here
    # Example: df["listed_for_sale"] = df["Title_No"].apply(trademe_check)

    df.to_csv("auckland_gov_properties.csv", index=False)
    print(f"Saved {len(df)} Auckland properties to CSV.")


if __name__ == "__main__":
    main()
