"""The facts of the kidney referral (UC08A), stated once.

Source: use-cases/UC08-kidney-oral-evaluation/UC08A-Kidney-Transplant-Oral-Evaluation.md
All people are synthetic. Object identifiers under 2.999 are the registered example range.
"""
OID = "2.999.360.8"
KIDNEY = {
    "name": "The Kidney and Hypertension Center", "oid": OID + ".1", "npi": "2900000219",
    "street": "4805 Montgomery Road #156", "city": "Cincinnati", "state": "OH", "zip": "45212",
    "phone": "513-555-0140", "direct": "referrals@direct.khc.example.org",
    "practice": ("394589003", "Nephrology"),
}
DENTAL = {
    "name": "Northside Health Center", "oid": OID + ".2", "npi": "2900000227",
    "street": "3917 Spring Grove Avenue", "city": "Cincinnati", "state": "OH", "zip": "45223",
    "phone": "513-555-0150", "direct": "referrals@direct.northside-health.example.org",
    "practice": ("394812008", "Dental medicine specialties"),
}
KIDNEY_MRN_OID, DENTAL_MRN_OID = OID + ".1.1", OID + ".2.1"
REFERRAL_OID, APPOINTMENT_OID = OID + ".1.2", OID + ".2.2"
REFERRAL_ID = "REF-2027-008"
VOSS = {"npi": "2100000241", "given": "Helen", "family": "Voss", "suffix": "MD",
        "taxonomy": ("207RN0300X", "Nephrology"), "org": KIDNEY}
OKAFOR = {"npi": "2100000258", "given": "Samuel", "family": "Okafor", "suffix": "DDS",
          "taxonomy": ("1223G0001X", "General Practice Dentistry"), "org": DENTAL}
PATIENT = {"given": "Angela", "family": "Brooks", "birth": "19680912", "sex": "F",
           "street": "2714 Hackberry Street", "city": "Cincinnati", "state": "OH", "zip": "45206",
           "phone": "513-555-0142", "kidney_mrn": "KHC-0061142", "dental_mrn": "NS-0048821"}
# Race and ethnicity: asked, declined to answer. HL7's word for that is ASKU. Only the kidney practice asked.
BACKGROUND = "ASKU"
MEMBER_ID = "H12345678"

REQUEST = ("Oral evaluation before kidney transplant. Please examine, treat any oral infection, "
           "and report your findings and treatment through this referral.")
# name, SNOMED CT code and display (None where no exact code was verified), ICD-10-CM, onset
PROBLEMS = [
    ("End-stage renal disease", ("433146000", "Chronic kidney disease stage 5"), "N18.6", None),
    ("Dependence on renal dialysis", ("105502003", "Dependence on renal dialysis"), "Z99.2", "202512"),
    ("Type 2 diabetes with diabetic chronic kidney disease",
     ("771000119108", "Chronic kidney disease due to type 2 diabetes mellitus"), "E11.22", None),
    ("Hypertensive chronic kidney disease, stage 5 or end-stage renal disease", None, "I12.0", None),
    ("Long-term insulin use", ("710815001", "Long-term current use of insulin"), "Z79.4", None),
]
# name, RxNorm code and name, note. The narrative gives no doses, so none are stated. C-CDA's list of
# medication codes has no plain ingredients; "drug plus form group" is the least specific kind it accepts.
MEDICATIONS = [
    ("Insulin glargine", ("1157459", "insulin glargine Injectable Product"), ""),
    ("Amlodipine", ("1152291", "amlodipine Oral Product"), ""),
    ("Carvedilol", ("1160589", "carvedilol Oral Product"), ""),
    ("Aspirin", ("1154069", "aspirin Oral Product"), "low dose, daily, over the counter"),
    ("Clopidogrel", ("1163766", "clopidogrel Oral Product"), "Plavix"),
    ("Atorvastatin", ("1158284", "atorvastatin Oral Product"), ""),
    ("Sevelamer carbonate", ("1159078", "sevelamer Oral Product"), ""),
    ("Cinacalcet", ("1163139", "cinacalcet Oral Product"), ""),
    ("Heparin", ("1856274", "heparin Injectable Product"), "during dialysis only"),
    ("Epoetin alfa", ("1163895", "epoetin alfa Injectable Product"), "at dialysis"),
]
ALLERGY = "No known drug allergies"
HISTORY = ("Ms. Brooks is a 58-year-old woman with end-stage renal disease from type 2 diabetes. She has been on "
           "hemodialysis for 14 months. We plan to refer her for a kidney transplant. "
           "She reports no dental care in more than three years.")
PRECAUTIONS = [
    "Dialysis access is a left forearm fistula. No blood pressure cuff or IV on the left arm.",
    "She takes clopidogrel and low-dose aspirin. Please contact our office about bleeding risk before any extraction.",
]
# payer, plan, kind, payer number and its HL7 v2 type (NIIP: national insurance payer number, XX: organization identifier)
COVERAGE = [("Humana", "Humana Medicare Advantage", "Medical", ("HUMANA", "XX")),
            ("Humana Dental", "Supplemental dental benefit", "Dental", ("73288", "NIIP"))]
PAYER_NUMBER_OID = OID + ".3"
COVERED_FROM, COVERED_TO = "20270101", "20271231"
SEEN_BY = "20270216"  # assumption: two weeks after the referral. 360X states urgency as a date, never as a word

FINDINGS = [
    "Generalized periodontitis, Stage II, Grade B. Probing depths 4 to 5 mm, generalized bleeding, horizontal bone loss.",
    "Tooth #19: periapical abscess. The tooth cannot be restored.",
    "Tooth #3: retained roots.",
]
EXAM = "28 teeth present. Third molars previously removed. Radiographs taken. Universal tooth numbering."
PLAN = [
    "Active oral infection is present and needs treatment before transplant.",
    "Extract tooth #19 and remove the retained roots at tooth #3.",
    "Scaling and root planing in all four quadrants.",
    "Re-evaluate after healing. We will send the final report then.",
]
QUESTIONS = [
    "On which days does Ms. Brooks have dialysis?",
    "Please send her recent laboratory results.",
    "What do you advise about clopidogrel and aspirin before the extractions?",
]
TREATMENT = [
    ("20270211", "Extraction of tooth #19."),
    ("20270211", "Removal of retained roots at tooth #3."),
    ("20270216", "Scaling and root planing, right side."),
    ("20270218", "Scaling and root planing, left side."),
]
OUTCOME = [
    "Treatment is complete. Extraction sites are healed. No active oral infection was found on 16 March 2027.",
    "Periodontal maintenance is recommended every three months.",
]
