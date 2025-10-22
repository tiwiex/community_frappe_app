# Vision Document: AI-Powered Care Referral & Prediction Platform

## 1. Overview
This document outlines the vision for a comprehensive, AI-powered platform designed to assist care home placement decisions and facilitate stakeholder coordination. The platform leverages machine learning to predict long-term care needs and includes a referral tracking system to drive partnerships and revenue without relying on user subscriptions.

## 2. Purpose
The Care App will empower families, caregivers, and institutions with actionable insights about care placement decisions (e.g., stay at home vs. assisted living). Additionally, it will provide a structured, transparent referral system to track leads and conversions across care facilities, health institutions, and product/service vendors.

## 3. Unique Selling Proposition (USP)
- **AI Prediction Engine**: Determines the most suitable care option using health, mobility, and support-related data.
- **Referral Tracking System**: Monetization through referral partnerships (care homes, pharmacies, equipment vendors).

## 4. Target Users
- Families/caregivers evaluating long-term care options
- Social workers and healthcare professionals
- Care homes and assisted living facilities
- Equipment and medication vendors

## 5. Key Features
### a. AI-Driven Care Recommendation
- Inputs: ADL scores, mobility level, chronic conditions, carer support
- Output: Predicted optimal care type (remain at home, assisted living, etc.)

### b. Referral and Revenue Tracking System
- Partner dashboard for lead monitoring
- Commission calculation
- Reporting and analytics per partner

### c. API Integration
- Leverages existing APIs in `api/` folder
- Only extend with new APIs when essential

### d. Data Collection Interface
- User-friendly front-end to gather health and living situation data
- Clinician/Carer portal for bulk referrals

### e. Decision Support Dashboard
- Summary view of client profiles
- AI recommendation with confidence score
- Referral options and cost estimation

### f. Partner Management
- Manage facility/product listings
- Track referrals and incentives
- Access analytics

## 6. Business Model
No subscription fees. Revenue through:
- Referral commissions (care homes, pharmacies, equipment sellers)
- Institutional deployment/licensing (e.g., hospitals, NGOs)

## 7. Revenue Projection (Year 1 - 3)
| Partner Type            | Assumptions                                  | Year 1 | Year 2 | Year 3 |
|-------------------------|----------------------------------------------|--------|--------|--------|
| Care Homes             | 100 homes, avg 20 referrals/year, $200/referral | $400,000 | $600,000 | $900,000 |
| Equipment Vendors      | 50 partners, 15 referrals/year, $100/referral  | $75,000 | $100,000 | $125,000 |
| Medication Suppliers   | 30 partners, 10 referrals/year, $80/referral   | $24,000 | $36,000 | $48,000 |
| Institutional Licensing| 10 large orgs at $5,000/year                   | $50,000 | $75,000 | $100,000 |
| **Total**              |                                              | **$549,000** | **$811,000** | **$1,173,000** |

## 8. Technology Stack
- **Frontend**: React / Vue.js
- **Backend**: Frappe framework
- **ML/AI**: Python (scikit-learn, pandas), Jupyter for prototyping
- **Database**: MariaDB / PostgreSQL
- **Hosting**: VPS or cloud (e.g., DigitalOcean, AWS)

## 9. Milestones
| Phase       | Milestone                              | Timeline  |
|-------------|-----------------------------------------|-----------|
| Phase 1     | Prototype AI model & basic form UI     | Month 1-2 |
| Phase 2     | Referral system MVP & partner onboarding| Month 3-4 |
| Phase 3     | Full dashboard, analytics, API linkage | Month 5-6 |
| Phase 4     | Pilot with 2-3 care homes & review     | Month 7-8 |
| Phase 5     | Launch                                 | Month 9   |

## 10. Next Steps
- Finalize MVP feature list
- Conduct UI/UX design workshop
- Validate AI prediction model with expert feedback
- Begin partnership outreach (Care homes, vendors)
- Prepare pitch deck and PRD for internal alignment

---
**Prepared by:** Enluka Consultancy Services  
**Date:** July 2025

