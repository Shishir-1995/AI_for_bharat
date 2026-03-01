# Clinical Documentation Assistant - UI Wireframes

## Overview
This document contains wireframes for the Clinical Documentation Assistant web interface.

---

## 1. Landing Page / Dashboard

```
┌─────────────────────────────────────────────────────────────────────────┐
│  🏥 Clinical Documentation Assistant                    [User: Dr. Smith]│
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ⚠️  IMPORTANT NOTICE                                                    │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ This system is designed ONLY for synthetic or de-identified     │   │
│  │ clinical data. Do NOT use with real patient information.        │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  ┌───────────────────┐  ┌───────────────────┐  ┌───────────────────┐  │
│  │   📝 Summarize    │  │   🔍 Extract      │  │   📚 Patient      │  │
│  │   Clinical Notes  │  │   Terminology     │  │   Education       │  │
│  │                   │  │                   │  │                   │  │
│  │   Generate concise│  │   Map medical     │  │   Create patient- │  │
│  │   summaries while │  │   terms to ICD-10 │  │   friendly        │  │
│  │   preserving      │  │   and SNOMED CT   │  │   materials       │  │
│  │   critical info   │  │                   │  │                   │  │
│  │                   │  │                   │  │                   │  │
│  │   [Start →]       │  │   [Start →]       │  │   [Start →]       │  │
│  └───────────────────┘  └───────────────────┘  └───────────────────┘  │
│                                                                           │
│  Recent Activity                                                          │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ • Summary generated - 2 minutes ago                              │   │
│  │ • Terminology extracted - 15 minutes ago                         │   │
│  │ • Patient education created - 1 hour ago                         │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  System Status: ✅ All systems operational                               │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 2. Clinical Note Input Page

```
┌─────────────────────────────────────────────────────────────────────────┐
│  🏥 Clinical Documentation Assistant          [← Back]  [User: Dr. Smith]│
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  Process Clinical Note                                                    │
│                                                                           │
│  ⚠️  Reminder: Use only synthetic or de-identified data                  │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Clinical Note Input                                              │   │
│  │ ┌─────────────────────────────────────────────────────────────┐ │   │
│  │ │ Patient ID: SYNTH-12345                                      │ │   │
│  │ │                                                               │ │   │
│  │ │ Chief Complaint: Hypertension follow-up                      │ │   │
│  │ │                                                               │ │   │
│  │ │ History: 58-year-old synthetic patient with history of...   │ │   │
│  │ │                                                               │ │   │
│  │ │                                                               │ │   │
│  │ │                                                               │ │   │
│  │ │                                                               │ │   │
│  │ │                                                               │ │   │
│  │ └─────────────────────────────────────────────────────────────┘ │   │
│  │                                                    0 / 5000 words │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  Processing Options                                                       │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ ☑ Generate Summary                                               │   │
│  │ ☑ Extract Medical Terminology                                    │   │
│  │ ☐ Generate Patient Education Material                            │   │
│  │   └─ Topic: [________________]                                   │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  [📋 Paste from Clipboard]  [📁 Upload File]  [🔍 Validate & Process]   │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 3. Privacy Validation Screen

```
┌─────────────────────────────────────────────────────────────────────────┐
│  🏥 Clinical Documentation Assistant                    [User: Dr. Smith]│
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  Privacy Validation                                                       │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │  🔍 Scanning for patient identifiers...                          │   │
│  │                                                                   │   │
│  │  [████████████████████████████████████████] 100%                 │   │
│  │                                                                   │   │
│  │  ✅ Validation Complete                                          │   │
│  │                                                                   │   │
│  │  Status: PASSED                                                   │   │
│  │  Risk Level: NONE                                                 │   │
│  │  Identifiers Detected: 0                                          │   │
│  │                                                                   │   │
│  │  ✓ No real patient identifiers found                             │   │
│  │  ✓ Safe to process                                               │   │
│  │                                                                   │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  [Continue to Processing →]                                              │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 4. Privacy Validation Failed Screen

```
┌─────────────────────────────────────────────────────────────────────────┐
│  🏥 Clinical Documentation Assistant                    [User: Dr. Smith]│
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  Privacy Validation                                                       │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │  ❌ Validation Failed                                            │   │
│  │                                                                   │   │
│  │  Status: REJECTED                                                 │   │
│  │  Risk Level: HIGH                                                 │   │
│  │  Identifiers Detected: 7                                          │   │
│  │                                                                   │   │
│  │  ⚠️  Real patient identifiers detected:                          │   │
│  │                                                                   │   │
│  │  • Name: Dr. John Smith                                           │   │
│  │  • SSN: 123-45-6789                                               │   │
│  │  • MRN: 98765432                                                  │   │
│  │  • DOB: 03/15/1968                                                │   │
│  │  • Phone: 555-123-4567                                            │   │
│  │  • 2 additional identifiers                                       │   │
│  │                                                                   │   │
│  │  ⛔ This system only processes synthetic data.                   │   │
│  │     Processing cannot continue.                                   │   │
│  │                                                                   │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  [← Back to Input]  [📖 Learn More About Privacy]                       │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 5. Processing Results Page

