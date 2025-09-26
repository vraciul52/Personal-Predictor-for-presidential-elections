import pandas as pd
import numpy as np
import os # Import os to check for file existence
import matplotlib.pyplot as plt # <--- ADD THIS LINE

# --- CONFIGURATION: YOU MUST UPDATE THESE IF NECESSARY ---

FILE_PATHS = {
    "round1_complete": "pv_part_cntry_prsd (1).csv",
    "round2_current": "pv_part_cntry_prsd.csv",
}

COLUMN_MAPPING = {
    "precinct_id": "unique_precinct_id_col",
    "county": "precinct_county_name",
    "r1_registered_voters": "a",
    "r1_ballots_cast": "b",
    "r1_valid_votes": "d",
    "r1_candidate1_votes": "GEORGE-NICOLAE SIMION-voturi",
    "r1_candidate2_votes": "NICUȘOR-DANIEL DAN-voturi",
    "r2_registered_voters": "a",
    "r2_ballots_cast": "b",
    "r2_valid_votes": "d",
    "r2_candidate1_votes": "GEORGE-NICOLAE SIMION-voturi",
    "r2_candidate2_votes": "NICUȘOR-DANIEL DAN-voturi",
}

# --- END OF CONFIGURATION ---

def create_dummy_files_if_needed():
    """Creates dummy CSV files if the specified files in FILE_PATHS do not exist."""
    files_created = False
    if not os.path.exists(FILE_PATHS["round1_complete"]):
        print(f"File '{FILE_PATHS['round1_complete']}' not found. Creating dummy Round 1 data.")
        # Dummy Round 1 Data
        data_r1 = {
            "precinct_county_name": ["CountyA"] * 10 + ["CountyB"] * 10,
            "uat_siruta": [1017]*5 + [1018]*5 + [2017]*5 + [2018]*5,
            "precinct_nr": list(range(1,11)) + list(range(1,11)),
            "a": np.random.randint(500, 1500, 20),
            "b": np.random.randint(300, 1000, 20),
            "d": np.random.randint(250, 950, 20),
            "GEORGE-NICOLAE SIMION-voturi": np.random.randint(50, 400, 20),
            "NICUȘOR-DANIEL DAN-voturi": np.random.randint(50, 400, 20),
        }
        df_r1 = pd.DataFrame(data_r1)
        df_r1["d"] = df_r1.apply(lambda row: row["GEORGE-NICOLAE SIMION-voturi"] + row["NICUȘOR-DANIEL DAN-voturi"] + np.random.randint(0,20), axis=1)
        df_r1["b"] = df_r1.apply(lambda row: row["d"] + np.random.randint(0,50), axis=1)
        df_r1.to_csv(FILE_PATHS["round1_complete"], index=False)
        files_created = True

    if not os.path.exists(FILE_PATHS["round2_current"]):
        print(f"File '{FILE_PATHS['round2_current']}' not found. Creating dummy Round 2 data.")
        # Ensure Round 1 dummy exists to base Round 2 dummy on it
        if not os.path.exists(FILE_PATHS["round1_complete"]):
             print(f"Error: Cannot create dummy Round 2 because Round 1 dummy ('{FILE_PATHS['round1_complete']}') is also missing or failed to create.")
             return True # Indicate an issue that likely requires script halt

        df_r1_for_r2_dummy = pd.read_csv(FILE_PATHS["round1_complete"])
        df_r1_subset = df_r1_for_r2_dummy.sample(min(10, len(df_r1_for_r2_dummy))).reset_index(drop=True)
        data_r2 = {
            "precinct_county_name": df_r1_subset["precinct_county_name"],
            "uat_siruta": df_r1_subset["uat_siruta"],
            "precinct_nr": df_r1_subset["precinct_nr"],
            "a": df_r1_subset["a"],
            "b": (df_r1_subset["b"] * np.random.uniform(0.8, 1.1)).astype(int),
            "d": np.random.randint(180, 850, len(df_r1_subset)),
            "GEORGE-NICOLAE SIMION-voturi": np.random.randint(40, 350, len(df_r1_subset)),
            "NICUȘOR-DANIEL DAN-voturi": np.random.randint(40, 350, len(df_r1_subset)),
        }
        df_r2 = pd.DataFrame(data_r2)
        if not df_r2.empty:
            df_r2["d"] = df_r2.apply(lambda row: row["GEORGE-NICOLAE SIMION-voturi"] + row["NICUȘOR-DANIEL DAN-voturi"] + np.random.randint(0,20), axis=1)
            df_r2["b"] = df_r2.apply(lambda row: row["d"] + np.random.randint(0,50), axis=1)
        df_r2.to_csv(FILE_PATHS["round2_current"], index=False)
        files_created = True

    if files_created:
        print("Dummy files were created. Please ensure your actual data files are named correctly and in the script's directory, then RE-RUN.")
        return True # Indicate dummy data was created, suggest re-run with actual data
    return False # No dummy data created, proceed with loading actual files


