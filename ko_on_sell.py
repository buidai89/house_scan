import requests
import pandas as pd
from bs4 import BeautifulSoup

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

    # Merge all columns from aims-address.csv onto gov_df using 'parcel_id'
    merged_df = gov_df.merge(aims_df, on='parcel_id', how='left')

    # Merge all columns from nz-addresses.csv onto the result using 'address_id'
    merged_df = merged_df.merge(nz_df, on='address_id', how='left')

    return merged_df


def suburb_counts():
    """
    Print unique suburb_locality values and the count of addresses in each.
    """
    # Load the merged CSV
    df = pd.read_csv(HOUSING_NEW_ZEALAND_ADDRESS, dtype=str)
    df.columns = df.columns.str.strip().str.lower()  # normalize column names
    if 'suburb_locality' not in df.columns:
        print("Column 'suburb_locality' not found.")
        return
    counts = df.groupby('suburb_locality')['full_address_ascii'].count().sort_values(ascending=False)
    print(counts)

def addresses_in_suburb(suburb=""):
    """
    Return addresses in the given suburb_locality as a list.

    Args:
        suburb (str): suburb_locality to filter by.
                      If 'all suburb' or empty, return all addresses.

    Returns:
        List of addresses (list of str)
    """
    # Load the merged CSV
    df = pd.read_csv(HOUSING_NEW_ZEALAND_ADDRESS, dtype=str)
    df.columns = df.columns.str.strip().str.lower()  # normalize column names
    if 'suburb_locality' not in df.columns or 'full_address_ascii' not in df.columns:
        raise ValueError("Required columns not found in the dataset.")
    if isinstance(suburb, str):
        if not suburb or suburb.strip().lower() == "all":
            addresses = df['full_address_ascii']
        else:
            addresses = df[df['suburb_locality'].str.strip().str.lower() == suburb.strip().lower()][
                'full_address_ascii']
    elif isinstance(suburb, list):
        suburbs_norm = [s.strip().lower() for s in suburb]
        addresses = df[df['suburb_locality'].str.strip().str.lower().isin(suburbs_norm)]['full_address_ascii']
    else:
        raise TypeError("suburb must be a string or a list of strings.")

    return addresses.dropna().tolist()

def is_listed_for_sale(address):
    """
    Check if a property is listed for sale on Trade Me.
    """
    search_url = f"https://www.trademe.co.nz/a/property/residential/search?search_string={address.replace(' ', '+')}"
    resp = requests.get(search_url)
    soup = BeautifulSoup(resp.text, 'html.parser')

    # Adjust the selector based on Trade Me page structure
    listings = soup.find_all('div', class_='listing-card')
    return len(listings) > 0

def main():
    # 1. Load properties
    df_props = fetch_auckland_properties()
    df_props.to_csv(HOUSING_NEW_ZEALAND, index=False)

    # 2. Load NZ addresses CSV
    merged_df = load_address()
    merged_df.to_csv(HOUSING_NEW_ZEALAND_ADDRESS, index=False)

    # 3. list suburb
    # suburb_counts()

    # 4. Search by suburb
    # addresses_in_suburb("Sunnynook")
    # addresses_in_suburb("Manurewa")

    # 5. Find listing on Trademe
    addresses = addresses_in_suburb("all")
    # addresses = addresses_in_suburb(["Manurewe", "Manurewa East", "Mangere East", "Otara", "Clendon Park", "Papatoetoe", "Conifer Grove", "Takanini", "Papakura"])
    # addresses = addresses_in_suburb([ "One Tree Hill", "Mount Albert", "Remuera","Mount Wellington", "Sandringham", "Mount Roskill"])
    # addresses = addresses_in_suburb(["Massey", "Grey Lynn", "Avondale", "Te Atatu Peninsula", "Point Chevalier", "Henderson", "Glen Eden"])
    # addresses = addresses_in_suburb(["Birkdale", "Bayview", "Beach Haven"])
    for addr in addresses:
        try:
            if is_listed_for_sale(addr):
                print(f"Listing found: {addr}")
        except Exception as e:
            print(f"Error checking {addr}: {e}")

if __name__ == "__main__":
    main()