```
┌─────────────────────────────────────────────────────────────────────────┐
│  🏥 Clinical Documentation Assistant          [← Back]  [User: Dr. Smith]│
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  Processing Results                                                       │
│  Request ID: a1b2c3d4-e5f6-7890-abcd-ef1234567890                       │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Overall Confidence Score: 87%  ⚠️ 2 items require review        │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ 📝 Clinical Summary                          [Copy] [Export PDF] │   │
│  │ ┌─────────────────────────────────────────────────────────────┐ │   │
│  │ │ 58-year-old patient with essential hypertension presents    │ │   │
│  │ │ for routine follow-up. Blood pressure well-controlled on    │ │   │
│  │ │ current regimen of Lisinopril 10mg and Hydrochlorothiazide  │ │   │
│  │ │ 25mg daily. Current BP: 128/82 mmHg, HR: 72 bpm.            │ │   │
│  │ │                                                               │ │   │
│  │ │ Critical Information Preserved:                               │ │   │
│  │ │ • Medications: Lisinopril, Hydrochlorothiazide               │ │   │
│  │ │ • Vital Signs: BP 128/82, HR 72                              │ │   │
│  │ │ • Diagnosis: Essential hypertension                           │ │   │
│  │ └─────────────────────────────────────────────────────────────┘ │   │
│  │ Confidence: 92% | Processing Time: 3.2s                          │   │
│  │ ⚠️ Flagged: Ambiguous medication dosage timing                  │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ 🔍 Medical Terminology                       [Copy] [Export CSV] │   │
│  │ ┌─────────────────────────────────────────────────────────────┐ │   │
│  │ │ Extracted Terms (8)                                          │ │   │
│  │ │ • Hypertension → ICD-10: I10 (95% confidence)                │ │   │
│  │ │ • Lisinopril → SNOMED: 386873009 (98% confidence)            │ │   │
│  │ │ • Hydrochlorothiazide → SNOMED: 387525002 (98% confidence)   │ │   │
│  │ │ • Blood pressure → LOINC: 85354-9 (90% confidence)           │ │   │
│  │ │ [Show all 8 terms...]                                         │ │   │
│  │ └─────────────────────────────────────────────────────────────┘ │   │
│  │ ⚠️ 1 term flagged for manual review                             │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  ⚠️ This output requires professional review and validation              │
│                                                                           │
│  [✓ Approve & Export]  [✏️ Edit]  [❌ Reject]  [💾 Save Draft]          │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 6. Review & Approval Modal

```
┌─────────────────────────────────────────────────────────────────────────┐
│  Review & Approve Output                                          [✕]   │
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  ⚠️ Items Requiring Review                                               │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ 1. Ambiguous medication dosage timing                            │   │
│  │    Section: Summary                                               │   │
│  │    Severity: Medium                                               │   │
│  │    [View in Context]                                              │   │
│  │                                                                   │   │
│  │ 2. Low confidence terminology mapping                             │   │
│  │    Term: "essential hypertension"                                 │   │
│  │    Confidence: 68%                                                │   │
│  │    [View Alternatives]                                            │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  Modifications (Optional)                                                 │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ [Describe any changes you made to the output...]                 │   │
│  │                                                                   │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  ☑ I have reviewed all flagged items                                     │
│  ☑ I acknowledge this is an assistive tool, not a substitute for         │
│     professional medical judgment                                         │
│                                                                           │
│  [✓ Approve]  [Cancel]                                                   │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 7. Patient Education Generator