if __name__ == "__main__":
    if create_dummy_files_if_needed():
        # If dummy files were created, it means actual files were missing.
        # The user is prompted to check their files and re-run.
        # No 'exit()' here, allow script to try loading what's now present (dummies or user's files).
        print("-" * 30) # Separator

    print("Attempting to load data...")
    try:
        df_r1_raw = pd.read_csv(FILE_PATHS["round1_complete"])
        df_r2_current_raw = pd.read_csv(FILE_PATHS["round2_current"])
        print("Data loaded successfully.")
    except FileNotFoundError as e:
        print(f"Fatal Error: {e}. One or both CSV files not found. Please ensure they are in the correct location and named as specified in FILE_PATHS.")
        exit()
    except Exception as e:
        print(f"Fatal Error: An error occurred loading CSVs: {e}")
        exit()

    # --- Create the unique precinct ID column ---
    required_id_cols = ['uat_siruta', 'precinct_nr']
    for df, name in [(df_r1_raw, "Round 1"), (df_r2_current_raw, "Round 2")]:
        for col in required_id_cols:
            if col not in df.columns:
                print(f"Fatal Error: Column '{col}' not found in {name} CSV. This column is needed to create a unique precinct ID.")
                exit()
    df_r1_raw[COLUMN_MAPPING["precinct_id"]] = df_r1_raw['uat_siruta'].astype(str) + "_" + df_r1_raw['precinct_nr'].astype(str)
    df_r2_current_raw[COLUMN_MAPPING["precinct_id"]] = df_r2_current_raw['uat_siruta'].astype(str) + "_" + df_r2_current_raw['precinct_nr'].astype(str)

    # --- Prepare DataFrames with only mapped columns and renamed for internal use ---
    def prepare_dataframe(raw_df, type_prefix, mapping):
        df = pd.DataFrame()
        for internal_name_template, original_name in mapping.items():
            if internal_name_template.startswith(type_prefix) or \
               internal_name_template in ["precinct_id", "county"]:
                # Construct the actual internal name (e.g., r1_registered_voters from registered_voters)
                if internal_name_template in ["precinct_id", "county"]:
                    internal_name = internal_name_template
                else:
                    internal_name = internal_name_template # Already full e.g. r1_candidate1_votes

                if original_name in raw_df.columns:
                    df[internal_name] = raw_df[original_name]
                else:
                    print(f"Warning: Column '{original_name}' (mapped to '{internal_name}') not found in {type_prefix.upper()} raw data. Will be NaN.")
                    df[internal_name] = np.nan # Ensure column exists to prevent KeyErrors
        return df

    df_r1 = prepare_dataframe(df_r1_raw, "r1", COLUMN_MAPPING)
    df_r2_current = prepare_dataframe(df_r2_current_raw, "r2", COLUMN_MAPPING)


    # 2. Merge Round 1 and Current Round 2 Data
    # Ensure precinct_id and county from R1 are used as base, R2 data is appended
    df_merged = pd.merge(
        df_r1[['precinct_id', 'county', 'r1_registered_voters', 'r1_ballots_cast', 'r1_valid_votes', 'r1_candidate1_votes', 'r1_candidate2_votes']],
        df_r2_current[['precinct_id', 'county', 'r2_registered_voters', 'r2_ballots_cast', 'r2_valid_votes', 'r2_candidate1_votes', 'r2_candidate2_votes']],
        on="precinct_id",
        how="left",
        suffixes=("_r1_base", "_r2_data") # Suffixes help distinguish if 'county' differs
    )

    # Consolidate county: prefer R1's county name, then R2's if R1's was missing (should not happen if R1 is complete)
    df_merged["county"] = df_merged["county_r1_base"].fillna(df_merged["county_r2_data"])
    df_merged.drop(columns=["county_r1_base", "county_r2_data"], inplace=True, errors='ignore')


    # Consolidate registered voters: prefer R2's if available (more current), else R1's.
    df_merged["reg_voters"] = df_merged["r2_registered_voters"].fillna(df_merged["r1_registered_voters"])

    # Identify reported vs. unreported for Round 2 based on R2 vote columns
    df_merged["r2_reported_status"] = df_merged["r2_ballots_cast"].notna() & df_merged["r2_valid_votes"].notna() & \
                                     df_merged["r2_candidate1_votes"].notna() & df_merged["r2_candidate2_votes"].notna()


    df_reported_r2 = df_merged[df_merged["r2_reported_status"] == True].copy()
    df_unreported_r2 = df_merged[df_merged["r2_reported_status"] == False].copy()

    print(f"\nTotal unique precincts from Round 1: {df_r1['precinct_id'].nunique()}")
    print(f"Precincts reported in Round 2 so far: {df_reported_r2['precinct_id'].nunique()}") # Use nunique for safety
    print(f"Precincts from Round 1 yet to report in Round 2: {df_unreported_r2['precinct_id'].nunique()}")

    if len(df_reported_r2) == 0:
        print("No precincts have fully reported for Round 2 yet (missing key vote data). Cannot make estimations.")
        exit()

    # --- CALCULATIONS (Ensure using correct column names as defined in COLUMN_MAPPING keys) ---
    # 3. Calculate Change Metrics for Reported R2 Precincts
    df_reported_r2.loc[:, "r1_turnout_rate"] = df_reported_r2["r1_ballots_cast"] / df_reported_r2["r1_registered_voters"].replace(0, np.nan)
    df_reported_r2.loc[:, "r2_turnout_rate"] = df_reported_r2["r2_ballots_cast"] / df_reported_r2["reg_voters"].replace(0, np.nan)

    df_reported_r2.loc[:, "turnout_ratio_r2_r1"] = df_reported_r2["r2_turnout_rate"] / df_reported_r2["r1_turnout_rate"].replace(0, np.nan)
    df_reported_r2["turnout_ratio_r2_r1"] = df_reported_r2["turnout_ratio_r2_r1"].fillna(1.0) # If R1 turnout was 0 or NaN, assume ratio of 1

    df_reported_r2.loc[:, "r2_valid_ballot_rate"] = df_reported_r2["r2_valid_votes"] / df_reported_r2["r2_ballots_cast"].replace(0, np.nan)
    mean_valid_ballot_rate_reported = df_reported_r2["r2_valid_ballot_rate"].mean() # Global mean for fallback
    df_reported_r2["r2_valid_ballot_rate"] = df_reported_r2["r2_valid_ballot_rate"].fillna(mean_valid_ballot_rate_reported) # Fill NaNs

    df_reported_r2.loc[:, "r2_combined_c1c2_votes"] = df_reported_r2["r2_candidate1_votes"] + df_reported_r2["r2_candidate2_votes"]
    df_reported_r2.loc[:, "r2_c1_share_of_combined"] = df_reported_r2["r2_candidate1_votes"] / df_reported_r2["r2_combined_c1c2_votes"].replace(0, np.nan)
    df_reported_r2["r2_c1_share_of_combined"] = df_reported_r2["r2_c1_share_of_combined"].fillna(0.5) # If combined votes are 0 or NaN, assume 50/50 split


    # 4. Aggregate these by County from REPORTED R2 data
    # Ensure 'county' column is not all NaN
    if df_reported_r2['county'].isnull().all():
        print("Fatal Error: 'county' column is missing or all NaN in reported R2 data. Cannot stratify.")
        exit()

    county_stats = df_reported_r2.groupby("county").agg(
        avg_county_turnout_ratio_r2_r1=("turnout_ratio_r2_r1", "mean"),
        total_county_r2_c1_votes_reported=("r2_candidate1_votes", "sum"),
        total_county_r2_c2_votes_reported=("r2_candidate2_votes", "sum"),
        total_county_r2_valid_reported=("r2_valid_votes", "sum"),
        total_county_r2_ballots_reported=("r2_ballots_cast", "sum")
    ).reset_index()

    # Calculate robust county-level R2 C1 share
    county_stats["avg_county_c1_share_of_r2_combined"] = \
        county_stats["total_county_r2_c1_votes_reported"] / \
        (county_stats["total_county_r2_c1_votes_reported"] + county_stats["total_county_r2_c2_votes_reported"]).replace(0, np.nan)
    county_stats["avg_county_c1_share_of_r2_combined"] = county_stats["avg_county_c1_share_of_r2_combined"].fillna(0.5) # Fallback

    # Calculate robust county-level R2 valid ballot rate
    county_stats["avg_county_r2_valid_ballot_rate"] = \
        county_stats["total_county_r2_valid_reported"] / county_stats["total_county_r2_ballots_reported"].replace(0, np.nan)
    county_stats["avg_county_r2_valid_ballot_rate"] = county_stats["avg_county_r2_valid_ballot_rate"].fillna(mean_valid_ballot_rate_reported if pd.notnull(mean_valid_ballot_rate_reported) else 0.95) # Fallback, 0.95 is arbitrary


    # Global fallbacks for counties that might not have any R2 reported data yet
    global_avg_turnout_ratio = df_reported_r2["turnout_ratio_r2_r1"].mean()
    if pd.isnull(global_avg_turnout_ratio): global_avg_turnout_ratio = 1.0 # Absolute fallback

    if df_reported_r2["r2_combined_c1c2_votes"].sum() != 0 and pd.notnull(df_reported_r2["r2_combined_c1c2_votes"].sum()):
        global_avg_c1_share = (df_reported_r2["r2_candidate1_votes"].sum() / df_reported_r2["r2_combined_c1c2_votes"].sum())
    else:
        global_avg_c1_share = 0.5
    if pd.isnull(global_avg_c1_share): global_avg_c1_share = 0.5 # Absolute fallback


    county_stats["avg_county_turnout_ratio_r2_r1"] = county_stats["avg_county_turnout_ratio_r2_r1"].fillna(global_avg_turnout_ratio)
    county_stats["avg_county_c1_share_of_r2_combined"] = county_stats["avg_county_c1_share_of_r2_combined"].fillna(global_avg_c1_share)


    # 5. Estimate Votes for UNREPORTED R2 Precincts
    estimated_unreported_c1_votes = 0
    estimated_unreported_c2_votes = 0

    if not df_unreported_r2.empty:
        df_unreported_r2 = pd.merge(df_unreported_r2, county_stats, on="county", how="left", suffixes=("","_county_avg"))

        # Fill NaNs for counties in unreported that didn't have stats from reported (e.g. a county with 0 reported precincts)
        df_unreported_r2["avg_county_turnout_ratio_r2_r1"] = df_unreported_r2["avg_county_turnout_ratio_r2_r1"].fillna(global_avg_turnout_ratio)
        df_unreported_r2["avg_county_c1_share_of_r2_combined"] = df_unreported_r2["avg_county_c1_share_of_r2_combined"].fillna(global_avg_c1_share)
        df_unreported_r2["avg_county_r2_valid_ballot_rate"] = df_unreported_r2["avg_county_r2_valid_ballot_rate"].fillna(mean_valid_ballot_rate_reported if pd.notnull(mean_valid_ballot_rate_reported) else 0.95)


        df_unreported_r2.loc[:, "r1_turnout_rate"] = df_unreported_r2["r1_ballots_cast"] / df_unreported_r2["r1_registered_voters"].replace(0, np.nan)
        df_unreported_r2["r1_turnout_rate"] = df_unreported_r2["r1_turnout_rate"].fillna(0) # If R1 reg voters was 0 or NaN

        df_unreported_r2.loc[:, "est_r2_turnout_rate"] = df_unreported_r2["r1_turnout_rate"] * df_unreported_r2["avg_county_turnout_ratio_r2_r1"]
        df_unreported_r2["est_r2_turnout_rate"] = np.clip(df_unreported_r2["est_r2_turnout_rate"], 0, 1.0) # Cap estimated turnout

        # Use consolidated 'reg_voters' for estimating ballots
        df_unreported_r2.loc[:, "est_r2_ballots"] = df_unreported_r2["est_r2_turnout_rate"] * df_unreported_r2["reg_voters"]
        df_unreported_r2.loc[:, "est_r2_valid_votes"] = (df_unreported_r2["est_r2_ballots"] * df_unreported_r2["avg_county_r2_valid_ballot_rate"]).round().astype(float).astype(pd.Int64Dtype()) # Allow NaN then convert

        df_unreported_r2.loc[:, "est_r2_c1_votes"] = (df_unreported_r2["est_r2_valid_votes"] * df_unreported_r2["avg_county_c1_share_of_r2_combined"]).round().astype(float).astype(pd.Int64Dtype())
        df_unreported_r2.loc[:, "est_r2_c2_votes"] = (df_unreported_r2["est_r2_valid_votes"] * (1 - df_unreported_r2["avg_county_c1_share_of_r2_combined"])).round().astype(float).astype(pd.Int64Dtype())

        estimated_unreported_c1_votes = df_unreported_r2["est_r2_c1_votes"].sum(skipna=True)
        estimated_unreported_c2_votes = df_unreported_r2["est_r2_c2_votes"].sum(skipna=True)


    # 6. Calculate Final Estimated Totals
    total_c1_votes_reported = df_reported_r2["r2_candidate1_votes"].sum(skipna=True) if "r2_candidate1_votes" in df_reported_r2 else 0
    total_c2_votes_reported = df_reported_r2["r2_candidate2_votes"].sum(skipna=True) if "r2_candidate2_votes" in df_reported_r2 else 0

    final_est_c1_total_votes = total_c1_votes_reported + estimated_unreported_c1_votes
    final_est_c2_total_votes = total_c2_votes_reported + estimated_unreported_c2_votes
    final_est_grand_total_votes = final_est_c1_total_votes + final_est_c2_total_votes

    # Get original candidate names for reporting
    original_c1_name = COLUMN_MAPPING.get("r2_candidate1_votes", "Candidate 1")
    original_c2_name = COLUMN_MAPPING.get("r2_candidate2_votes", "Candidate 2")

    # --- START OF VISUALIZATION CODE (NEW CODE) ---
    print("\n--- Visualizations ---")
    if final_est_grand_total_votes > 0 and pd.notnull(final_est_grand_total_votes):
        # Data for plots
        candidate_names_plot = [original_c1_name, original_c2_name] # Use a different variable name to avoid conflict if original_c1_name is used later
        estimated_totals_plot = [final_est_c1_total_votes, final_est_c2_total_votes]
        reported_votes_plot = [total_c1_votes_reported, total_c2_votes_reported]
        estimated_from_unreported_plot = [estimated_unreported_c1_votes, estimated_unreported_c2_votes]

        # Plot 1: Final Estimated Total Votes
        plt.figure(figsize=(8, 6))
        bars = plt.bar(candidate_names_plot, estimated_totals_plot, color=['skyblue', 'lightcoral'])
        plt.title('Final Estimated Total Votes per Candidate')
        plt.ylabel('Total Votes')
        plt.xlabel('Candidate')
        # Add text labels on bars
        for bar_idx, bar_val in enumerate(bars): # Use enumerate to get index for x-position
            yval = bar_val.get_height()
            if pd.notnull(yval):
                 plt.text(bar_idx, yval + 0.01 * max(estimated_totals_plot), f'{yval:.0f}', ha='center', va='bottom')
        plt.xticks(rotation=15, ha="right") # Rotate candidate names if they are long
        plt.tight_layout()
        plt.show()

        # Plot 2: Breakdown of Reported vs. Estimated Votes
        plt.figure(figsize=(10, 7))
        # Bottom bar (Reported)
        plt.bar(candidate_names_plot, reported_votes_plot, color='royalblue', label='Reported Votes')
        # Top bar (Estimated from Unreported) - stacked on top
        plt.bar(candidate_names_plot, estimated_from_unreported_plot, bottom=reported_votes_plot, color='lightgreen', label='Estimated from Unreported')
        plt.title('Vote Breakdown: Reported vs. Estimated from Unreported')
        plt.ylabel('Votes')
        plt.xlabel('Candidate')
        plt.legend()
        # Add text labels for segments
        for i, cand_name in enumerate(candidate_names_plot):
            reported_val = reported_votes_plot[i]
            estimated_val = estimated_from_unreported_plot[i]
            if pd.notnull(reported_val) and reported_val > 0: # Only add label if value is > 0
                plt.text(i, reported_val / 2, f'{reported_val:.0f}', ha='center', va='center', color='white', fontweight='bold')
            if pd.notnull(estimated_val) and estimated_val > 0 :
                 plt.text(i, reported_val + estimated_val / 2, f'{estimated_val:.0f}', ha='center', va='center', color='black')
            if pd.notnull(reported_val) and pd.notnull(estimated_val) and (reported_val + estimated_val > 0):
                 total_val = reported_val + estimated_val
                 plt.text(i, total_val + 0.01 * max(estimated_totals_plot), f'Total: {total_val:.0f}', ha='center', va='bottom')
        plt.xticks(rotation=15, ha="right") # Rotate candidate names
        plt.tight_layout()
        plt.show()

        # Plot 3: Pie Chart of Final Estimated Percentages
        plt.figure(figsize=(8, 8))
        # Filter out candidates with zero or NaN votes for pie chart
        valid_indices = [i for i, vote in enumerate(estimated_totals_plot) if pd.notnull(vote) and vote > 0]
        pie_labels = [candidate_names_plot[i] for i in valid_indices]
        pie_sizes = [estimated_totals_plot[i] for i in valid_indices]
        # Ensure we have distinct colors for the number of slices we actually have
        pie_colors_available = ['skyblue', 'lightcoral', 'lightgreen', 'gold', 'violet', 'orange']
        pie_colors_to_use = pie_colors_available[:len(pie_labels)]


        if pie_sizes: # Only plot if there's data
            plt.pie(pie_sizes, labels=pie_labels, colors=pie_colors_to_use, autopct='%1.1f%%', startangle=90, wedgeprops={'edgecolor': 'black'})
            plt.title('Final Estimated Vote Percentages')
            plt.axis('equal')  # Equal aspect ratio ensures that pie is drawn as a circle.
            plt.tight_layout()
            plt.show()
        else:
            print("Not enough data for pie chart (e.g., all estimated votes are zero or NaN).")

    else:
        print("Visualizations cannot be generated as grand total is zero, NaN or insufficient data.")
    # --- END OF VISUALIZATION CODE ---


    print("\n--- Final Estimated Results ---") # This is the original line, visualizations are added BEFORE it
    if final_est_grand_total_votes > 0 and pd.notnull(final_est_grand_total_votes) :
        c1_percentage = (final_est_c1_total_votes / final_est_grand_total_votes * 100) if pd.notnull(final_est_c1_total_votes) else 0
        c2_percentage = (final_est_c2_total_votes / final_est_grand_total_votes * 100) if pd.notnull(final_est_c2_total_votes) else 0
        print(f"Estimated Total Votes for {original_c1_name}: {final_est_c1_total_votes:.0f} ({c1_percentage:.2f}%)")
        print(f"Estimated Total Votes for {original_c2_name}: {final_est_c2_total_votes:.0f} ({c2_percentage:.2f}%)")
        print(f"Grand Total Estimated Valid Votes: {final_est_grand_total_votes:.0f}")
    else:
        print("No votes reported or estimated sufficiently to calculate percentages, or grand total is zero/NaN.")

    print("\n--- Breakdown ---")
    print(f"{original_c1_name} - Reported: {total_c1_votes_reported:.0f}, Estimated from Unreported: {estimated_unreported_c1_votes:.0f}")
    print(f"{original_c2_name} - Reported: {total_c2_votes_reported:.0f}, Estimated from Unreported: {estimated_unreported_c2_votes:.0f}")

    # For debugging, you can save intermediate dataframes:
    # df_reported_r2.to_csv("debug_reported_r2.csv", index=False)
    # if not df_unreported_r2.empty:
    #     df_unreported_r2.to_csv("debug_unreported_r2_estimated.csv", index=False)
    # county_stats.to_csv("debug_county_stats.csv", index=False)
    # df_merged.to_csv("debug_merged_final.csv", index=False)