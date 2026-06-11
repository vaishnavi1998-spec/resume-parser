import pandas as pd
# import total

from parser.file_reader import extract_text
from parser.extractor import extract_data, extract_location
from parser.utilis import get_all_files
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
# from config import INPUT_FOLDER, OUTPUT_FILE
from openpyxl.styles import Alignment


def process_resumes(input_folder):

    files = get_all_files(input_folder)

    all_data = []

    for file in files:

        print(f"Processing: {file}")

        text = extract_text(file)

        if not text:
            continue

        data = extract_data(text, file)

        all_data.append(data)

    return all_data

def clean_illegal_chars(value):

    if isinstance(value, str):

        return ILLEGAL_CHARACTERS_RE.sub("", value)

    return value




def save_to_excel(data, output_file):

    df = pd.DataFrame(data)

    # Convert expertise list to string
    if "Expertise" in df.columns:

        df["Expertise"] = df["Expertise"].apply(
            lambda x: ", ".join(x)
            if isinstance(x, list)
            else str(x)
        )

    # Add Serial Number
    df.insert(0, "S.No", range(1, len(df) + 1))

    required_columns = [
        "S.No",
        "Name",
        "Email",
        "Phone",
        "Location",
        "Experience",
        "Expertise",
        "Resume_Path",
        "status",
        "skills"
    ]

    # Ensure all columns exist
    for col in required_columns:

        if col not in df.columns:
            df[col] = ""

    # Reorder columns
    df = df[required_columns]

    # Clean illegal characters
    # Clean illegal characters
    df = df.apply(
        lambda column: column.map(clean_illegal_chars)
    )

    with pd.ExcelWriter(
        output_file,
        engine="openpyxl"
    ) as writer:

        df.to_excel(
            writer,
            sheet_name="master data",
            index=False
        )

        worksheet = writer.sheets["master data"]

        # Set column widths
        column_widths = {
            "A": 8,
            "B": 25,
            "C": 35,
            "D": 20,
            "E": 25,
            "F": 15,
            "G": 60,
            "H": 80,
            "I": 15,
            "J": 40
        }

        for col, width in column_widths.items():

            worksheet.column_dimensions[col].width = width

        # Wrap text and align top
        for row in worksheet.iter_rows():

            for cell in row:

                cell.alignment = Alignment(
                    wrap_text=True,
                    vertical="top"
                )

        # Auto row height
        for row in worksheet.iter_rows():

            max_length = 0

            row_num = row[0].row

            for cell in row:

                if cell.value:

                    max_length = max(
                        max_length,
                        len(str(cell.value))
                    )

            worksheet.row_dimensions[row_num].height = min(
                max(20, max_length * 0.3),
                100
            )

    print(f"Excel saved at: {output_file}")


# if __name__ == "__main__":
#     data = process_resumes()
#
#     print("Total processed:", len(data))
#
#     if data:
#         save_to_excel(data)
#     else:
#         print("No data extracted. Excel not created.")
