# import streamlit as st
# import pandas as pd
# import io
# from main import process_business_cards  # import from main.py

# st.set_page_config(page_title="📇 Business Card Reader", layout="wide")

# st.title("📇 Business Card Reader")

# uploaded_files = st.file_uploader(
#     "Upload one or more business card images",
#     accept_multiple_files="directory",
#     type=["png", "jpg", "jpeg"]
# )

# csv_name = st.text_input("Enter a name for the output CSV", value=".csv")

# if uploaded_files:
#     st.write(f"{len(uploaded_files)} files uploaded")

#     # Process uploaded images using main.py
#     results = process_business_cards(uploaded_files)

#     # Convert results to dataframe
#     df = pd.DataFrame(results)

#     st.subheader("Extracted Details")
#     st.dataframe(df)

#     # Allow CSV download
#     csv_buffer = io.StringIO()
#     df.to_csv(csv_buffer, index=False)

#     st.download_button(
#         label="📥 Download CSV",
#         data=csv_buffer.getvalue(),
#         file_name=csv_name,
#         mime="text/csv"
#     )

#     if st.button("Clear"):
#         st.session_state.file_uploader = None
#         st.rerun()

import streamlit as st
import pandas as pd
import time
from main import process_business_cards  # <-- import your function

st.title("Business Card Reader")

# Initialize session state
if "results" not in st.session_state:
    st.session_state["results"] = []

uploaded_files = st.file_uploader(
    "Upload business card images", 
    accept_multiple_files="directory", 
    type=["png", "jpg", "jpeg"]
)

csv_name = st.text_input("Enter a name for the output CSV", value="cards.csv")

if uploaded_files and st.button("Start Processing"):
    st.session_state["results"] = []  # reset results each run
    
    progress = st.progress(0)
    total = len(uploaded_files)

    for i, img_file in enumerate(uploaded_files, start=1):
        try:
            # process one card at a time
            result = process_business_cards([img_file])[0]
            st.session_state["results"].append(result)

            # show new result immediately
            st.write(f"✅ Processed: {img_file.name}")
            st.dataframe(pd.DataFrame(st.session_state["results"]))

        except Exception as e:
            st.error(f"❌ Error processing {img_file.name}: {e}")
            continue

        # update progress bar
        progress.progress(i / total)

        # small delay to reduce rate-limit errors
        time.sleep(1.5)

# If we have results, allow download
if st.session_state["results"]:
    df = pd.DataFrame(st.session_state["results"])
    csv_data = df.to_csv(index=False).encode("utf-8")

    st.download_button(
        "📥 Download CSV",
        data=csv_data,
        file_name=csv_name,
        mime="text/csv"
    )

    # Clear button
    if st.button("Clear Results"):
        st.session_state["results"] = []
        st.success("Results cleared. Ready for new upload!")