```
┌─────────────────────────────────────────────────────────────────────────┐
│  🏥 Clinical Documentation Assistant          [← Back]  [User: Dr. Smith]│
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  Patient Education Material Generator                                     │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Clinical Information                                              │   │
│  │ ┌─────────────────────────────────────────────────────────────┐ │   │
│  │ │ Patient diagnosed with Type 2 Diabetes Mellitus.            │ │   │
│  │ │ HbA1c: 7.8%. Started on Metformin 1000mg twice daily.       │ │   │
│  │ │ Lifestyle modifications recommended.                          │ │   │
│  │ └─────────────────────────────────────────────────────────────┘ │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  Topic: [Type 2 Diabetes Management                    ▼]                │
│  Reading Level: [8th Grade ▼]                                            │
│                                                                           │
│  [Generate Patient Material →]                                           │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ 📚 Generated Material                    Reading Level: 7.2      │   │
│  │ ┌─────────────────────────────────────────────────────────────┐ │   │
│  │ │ Understanding Type 2 Diabetes                                │ │   │
│  │ │                                                               │ │   │
│  │ │ What is Type 2 Diabetes?                                     │ │   │
│  │ │ Type 2 diabetes is when your body has trouble using sugar   │ │   │
│  │ │ (glucose) properly. Think of it like a key that doesn't fit │ │   │
│  │ │ the lock anymore - your body's insulin can't unlock your    │ │   │
│  │ │ cells to let sugar in for energy.                            │ │   │
│  │ │                                                               │ │   │
│  │ │ Key Points:                                                   │ │   │
│  │ │ • Your blood sugar is higher than normal                     │ │   │
│  │ │ • You need to take medicine to help control it               │ │   │
│  │ │ • Healthy eating and exercise are very important             │ │   │
│  │ │                                                               │ │   │
│  │ │ [Content continues...]                                        │ │   │
│  │ └─────────────────────────────────────────────────────────────┘ │   │
│  │                                                                   │   │
│  │ ⚠️ Important: This information is for educational purposes only. │   │
│  │    Always consult your healthcare provider for medical advice.   │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  [📄 Print]  [📧 Email to Patient]  [💾 Save PDF]                       │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## 8. Audit Log Page

```
┌─────────────────────────────────────────────────────────────────────────┐
│  🏥 Clinical Documentation Assistant          [← Back]  [User: Dr. Smith]│
├─────────────────────────────────────────────────────────────────────────┤
│                                                                           │
│  Audit Log                                                                │
│                                                                           │
│  Filters: [All Users ▼] [All Actions ▼] [Last 7 Days ▼] [🔍 Search]    │
│                                                                           │
│  ┌─────────────────────────────────────────────────────────────────┐   │
│  │ Timestamp          │ User        │ Action      │ Request ID      │   │
│  ├─────────────────────────────────────────────────────────────────┤   │
│  │ 2026-03-02 10:15  │ Dr. Smith   │ Validate    │ a1b2c3d4...     │   │
│  │ 2026-03-02 10:16  │ Dr. Smith   │ Summarize   │ a1b2c3d4...     │   │
│  │ 2026-03-02 10:17  │ Dr. Smith   │ Approve     │ a1b2c3d4...     │   │
│  │ 2026-03-02 09:45  │ Dr. Jones   │ Extract     │ e5f6g7h8...     │   │
│  │ 2026-03-02 09:30  │ Dr. Smith   │ Validate    │ i9j0k1l2...     │   │
│  │ 2026-03-02 09:31  │ Dr. Smith   │ Rejected    │ i9j0k1l2...     │   │
│  │ 2026-03-02 08:15  │ Dr. Brown   │ Education   │ m3n4o5p6...     │   │
│  │ [Load More...]                                                   │   │
│  └─────────────────────────────────────────────────────────────────┘   │
│                                                                           │
│  [📊 Export Report]  [📈 View Analytics]                                │
│                                                                           │
└─────────────────────────────────────────────────────────────────────────┘
```

---

## Design Principles

1. **Safety First**: Prominent warnings about synthetic data usage
2. **Clear Feedback**: Visual indicators for validation status and confidence scores
3. **Human-in-the-Loop**: Required review and approval for all outputs
4. **Transparency**: Confidence scores and flagged items clearly displayed
5. **Accessibility**: High contrast, clear typography, keyboard navigation
6. **Compliance**: Audit trail and disclaimers on every page

## Color Scheme

- **Primary**: Blue (#2563EB) - Trust, medical professionalism
- **Success**: Green (#10B981) - Validation passed, approved
- **Warning**: Yellow (#F59E0B) - Items requiring review
- **Danger**: Red (#EF4444) - Validation failed, rejected
- **Neutral**: Gray (#6B7280) - Secondary text, borders

## Typography

- **Headers**: 24-32px, Bold
- **Body**: 16px, Regular
- **Small**: 14px, Regular
- **Monospace**: Code, IDs, technical data

## Responsive Behavior

- Desktop: Full layout as shown
- Tablet: Stacked cards, collapsible sections
- Mobile: Single column, bottom navigation
