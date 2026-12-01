import json

def create_mock_hcp_data():
    hcp_profile = {
        "hcp_id": "DR-77492",
        "name": "Dr. Sarah Lin",
        "specialty": "Cardiology",
        "clinic_location": "Mercy General Hospital",
        "recent_publication": "Impact of novel beta-blockers on resting heart rate in high-stress environments (Published Oct 2026)",
        "messy_crm_notes": "Met with Dr Lin tues. she was rushed. mentioned current meds causing fatigue in elderly pts. asked about our new formulation but got paged before I could answer. hates small talk. wants data on half-life.",
        "target_product": "CardioMax XR (Extended Release)"
    }
    
    with open("hcp_data.json", "w") as f:
        json.dump(hcp_profile, f, indent=4)
        
    print("✅ hcp_data.json created successfully.")

if __name__ == "__main__":
    create_mock_hcp_data()