import pandas as pd

# INPUT_FILE = r"C:\Users\vtalari\Documents\resume_parser\data\resumes_master_data.xlsx"


def create_summary(df):
    df["skills"] = df["skills"].fillna("Unknown")
    df["status"] = df["status"].fillna("Unknown")
    #df["comments"] = df.get("comments", "").fillna("")

    # Normalize
    df["status"] = df["status"].str.strip()
    if "comments" in df.columns:
        df["comments"] = df["comments"].fillna("")
    else:
        df["comments"] = ""

    summary = df.groupby("skills").agg(
        Total_Profiles=("skills", "count"),
        Selected=("status", lambda x: (x == "Selected").sum()),
        Rejected=("status", lambda x: (x == "Rejected").sum()),
        InProgress=("status", lambda x: (x == "InProgress").sum()),
        Hold=("status", lambda x: (x == "Hold").sum()),
        Comments_Count=("comments", lambda x: x.astype(str).str.strip().ne("").sum()),
        All_Comments=("comments", lambda x: ", ".join(
            x[x.astype(str).str.strip() != ""].astype(str)
        ) if any(x.astype(str).str.strip() != "") else "")
    ).reset_index()

    summary.rename(columns={"skills": "Category"}, inplace=True)

    return summary

from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE


def clean_illegal_chars(value):

    if isinstance(value, str):

        return ILLEGAL_CHARACTERS_RE.sub("", value)

    return value

def generate_summary(file_path):
    df = pd.read_excel(file_path, sheet_name="master data")

    summary_df = create_summary(df)
    summary_df = summary_df.apply(
    lambda column: column.map(clean_illegal_chars)
)

    with pd.ExcelWriter(file_path, engine="openpyxl", mode="a", if_sheet_exists="replace") as writer:
        summary_df.to_excel(writer, sheet_name="Summary", index=False)

    print("Summary sheet added successfully!")


# if __name__ == "__main__":
#     generate_summary(INPUT_FILE)