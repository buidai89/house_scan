import requests
import pandas as pd

FEATURESERVER_URL = "https://services.arcgis.com/xdsHIIxuCWByZiCB/arcgis/rest/services/CRoSL_Layer_N/FeatureServer/0/query"
ADDRESSES_CSV = "nz-addresses.csv"
AIMS_ADDRESS = "aims-address.csv"
HOUSING_NEW_ZEALAND = "auckland_gov_properties.csv"
HOUSING_NEW_ZEALAND_ADDRESS = "auckland_gov_properties_with_address.csv"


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
        features = data.get("features", [])
        if not features:
            break

        all_rows.extend([f["attributes"] for f in features])
        if len(features) < batch_size:
            break

        result_offset += batch_size

    df = pd.DataFrame(all_rows)
    df["listed_for_sale"] = False
    return df


def load_address():
    # Load CSV files as strings
    gov_df = pd.read_csv(HOUSING_NEW_ZEALAND, dtype=str)
    aims_df = pd.read_csv(AIMS_ADDRESS, dtype=str)
    nz_df = pd.read_csv(ADDRESSES_CSV, dtype=str)

    # Normalize column names to lowercase
    gov_df.columns = gov_df.columns.str.strip().str.lower()
    aims_df.columns = aims_df.columns.str.strip().str.lower()
    nz_df.columns = nz_df.columns.str.strip().str.lower()

    # Merge aims-address.csv onto gov_df using 'parcel_id'
    merged_df = gov_df.merge(aims_df[['parcel_id', 'address_id']], on='parcel_id', how='left')

    # Merge nz-addresses.csv onto the result using 'address_id'
    merged_df = merged_df.merge(nz_df[['address_id', 'full_address_ascii']], on='address_id', how='left')
    return merged_df


def main():
    # 1. Load properties
    df_props = fetch_auckland_properties()
    df_props.to_csv(HOUSING_NEW_ZEALAND, index=False)

    # 2. Load NZ addresses CSV
    merged_df = load_address()
    merged_df.to_csv(HOUSING_NEW_ZEALAND_ADDRESS, index=False)


if __name__ == "__main__":
    main()
