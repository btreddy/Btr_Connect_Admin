import streamlit as st
import pandas as pd
import gspread
from oauth2client.service_account import ServiceAccountCredentials

# -- SETUP --
st.set_page_config(page_title="BTR Connect Admin", page_icon="📊", layout="wide")
st.title("🎯 BTR Connect Command Center")

# Authenticate with Google Sheets
scope = ["https://spreadsheets.google.com/feeds", "https://www.googleapis.com/auth/drive"]

try:
    # 1. Check if running on Streamlit Cloud (uses secrets)
    if "gcp_service_account" in st.secrets:
        creds_dict = dict(st.secrets["gcp_service_account"])
        # Fix private key formatting for Streamlit Cloud
        creds_dict["private_key"] = creds_dict["private_key"].replace("\\n", "\n")
        creds = ServiceAccountCredentials.from_json_keyfile_dict(creds_dict, scope)
    
    # 2. Fallback for local testing on your PC
    else:
        creds = ServiceAccountCredentials.from_json_keyfile_name("credentials.json", scope)
        
    client = gspread.authorize(creds)
    
    # REPLACE THIS WITH YOUR GOOGLE SHEET URL (Same one you used locally)
    SHEET_URL = "https://docs.google.com/spreadsheets/d/YOUR_SHEET_ID_HERE/edit"
    sheet = client.open_by_url(SHEET_URL)
    
except Exception as e:
    st.error(f"Failed to connect to Google Sheets. Error: {e}")
    st.stop()

# -- DASHBOARD UI --
st.sidebar.header("Navigation")
page = st.sidebar.radio("Go to", ["RSVP Management", "Manage Agenda", "Manage Speakers", "Settings"])
# ... (The rest of your code stays exactly the same)

if page == "RSVP Management":
    st.header("📋 RSVP List")
    st.write("Accept, reject, or download attendee data.")
    
    # Fetch RSVPs
    rsvp_sheet = sheet.worksheet("RSVPs")
    data = rsvp_sheet.get_all_records()
    
    if not data:
        st.info("No RSVPs yet.")
    else:
        df = pd.DataFrame(data)
        
        # Interactive Data Editor
        edited_df = st.data_editor(
            df,
            column_config={
                "Status": st.column_config.SelectboxColumn(
                    "Status",
                    options=["Pending", "Approved", "Rejected"],
                    required=True,
                )
            },
            hide_index=True,
            use_container_width=True
        )
        
        col1, col2 = st.columns(2)
        with col1:
            if st.button("💾 Save Changes to Google Sheets"):
                # Push updates back to Google Sheets
                rsvp_sheet.update([edited_df.columns.values.tolist()] + edited_df.values.tolist())
                st.success("Statuses updated successfully!")
                st.rerun()
        with col2:
            st.download_button(
                label="📥 Download CSV",
                data=edited_df.to_csv(index=False).encode('utf-8'),
                file_name='btr_rsvps.csv',
                mime='text/csv',
            )

elif page == "Manage Agenda":
    st.header("🗓️ Manage Agenda")
    agenda_sheet = sheet.worksheet("Agenda")
    agenda_data = agenda_sheet.get_all_records()
    df_agenda = pd.DataFrame(agenda_data)
    edited_agenda = st.data_editor(df_agenda, num_rows="dynamic", use_container_width=True)
    if st.button("💾 Save Agenda"):
        agenda_sheet.update([edited_agenda.columns.values.tolist()] + edited_agenda.fillna('').values.tolist())
        st.success("Agenda updated!")
        st.rerun()

elif page == "Manage Speakers":
    st.header("🎤 Manage Speakers")
    speaker_sheet = sheet.worksheet("Speakers")
    speaker_data = speaker_sheet.get_all_records()
    df_speakers = pd.DataFrame(speaker_data)
    edited_speakers = st.data_editor(df_speakers, num_rows="dynamic", use_container_width=True)
    if st.button("💾 Save Speakers"):
        speaker_sheet.update([edited_speakers.columns.values.tolist()] + edited_speakers.fillna('').values.tolist())
        st.success("Speakers updated!")
        st.rerun()

elif page == "Settings":
    st.header("⚙️ Event Settings")
    config_sheet = sheet.worksheet("Config")
    config_data = config_sheet.get_all_records()
    df_config = pd.DataFrame(config_data)
    edited_config = st.data_editor(df_config, use_container_width=True)
    if st.button("💾 Save Settings"):
        config_sheet.update([edited_config.columns.values.tolist()] + edited_config.values.tolist())
        st.success("Settings updated!")
        st.rerun()