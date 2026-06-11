import streamlit as st
import pandas as pd
import tempfile
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from main import save_to_excel

# Project root path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from parser.file_reader import extract_text
from parser.extractor import extract_data
from summary import generate_summary


# =====================================
# TITLE
# =====================================

st.title("Resume Parser Tool")


# =====================================
# STEP 1 : UPLOAD RESUMES
# =====================================

st.header("Step 1 : Generate Master Data")

uploaded_files = st.file_uploader(
    "Upload Resume Files",
    type=["pdf", "docx"],
    accept_multiple_files=True
)


# =====================================
# GENERATE MASTER DATA
# =====================================

if st.button("Generate Master Data"):

    if not uploaded_files:

        st.error("Please upload resume files")

    else:

        all_data = []

        progress = st.progress(0)

        status = st.empty()

        total_files = len(uploaded_files)

        for index, uploaded_file in enumerate(uploaded_files):

            try:

                status.text(
                    f"Processing {uploaded_file.name}"
                )

                # Save temporary file

                temp_path = os.path.join(
                    tempfile.gettempdir(),
                    uploaded_file.name
                )

                with open(temp_path, "wb") as f:

                    f.write(uploaded_file.read())

                # Extract text

                text = extract_text(temp_path)

                if not text:
                    continue

                # Extract data

                data = extract_data(
                    text,
                    temp_path
                )

                all_data.append(data)

                # Update progress

                progress.progress(
                    (index + 1) / total_files
                )

            except Exception as e:

                st.error(
                    f"Error processing {uploaded_file.name}"
                )

                st.error(str(e))

        # =====================================
        # DISPLAY RESULTS
        # =====================================

        if all_data:

            df = pd.DataFrame(all_data)

            st.success(
                "Master Data Generated Successfully"
            )

            st.dataframe(df)

            output_file = "resumes_master_data.xlsx"

            save_to_excel(
                all_data,
                output_file
            )

            # Download Button

            with open(output_file, "rb") as f:

                st.download_button(

                    label="Download Master Excel",

                    data=f,

                    file_name="resumes_master_data.xlsx",

                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

        else:

            st.error(
                "No data extracted from resumes"
            )


# =====================================
# STEP 2 : SUMMARY
# =====================================

st.header("Step 2 : Generate Summary Sheet")

master_file = st.file_uploader(
    "Upload Master Excel File",
    type=["xlsx"]
)

if st.button("Generate Summary Sheet"):

    if not master_file:

        st.error(
            "Please upload master Excel file"
        )

    else:

        try:

            temp_master = os.path.join(
                tempfile.gettempdir(),
                master_file.name
            )

            with open(temp_master, "wb") as f:

                f.write(master_file.read())

            generate_summary(temp_master)

            st.success(
                "Summary Sheet Generated Successfully"
            )

            # DOWNLOAD UPDATED FILE

            with open(temp_master, "rb") as f:

                st.download_button(

                    label="Download Updated Master File",

                    data=f,

                    file_name="resumes_master_with_summary.xlsx",

                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                )

        except Exception as e:

            st.error(str(e))