"""
care_validator.checklist
~~~~~~~~~~~~~~~~~~~~~~~~
The 13 CARE 2013 checklist items with descriptions and sub-elements.

Reference:
    Gagnier JJ, Kienle G, Altman DG, et al.
    The CARE Guidelines: Consensus-based Clinical Case Report Guideline Development.
    J Clin Epidemiol. 2014;67(1):46-51. doi:10.1016/j.jclinepi.2013.08.003
"""

from __future__ import annotations
from dataclasses import dataclass, field


@dataclass(frozen=True)
class CAREItem:
    """One item from the CARE checklist."""
    number: int
    section: str
    description: str
    keywords: list[str]       # words/phrases that suggest this section is present
    subitems: list[str]       # specific sub-elements to look for
    required: bool = True     # some items are optional (e.g. patient perspective)


# Official CARE 2013 checklist — 13 items
CARE_CHECKLIST: list[CAREItem] = [
    CAREItem(
        number=1,
        section="Title",
        description="The words 'case report' should appear in the title, along with the most important aspects of the case (diagnosis, intervention, or outcome).",
        keywords=["case report", "case presentation", "a case of", "rare case", "novel case",
                  "unusual presentation", "unusual case"],
        subitems=[
            "Title includes 'case report' or similar",
            "Title mentions the diagnosis or condition",
            "Title reflects the clinical significance",
        ],
    ),
    CAREItem(
        number=2,
        section="Keywords",
        description="2–5 keywords that identify the diagnoses, interventions, and outcomes relevant to the case.",
        keywords=["keywords:", "key words:", "mesh terms:", "index terms:"],
        subitems=[
            "Keywords section present",
            "Relevant diagnostic terms included",
            "Intervention/treatment keywords present",
        ],
    ),
    CAREItem(
        number=3,
        section="Abstract",
        description="Structured abstract: introduction, case presentation, and conclusion/discussion.",
        keywords=["abstract", "introduction", "background", "case presentation",
                  "conclusion", "summary"],
        subitems=[
            "Abstract is present",
            "Introduction/background component",
            "Case presentation component",
            "Conclusion or clinical message",
        ],
    ),
    CAREItem(
        number=4,
        section="Introduction",
        description="Background/context: What does this case add? Cite relevant medical literature.",
        keywords=["introduction", "background", "previously reported", "literature",
                  "rare", "incidence", "prevalence", "first reported", "limited reports"],
        subitems=[
            "Clinical context or background provided",
            "Reason for reporting stated (rarity, novelty, lesson)",
            "Relevant literature cited",
        ],
    ),
    CAREItem(
        number=5,
        section="Patient Information",
        description="Demographic information (age, sex), main concerns/symptoms, medical, family, and psychosocial history.",
        keywords=["year-old", "years old", "male", "female", "man", "woman", "boy", "girl",
                  "patient", "presented", "history", "complaint", "symptoms", "denies",
                  "family history", "social history", "past medical history", "pmh",
                  "occupation", "smoking", "alcohol"],
        subitems=[
            "Patient age reported",
            "Patient sex/gender reported",
            "Chief complaint or presenting symptoms described",
            "Relevant past medical history",
            "Family or social history (if relevant)",
        ],
    ),
    CAREItem(
        number=6,
        section="Clinical Findings",
        description="Description of physical examination, vital signs, and relevant clinical findings.",
        keywords=["examination", "physical exam", "vital signs", "blood pressure", "temperature",
                  "heart rate", "respiratory rate", "on examination", "auscultation",
                  "palpation", "inspection", "percussion", "findings", "signs"],
        subitems=[
            "Vital signs reported",
            "Physical examination findings described",
            "Key positive and negative findings noted",
        ],
    ),
    CAREItem(
        number=7,
        section="Timeline",
        description="Chronological depiction of key events: date/time of onset, presentation, interventions, and outcomes.",
        keywords=["timeline", "chronological", "day 1", "day one", "week 1", "month",
                  "initially", "subsequently", "following", "two weeks", "three months",
                  "upon admission", "at presentation", "discharge", "follow-up",
                  "postoperative", "post-op", "hours later", "days later"],
        subitems=[
            "Sequence of clinical events documented",
            "Dates or timeframes provided",
            "Timeline of interventions and responses",
        ],
    ),
    CAREItem(
        number=8,
        section="Diagnostic Assessment",
        description="Diagnostic methods: tests, imaging, pathology, challenges, and differential diagnosis.",
        keywords=["diagnosis", "laboratory", "labs", "blood test", "biopsy", "histology",
                  "imaging", "ct scan", "mri", "ultrasound", "x-ray", "echocardiogram",
                  "differential diagnosis", "differential", "cultures", "pathology",
                  "immunohistochemistry", "pcr", "serology", "complete blood count",
                  "chest x-ray", "ecg", "ekg"],
        subitems=[
            "Investigations/tests ordered described",
            "Results of key investigations reported",
            "Differential diagnosis considered",
            "Final diagnosis stated",
        ],
    ),
    CAREItem(
        number=9,
        section="Therapeutic Intervention",
        description="Types of intervention, dosages, duration, and any changes in management.",
        keywords=["treatment", "therapy", "management", "administered", "prescribed",
                  "dose", "dosage", "mg", "surgery", "procedure", "operation",
                  "antibiotic", "antifungal", "antiviral", "chemotherapy",
                  "started on", "initiated", "intervention"],
        subitems=[
            "Treatment type described (pharmacological, surgical, etc.)",
            "Drug names, doses, durations reported",
            "Rationale for chosen treatment",
            "Changes in management described if applicable",
        ],
    ),
    CAREItem(
        number=10,
        section="Follow-up and Outcomes",
        description="Clinician- and patient-assessed outcomes, and any adverse events.",
        keywords=["follow-up", "follow up", "outcome", "recovery", "discharged",
                  "resolved", "improved", "deteriorated", "complication", "adverse",
                  "side effect", "relapse", "remission", "surveillance", "monitoring",
                  "at 3 months", "at 6 months", "stable"],
        subitems=[
            "Patient outcomes reported",
            "Follow-up duration stated",
            "Adverse events or complications noted",
            "Long-term outcome or prognosis discussed",
        ],
    ),
    CAREItem(
        number=11,
        section="Discussion",
        description="Strengths and limitations, discussion of relevant literature, and rationale for conclusions.",
        keywords=["discussion", "literature", "previously reported", "our case",
                  "similar cases", "limitation", "strength", "we report", "to our knowledge",
                  "in conclusion", "consistent with", "in contrast"],
        subitems=[
            "Main findings summarised",
            "Comparison with existing literature",
            "Strengths of this case report",
            "Limitations acknowledged",
        ],
    ),
    CAREItem(
        number=12,
        section="Patient Perspective",
        description="The patient's perspective on the treatments received (where appropriate).",
        keywords=["patient perspective", "patient reported", "patient stated",
                  "patient felt", "quality of life", "patient's view", "patient experience",
                  "subjective", "from the patient's"],
        subitems=[
            "Patient's own account or perspective included",
        ],
        required=False,   # Optional item
    ),
    CAREItem(
        number=13,
        section="Informed Consent",
        description="Consent: was informed consent obtained from the patient for publication?",
        keywords=["informed consent", "consent", "patient consent", "written consent",
                  "agreed to publish", "ethics", "irb", "institutional review",
                  "waiver", "consent obtained", "patient agreed"],
        subitems=[
            "Informed consent statement present",
            "Patient consented to publication",
        ],
    ),
]
