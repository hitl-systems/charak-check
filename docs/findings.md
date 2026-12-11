# Findings

35 findings from 2231 dose records that two independent model readings agreed on. 22 are listed below; 0 of them have been checked by a person. Not listed: 13 model pre-check: false.

Each finding is a statement about the text of the documents, not about medicine. No doctor has reviewed these findings, and none of them says what a dose should be.

Lean proves that every quote below is on the cited page and that the weight arithmetic holds. It does not prove that the text was read into the right table: that is what the person check is for. Mutation test: 215 of 215 altered proofs were rejected.

## Weight bands that overlap (2)

### The bands "5 - 7 kg" and "7 - <10 kg" both include 7 kg, with different doses: 0.5 ml and 1.0 ml.

- "0.5 ml airway . 2 months upto 6 months (5 - 7 kg)" ([Only Print IMNCI Chart booklet MO 15 Nov.cdr](https://nhm.gov.in/images/pdf/programmes/child-health/guidelines/IMNCI-Module-2023-For-Medical-Officers/IMNCI-Chart-booklet-Medical-Officer-2023.pdf), page 23)
- "1.0 ml 6 months upto 12 months (7 - <10 kg)" ([Only Print IMNCI Chart booklet MO 15 Nov.cdr](https://nhm.gov.in/images/pdf/programmes/child-health/guidelines/IMNCI-Module-2023-For-Medical-Officers/IMNCI-Chart-booklet-Medical-Officer-2023.pdf), page 23)

Lean: `Charak.f632cd6a9f3_quote*`, `Charak.f632cd6a9f3_band`. Id `f632cd6a9f3`.
Not yet checked by a person. Model pre-check (sonnet): true. The diazepam table on the page pairs "5 - 7 kg" (2 up to 6 months) with 0.5 ml and "7 - <10 kg" (6 up to 12 months) with 1.0 ml, so as written both weight bands include 7 kg. The age ranges beside them do not overlap, but the weight ranges do.

### The bands "<=27kg" and "<27kg" both include every weight below 27 kg, with different doses: 250mg/dose and 500mg/dose.

- "Phenoxymethyl penicillin(Penicillin V) <=27kg 250mg/dose 10 days" ([Acute Rheumatic Fever](https://www.icmr.gov.in/icmrobject/uploads/STWs/1726651147_1_acute_rheumatic_fever.pdf), page 2)
- "Phenoxymethyl penicillin(Penicillin V) <=27kg 250mg/dose 10 days <27kg 500mg/dose" ([Acute Rheumatic Fever](https://www.icmr.gov.in/icmrobject/uploads/STWs/1726651147_1_acute_rheumatic_fever.pdf), page 2)

Lean: `Charak.f83b95b239b_quote*`, `Charak.f83b95b239b_band`. Id `f83b95b239b`.
Not yet checked by a person. Model pre-check (sonnet): true. The Penicillin V row under primary prophylaxis reads "<=27kg 250mg/dose" and then "<27kg 500mg/dose", so the two bands overlap for all weights below 27 kg with different doses. The ">27kg" bands elsewhere on the page extracted correctly, so this does not look like a text-order or extraction artefact.

## Weights that no band covers (5)

### A weight of 27 kg is in no band of this table: it falls between "<27 kg" and "> 27 kg".

- "Benzathine penicillin <27 kg 6,00,000 units IM single dose" ([Treatment_Guidelines_2019_Final.pdf](https://www.icmr.gov.in/icmrobject/custom_data/pdf/resource-guidelines/Treatment_Guidelines_2019_Final.pdf), page 47)
- "> 27 kg 1.2 million units IM single dose" ([Treatment_Guidelines_2019_Final.pdf](https://www.icmr.gov.in/icmrobject/custom_data/pdf/resource-guidelines/Treatment_Guidelines_2019_Final.pdf), page 47)

Lean: `Charak.f644398b715_quote*`, `Charak.f644398b715_band`. Id `f644398b715`.
Not yet checked by a person. Model pre-check (sonnet): true. Table 4.4 on p47 gives benzathine penicillin bands only as "<27 kg" and "> 27 kg", so as written exactly 27 kg falls in neither. This relies on the extracted symbols; an underlined ≤ or ≥ lost in PDF extraction could not be detected from the text.

### A weight of 15 kg is in no band of this table: it falls between "<15 kg" and "16-34 kg".

- "<15 kg 30 mg twice daily" ([Treatment_Guidelines_2019_Final.pdf](https://www.icmr.gov.in/icmrobject/custom_data/pdf/resource-guidelines/Treatment_Guidelines_2019_Final.pdf), page 47)
- "16-34 kg 45 mg twice daily" ([Treatment_Guidelines_2019_Final.pdf](https://www.icmr.gov.in/icmrobject/custom_data/pdf/resource-guidelines/Treatment_Guidelines_2019_Final.pdf), page 47)

Lean: `Charak.f5bb8ce1f62_quote*`, `Charak.f5bb8ce1f62_band`. Id `f5bb8ce1f62`.
Not yet checked by a person. Model pre-check (sonnet): true. The oseltamivir paediatric bands on the page read "<15 kg", "16-34 kg", "35-44 kg" and "45 kg and more". As written, "<15 kg" excludes 15 kg and the next band starts at 16 kg, so 15 kg falls in no band.

### A weight of 30 kg is in no band of this table: it falls between "16-29kg" and ">30 kg".

- "Pyridoxine (Pdx) to be given as per weight band: Body weight 16-29kg >30 kg Dose 50mg 100mg" ([National-Guidelines-for-Management-of-DR-TB_27-3-2025](https://tbcindia.mohfw.gov.in/wp-content/uploads/2025/03/National-Guidelines-for-Management-of-DR-TB_27-3-2025.pdf), page 34)
- "Pyridoxine (Pdx) to be given as per weight band: Body weight 16-29kg >30 kg Dose 50mg 100mg" ([National-Guidelines-for-Management-of-DR-TB_27-3-2025](https://tbcindia.mohfw.gov.in/wp-content/uploads/2025/03/National-Guidelines-for-Management-of-DR-TB_27-3-2025.pdf), page 34)

Lean: `Charak.faff0691d6d_quote*`, `Charak.faff0691d6d_band`. Id `faff0691d6d`.
Not yet checked by a person. Model pre-check (sonnet): true. The page gives the pyridoxine weight bands as "16-29kg" (50mg) and ">30 kg" (100mg), so exactly 30 kg falls in neither band as written. Nothing else on the page assigns a dose to 30 kg.

### A weight of 12 kg is in no band of this table: it falls between "< 12 kg" and "> 12 Kg".

- "< 12 kg: 120 mg/m2 or 4 mg/ kg." ([PEDIATRIC_LYMPHOMAS_AND_SOLID_TUMORS_0](https://www.icmr.gov.in/icmrobject/custom_data/pdf/resource-guidelines/PEDIATRIC_LYMPHOMAS_AND_SOLID_TUMORS_0.pdf), page 128)
- "Injection Melphalan (50 mg/vial): > 12 Kg: Dose: 140 mg/m2." ([PEDIATRIC_LYMPHOMAS_AND_SOLID_TUMORS_0](https://www.icmr.gov.in/icmrobject/custom_data/pdf/resource-guidelines/PEDIATRIC_LYMPHOMAS_AND_SOLID_TUMORS_0.pdf), page 128)

Lean: `Charak.f5cfa60fcad_quote*`, `Charak.f5cfa60fcad_band`. Id `f5cfa60fcad`.
Not yet checked by a person. Model pre-check (sonnet): true. The page gives Melphalan bands only as "> 12 Kg" and "< 12 kg" (the oral Busulfan bands are the same), so a weight of exactly 12 kg falls in neither.

### A weight of 20 kg is in no band of this table: it falls between "<20 kg" and "> 20kg".

- "3mg/kg in child <20 kg, and 2.4mg/kg in child > 20kg IV/IM at 0,12 and 24 hours, followed by once daily parental/oral X 3-7 days" ([Acute Encephalitis Syndrome(AES)](https://www.icmr.gov.in/icmrobject/uploads/STWs/1725959608_paediatrics_acute_encephalitis_syndrome.pdf), page 1)
- "3mg/kg in child <20 kg, and 2.4mg/kg in child > 20kg IV/IM at 0,12 and 24 hours, followed by once daily parental/oral X 3-7 days" ([Acute Encephalitis Syndrome(AES)](https://www.icmr.gov.in/icmrobject/uploads/STWs/1725959608_paediatrics_acute_encephalitis_syndrome.pdf), page 1)

Lean: `Charak.f7936f6d52c_quote*`, `Charak.f7936f6d52c_band`. Id `f7936f6d52c`.
Not yet checked by a person. Model pre-check (sonnet): true. The page gives artesunate as 3mg/kg for a child "<20 kg" and 2.4mg/kg for a child "> 20kg", so as written neither band includes exactly 20 kg. The extracted text shows no other band or note on this page that covers it.

## Gaps between whole-kilogram bands (13)

### A weight of 34.5 kg is in no band of this table: it falls between "25 - 34" and "35 - 49". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "25 - 34 2 2" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)
- "35 - 49 3 3" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)

Lean: `Charak.f0ba846d26f_quote*`, `Charak.f0ba846d26f_band`. Id `f0ba846d26f`.
Not yet checked by a person. Model pre-check (sonnet): true. Table 12.2 on the page lists the bands "25 - 34" and then "35 - 49", so a weight of 34.5 kg is in neither as written, while every whole-kilogram weight at that boundary is covered. The page gives no rounding rule.

### A weight of 49.5 kg is in no band of this table: it falls between "35 - 49" and "50 - 64". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "35 - 49 3 3" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)
- "50 - 64 4 4" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)

Lean: `Charak.fbc8423ed22_quote*`, `Charak.fbc8423ed22_band`. Id `fbc8423ed22`.
Not yet checked by a person. Model pre-check (sonnet): true. Table 12.2 lists the bands as 25-34, 35-49, 50-64, 65-75 and >75 kg, so as printed 49.5 kg falls in no band, while every whole-kilogram weight between 35 and 64 is covered. The page text shown gives no rounding rule.

### A weight of 64.5 kg is in no band of this table: it falls between "50 - 64" and "65 - 75". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "50 - 64 4 4" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)
- "65 - 75 5 5" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)

Lean: `Charak.f2e4a38546b_quote*`, `Charak.f2e4a38546b_band`. Id `f2e4a38546b`.
Not yet checked by a person. Model pre-check (sonnet): true. Table 12.2 lists the adult bands as 25-34, 35-49, 50-64, 65-75 and >75 kg, so 64.5 kg falls in none of them as written, and no whole-kilogram weight lies between 64 and 65. The page gives no rounding rule for such weights.

### A weight of 34.5 kg is in no band of this table: it falls between "25 - 34" and "35 - 49". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "25 - 34 2 2" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)
- "35 - 49 3 3" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)

Lean: `Charak.ff8a79fab95_quote*`, `Charak.ff8a79fab95_band`. Id `ff8a79fab95`.
Not yet checked by a person. Model pre-check (sonnet): true. Table 12.2 lists the bands "25 - 34" and then "35 - 49", so as printed 34.5 kg falls in neither. No whole-kilogram weight lies in that gap, and the page gives no rounding rule.

### A weight of 49.5 kg is in no band of this table: it falls between "35 - 49" and "50 - 64". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "35 - 49 3 3" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)
- "50 - 64 4 4" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)

Lean: `Charak.f465ca8ee27_quote*`, `Charak.f465ca8ee27_band`. Id `f465ca8ee27`.
Not yet checked by a person. Model pre-check (sonnet): true. Table 12.2 lists the adult bands as 25-34, 35-49, 50-64, 65-75 and >75 kg, so 49.5 kg falls between two bands as printed, while every whole-kilogram weight in that range is covered. The page gives no rounding rule.

### A weight of 64.5 kg is in no band of this table: it falls between "50 - 64" and "65 - 75". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "50 - 64 4 4" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)
- "65 - 75 5 5" ([7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023](https://tbcindia.mohfw.gov.in/wp-content/uploads/2023/05/7702334778Training_Module_on_Extrapulmonary_TB_-_Book_24032023.pdf), page 188)

Lean: `Charak.f73283d2d62_quote*`, `Charak.f73283d2d62_band`. Id `f73283d2d62`.
Not yet checked by a person. Model pre-check (sonnet): true. Table 12.2 lists the adult bands as 25-34, 35-49, 50-64, 65-75 and >75 kg, so 64.5 kg falls between two bands as printed, while every whole-kilogram weight in that range is covered. The page shows no rounding rule for fractional weights.

### A weight of 29.5 kg is in no band of this table: it falls between "16-29Kg" and "30-45 Kg". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "PAS with 80% weight/volume the dose will be changed to 7.5gm (16-29Kg)" ([NTEPTrainingModules5to9](https://nti.gov.in/wp-content/uploads/2024/06/NTEPTrainingModules5to9.pdf), page 86)
- "PAS with 80% weight/volume the dose will be changed to 7.5gm (16-29Kg); 10 gm (30-45 Kg)" ([NTEPTrainingModules5to9](https://nti.gov.in/wp-content/uploads/2024/06/NTEPTrainingModules5to9.pdf), page 86)

Lean: `Charak.fe43c691d01_quote*`, `Charak.fe43c691d01_band`. Id `fe43c691d01`.
Not yet checked by a person. Model pre-check (sonnet): true. The page's PAS 80% w/v footnote gives bands of 16-29 Kg, 30-45 Kg, 46-70 Kg and >70 Kg, so 29.5 kg falls in none of them as written. As the finding says, this only matters for weights not rounded to whole kilograms.

### A weight of 45.5 kg is in no band of this table: it falls between "30-45 Kg" and "46-70 Kg". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "PAS with 80% weight/volume the dose will be changed to 7.5gm (16-29Kg); 10 gm (30-45 Kg)" ([NTEPTrainingModules5to9](https://nti.gov.in/wp-content/uploads/2024/06/NTEPTrainingModules5to9.pdf), page 86)
- "PAS with 80% weight/volume the dose will be changed to 7.5gm (16-29Kg); 10 gm (30-45 Kg); 12 gm (46-70 Kg)" ([NTEPTrainingModules5to9](https://nti.gov.in/wp-content/uploads/2024/06/NTEPTrainingModules5to9.pdf), page 86)

Lean: `Charak.f2ff8ffd200_quote*`, `Charak.f2ff8ffd200_band`. Id `f2ff8ffd200`.
Not yet checked by a person. Model pre-check (sonnet): true. The footnote on page 86 gives PAS 80% w/v bands of 16-29, 30-45, 46-70 and >70 Kg, so as printed 45.5 kg falls in none of them, and only non-whole weights fall between 45 and 46. This rests on the footnote's bands, as the main table's own column headings are not in the extracted text.

### A weight of 34.5 kg is in no band of this table: it falls between "16-34 kg" and "35 -44 kg". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "16-34 kg 45 mg twice daily" ([Treatment_Guidelines_2019_Final.pdf](https://www.icmr.gov.in/icmrobject/custom_data/pdf/resource-guidelines/Treatment_Guidelines_2019_Final.pdf), page 47)
- "35 -44 kg 60 mg twice daily" ([Treatment_Guidelines_2019_Final.pdf](https://www.icmr.gov.in/icmrobject/custom_data/pdf/resource-guidelines/Treatment_Guidelines_2019_Final.pdf), page 47)

Lean: `Charak.f09a7b14f27_quote*`, `Charak.f09a7b14f27_band`. Id `f09a7b14f27`.
Not yet checked by a person. Model pre-check (sonnet): true. The oseltamivir paediatric bands on the page read "16-34 kg" and then "35 -44 kg", so 34.5 kg falls in neither, and no whole-kilogram weight lies between 34 and 35. Separately, the same bands ("<15 kg", then "16-34 kg") also leave out exactly 15 kg, which this finding does not mention.

### A weight of 44.5 kg is in no band of this table: it falls between "35 -44 kg" and "45 kg and more". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "35 -44 kg 60 mg twice daily" ([Treatment_Guidelines_2019_Final.pdf](https://www.icmr.gov.in/icmrobject/custom_data/pdf/resource-guidelines/Treatment_Guidelines_2019_Final.pdf), page 47)
- "45 kg and more 75 mg twice daily" ([Treatment_Guidelines_2019_Final.pdf](https://www.icmr.gov.in/icmrobject/custom_data/pdf/resource-guidelines/Treatment_Guidelines_2019_Final.pdf), page 47)

Lean: `Charak.fc56a4edcbb_quote*`, `Charak.fc56a4edcbb_band`. Id `fc56a4edcbb`.
Not yet checked by a person. Model pre-check (sonnet): true. The oseltamivir entry on p47 lists "35 -44 kg" and then "45 kg and more", so 44.5 kg falls in neither band, and no whole-kilogram weight lies between 44 and 45.

### A weight of 14.5 kg is in no band of this table: it falls between "5-14 kg" and "15-24 kg". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "> 5 months to < 3 years (5-14 kg ) 1 tab (20 mg) Twice/day 3 120 mg" ([Only Print IMNCI Chart booklet MO 15 Nov.cdr](https://nhm.gov.in/images/pdf/programmes/child-health/guidelines/IMNCI-Module-2023-For-Medical-Officers/IMNCI-Chart-booklet-Medical-Officer-2023.pdf), page 27)
- ">= 3 years to < 8 years (15-24 kg) 2 tab (40 mg) Twice/day 3 240 mg" ([Only Print IMNCI Chart booklet MO 15 Nov.cdr](https://nhm.gov.in/images/pdf/programmes/child-health/guidelines/IMNCI-Module-2023-For-Medical-Officers/IMNCI-Chart-booklet-Medical-Officer-2023.pdf), page 27)

Lean: `Charak.fdc3406cd38_quote*`, `Charak.fdc3406cd38_band`. Id `fdc3406cd38`.
Not yet checked by a person. Model pre-check (sonnet): true. The ACT-AL table on the page gives weight bands of 5-14 kg and 15-24 kg, and no other band shown covers 14.5 kg. Each row also gives an age range, and those ranges are continuous at 3 years, so the gap is only in the weight bands.

### A weight of 14.5 kg is in no band of this table: it falls between "5-14 kg" and "15-24 kg". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "5-14 kg 20 mg/120 mg 6 1 (>5 months to <3 years)" ([20627628441542176662](https://ncvbdc.mohfw.gov.in/WriteReadData/l892s/20627628441542176662.pdf), page 11)
- "15-24 kg 40 mg/240 mg 12 2 (>3 to <9 years)" ([20627628441542176662](https://ncvbdc.mohfw.gov.in/WriteReadData/l892s/20627628441542176662.pdf), page 11)

Lean: `Charak.fd245cef1fe_quote*`, `Charak.fd245cef1fe_band`. Id `fd245cef1fe`.
Not yet checked by a person. Model pre-check (sonnet): true. Table 4 on the page lists the bands 5-14 kg, 15-24 kg, 25-34 kg and >34 kg, so as written 14.5 kg falls in none of them. No whole-kilogram weight lies between 14 and 15 kg, as the finding says.

### A weight of 24.5 kg is in no band of this table: it falls between "15-24 kg" and "25-34 kg". No whole-kilogram weight falls in this gap, so it matters only if weights are not rounded.

- "15-24 kg 40 mg/240 mg 12 2 (>3 to <9 years)" ([20627628441542176662](https://ncvbdc.mohfw.gov.in/WriteReadData/l892s/20627628441542176662.pdf), page 11)
- "25-34 kg 60 mg/360 mg 18 3 (>9 to <14 years)" ([20627628441542176662](https://ncvbdc.mohfw.gov.in/WriteReadData/l892s/20627628441542176662.pdf), page 11)

Lean: `Charak.fba026a9bfe_quote*`, `Charak.fba026a9bfe_band`. Id `fba026a9bfe`.
Not yet checked by a person. Model pre-check (sonnet): true. Table 4 on the cited page lists the bands 5-14 kg, 15-24 kg, 25-34 kg and >34 kg, so 24.5 kg falls in none of them as written. No whole-kilogram weight lies between 24 and 25 kg.

## Copies of one workflow that state different quantities (2)

### "Bacterial skin Infections" as a single PDF and inside "Dermatology (All)" (p10) state different quantities.

- "mg/kg/day) Amoxicillin clavulanate combination: 625mg TDS Minocycline 100 mg BD Linezolid 600 mg" ([Bacterial skin Infections](https://www.icmr.gov.in/icmrobject/uploads/STWs/1725967368_bacterial_skin_infections.pdf), page 1)
- "tablets BD Doxycycline 100 mg BD Minocycine 200 mg BD Linezolid 600 mg" ([Dermatology (All)](https://www.icmr.gov.in/icmrobject/uploads/STWs/1725967364_dermatology_all.pdf), page 10)

Lean: `Charak.fb1ebe5ff14_quote*`. Id `fb1ebe5ff14`.
Not yet checked by a person. Model pre-check (sonnet): true. In the oral MRSA antibiotic list, the single PDF reads "Minocycline 100 mg BD", while page 10 of the Dermatology compilation reads "Minocycine 200 mg BD" (spelled that way). The text order differs between the two extractions, but each has only one minocycline entry, so the difference in quantity is not caused by ordering.

### "Bacterial skin Infections" as a single PDF and inside "STWs Volume III" (p11) state different quantities.

- "mg/kg/day) Amoxicillin clavulanate combination: 625mg TDS Minocycline 100 mg BD Linezolid 600 mg" ([Bacterial skin Infections](https://www.icmr.gov.in/icmrobject/uploads/STWs/1725967368_bacterial_skin_infections.pdf), page 1)
- "tablets BD Doxycycline 100 mg BD Minocycine 200 mg BD Linezolid 600 mg" ([STWs Volume III](https://www.icmr.gov.in/icmrobject/uploads/STWs/1733131850_stw_vol_3_20222.pdf), page 11)

Lean: `Charak.f591440f21c_quote*`. Id `f591440f21c`.
Not yet checked by a person. Model pre-check (sonnet): true. The Volume III page (p11) reads "Minocycine 200 mg BD", while the single PDF reads "Minocycline 100 mg BD". In both, the entry belongs to the oral MRSA antibiotic list (between Doxycycline and Linezolid, which text order splits in the single PDF), so the difference in quantity is real and not just a result of extraction order.
